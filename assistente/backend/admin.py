"""Área administrativa local, protegida por sessão temporária e fonte revisada."""

from __future__ import annotations

import base64
import hashlib
import hmac
import ipaddress
import os
import secrets
import sqlite3
import time
from contextlib import closing
from datetime import date, datetime, timedelta, timezone
from typing import Any, Literal
from urllib.parse import urlparse
from uuid import uuid4

from fastapi import APIRouter, HTTPException, Request, Response
from pydantic import BaseModel, Field

from assistente.backend.catalogo import _connect
from assistente.dados.criar_catalogo import DB_PATH, create_catalog


router = APIRouter(prefix="/api/v1/admin", tags=["administração local"])
COOKIE_NAME = "urana_admin_session"
SESSION_TTL = timedelta(hours=1)
PBKDF2_PREFIX = "pbkdf2_sha256"
PBKDF2_ITERATIONS_MIN = 200_000
PBKDF2_ITERATIONS_MAX = 1_000_000
_sessions: dict[str, datetime] = {}
_failed_logins: dict[str, list[float]] = {}
_MAX_LOGIN_ATTEMPTS = 5
_LOGIN_WINDOW_SECONDS = 900

RECORD_TABLES = {
    "tourist_place": "tourist_places",
    "establishment": "establishments",
    "public_service": "public_services",
    "event": "events",
    "municipal_fact": "municipal_facts",
}


class LoginRequest(BaseModel):
    username: str = Field(min_length=1, max_length=80)
    password: str = Field(min_length=8, max_length=256)


class CatalogDraft(BaseModel):
    confirma_fonte: bool
    kind: Literal[
        "tourist_place", "establishment", "public_service", "event", "municipal_fact"
    ]
    category_id: str | None = Field(default=None, max_length=80)
    name: str = Field(min_length=1, max_length=140)
    description: str | None = Field(default=None, max_length=1200)
    address: str | None = Field(default=None, max_length=240)
    neighborhood: str | None = Field(default=None, max_length=120)
    phone: str | None = Field(default=None, max_length=40)
    whatsapp: str | None = Field(default=None, max_length=40)
    email: str | None = Field(default=None, max_length=160)
    hours: str | None = Field(default=None, max_length=180)
    website: str | None = Field(default=None, max_length=500)
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    event_date: str | None = Field(default=None, max_length=30)
    edition_year: int | None = Field(default=None, ge=1800, le=2200)
    location: str | None = Field(default=None, max_length=240)
    topic: str | None = Field(default=None, max_length=100)
    label: str | None = Field(default=None, max_length=180)
    value: str | None = Field(default=None, max_length=1200)
    reference_year: str | None = Field(default=None, max_length=20)
    source_title: str = Field(min_length=1, max_length=180)
    source_url: str = Field(min_length=8, max_length=500)


class PublishRequest(BaseModel):
    confirma_revisao: bool


def _client_key(request: Request) -> str:
    host = request.client.host if request.client else ""
    try:
        if not ipaddress.ip_address(host).is_loopback:
            raise HTTPException(status_code=403, detail="Administração disponível só neste computador.")
    except ValueError as error:
        raise HTTPException(status_code=403, detail="Administração disponível só neste computador.") from error
    return host


def _check_origin(request: Request) -> None:
    origin = request.headers.get("origin")
    if not origin:
        raise HTTPException(status_code=403, detail="Origem da solicitação não autorizada.")
    parsed = urlparse(origin)
    host = parsed.hostname or ""
    if host not in {"127.0.0.1", "localhost", "::1"} or parsed.netloc != request.headers.get("host"):
        raise HTTPException(status_code=403, detail="Origem da solicitação não autorizada.")


def _password_matches(encoded: str, provided: str) -> bool:
    try:
        algorithm, iterations_text, salt, expected = encoded.split("$", 3)
        iterations = int(iterations_text)
        if algorithm != PBKDF2_PREFIX or not PBKDF2_ITERATIONS_MIN <= iterations <= PBKDF2_ITERATIONS_MAX:
            return False
        actual = hashlib.pbkdf2_hmac(
            "sha256", provided.encode("utf-8"), salt.encode("utf-8"), iterations
        )
        return hmac.compare_digest(base64.urlsafe_b64encode(actual).decode("ascii"), expected)
    except (ValueError, TypeError):
        return False


def _credential_configured() -> tuple[str, str] | None:
    username = os.getenv("URANA_ADMIN_USERNAME", "").strip()
    password_hash = os.getenv("URANA_ADMIN_PASSWORD_HASH", "").strip()
    return (username, password_hash) if username and password_hash else None


def _require_session(request: Request) -> str:
    client = _client_key(request)
    token = request.cookies.get(COOKIE_NAME, "")
    expires = _sessions.get(token)
    now = datetime.now(timezone.utc)
    if not token or not expires or expires <= now:
        _sessions.pop(token, None)
        raise HTTPException(status_code=401, detail="Entre novamente na área administrativa.")
    _sessions[token] = min(now + SESSION_TTL, expires)
    return client


@router.get("/session")
def session_status(request: Request) -> dict[str, bool]:
    _client_key(request)
    token = request.cookies.get(COOKIE_NAME, "")
    expires = _sessions.get(token)
    if not token or not expires or expires <= datetime.now(timezone.utc):
        _sessions.pop(token, None)
        return {"autenticado": False}
    return {"autenticado": True}


@router.post("/login")
def login(payload: LoginRequest, request: Request, response: Response) -> dict[str, bool]:
    client = _client_key(request)
    _check_origin(request)
    configured = _credential_configured()
    if not configured:
        raise HTTPException(status_code=503, detail="Configure o acesso administrativo local antes de entrar.")

    now = time.monotonic()
    attempts = [timestamp for timestamp in _failed_logins.get(client, []) if now - timestamp < _LOGIN_WINDOW_SECONDS]
    if len(attempts) >= _MAX_LOGIN_ATTEMPTS:
        _failed_logins[client] = attempts
        raise HTTPException(status_code=429, detail="Muitas tentativas. Aguarde 15 minutos e tente novamente.")

    username, password_hash = configured
    valid_user = hmac.compare_digest(payload.username, username)
    valid_password = _password_matches(password_hash, payload.password)
    if not (valid_user and valid_password):
        attempts.append(now)
        _failed_logins[client] = attempts
        raise HTTPException(status_code=401, detail="Usuário ou senha inválidos.")

    _failed_logins.pop(client, None)
    token = secrets.token_urlsafe(32)
    _sessions[token] = datetime.now(timezone.utc) + SESSION_TTL
    response.set_cookie(
        COOKIE_NAME,
        token,
        max_age=int(SESSION_TTL.total_seconds()),
        httponly=True,
        secure=os.getenv("URANA_ADMIN_COOKIE_SECURE", "false").casefold() == "true",
        samesite="strict",
        path="/api/v1/admin",
    )
    return {"autenticado": True}


@router.delete("/session")
def logout(request: Request, response: Response) -> dict[str, bool]:
    _client_key(request)
    _check_origin(request)
    token = request.cookies.get(COOKIE_NAME, "")
    _sessions.pop(token, None)
    response.delete_cookie(COOKIE_NAME, path="/api/v1/admin", httponly=True, samesite="strict")
    return {"autenticado": False}


@router.get("/opcoes")
def admin_options(request: Request) -> dict[str, Any]:
    _require_session(request)
    with closing(_connect()) as connection:
        rows = connection.execute("SELECT id, section, label FROM categories ORDER BY section, label")
        categories = [dict(row) for row in rows]
    return {"categorias": categories, "tipos": list(RECORD_TABLES)}


@router.get("/catalogo")
def pending_catalog(request: Request) -> dict[str, Any]:
    _require_session(request)
    if not DB_PATH.exists():
        create_catalog()
    result: list[dict[str, Any]] = []
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        for kind, table in RECORD_TABLES.items():
            if kind == "municipal_fact":
                rows = connection.execute(
                    """SELECT f.id, f.label name, f.value description, f.status,
                              s.title source_title, s.url source_url
                       FROM municipal_facts f JOIN sources s ON s.id=f.source_id
                       WHERE f.status='pendente' ORDER BY f.label"""
                )
            else:
                rows = connection.execute(
                    f"""SELECT r.id, r.name, r.description, r.status,
                              s.title source_title, s.url source_url
                       FROM {table} r LEFT JOIN sources s ON s.id=r.source_id
                       WHERE r.status='pendente' ORDER BY r.name"""
                )
            result.extend({**dict(row), "kind": kind} for row in rows)
    return {"itens": result}


@router.post("/catalogo", status_code=201)
def add_catalog_draft(payload: CatalogDraft, request: Request) -> dict[str, str]:
    _require_session(request)
    _check_origin(request)
    if not DB_PATH.exists():
        create_catalog()
    if (payload.latitude is None) != (payload.longitude is None):
        raise HTTPException(status_code=422, detail="Informe latitude e longitude juntas, ou deixe ambas vazias.")
    if not payload.confirma_fonte:
        raise HTTPException(status_code=422, detail="Confirme que a fonte indicada sustenta o conteúdo.")
    parsed_url = urlparse(payload.source_url)
    if parsed_url.scheme != "https" or not parsed_url.hostname or parsed_url.username or parsed_url.password:
        raise HTTPException(status_code=422, detail="A fonte precisa ser uma URL HTTPS pública, sem usuário ou senha.")
    if payload.website:
        website = urlparse(payload.website)
        if website.scheme != "https" or not website.hostname or website.username or website.password:
            raise HTTPException(status_code=422, detail="O site do registro precisa usar HTTPS e não conter credenciais.")

    kind = payload.kind
    table = RECORD_TABLES[kind]
    section_by_kind = {
        "tourist_place": {"discover"},
        "establishment": {"food", "commerce", "health"},
        "public_service": {"public-services"},
        "event": {"events"},
        "municipal_fact": {"about"},
    }
    if kind != "municipal_fact":
        if not payload.category_id:
            raise HTTPException(status_code=422, detail="Selecione uma categoria.")
        with closing(_connect()) as connection:
            category = connection.execute(
                "SELECT section FROM categories WHERE id=?", (payload.category_id,)
            ).fetchone()
        if not category or category["section"] not in section_by_kind[kind]:
            raise HTTPException(status_code=422, detail="A categoria não corresponde ao tipo de registro.")
    elif not all((payload.topic, payload.label, payload.value)):
        raise HTTPException(status_code=422, detail="Informe tema, título e conteúdo do fato municipal.")

    source_id = f"admin-src-{uuid4().hex}"
    record_id = f"admin-{uuid4().hex[:20]}"
    today = date.today().isoformat()
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute(
            """INSERT INTO sources (id, title, url, source_type, accessed_on, notes, status)
               VALUES (?, ?, ?, 'admin_manual', ?, 'Aguardando revisão e aprovação antes de aparecer ao público.', 'pendente')""",
            (source_id, payload.source_title.strip(), payload.source_url.strip(), today),
        )
        if kind == "municipal_fact":
            connection.execute(
                """INSERT INTO municipal_facts
                   (id, topic, label, value, reference_year, source_id, verified_at, status)
                   VALUES (?, ?, ?, ?, ?, ?, 'Aguardando revisão', 'pendente')""",
                (record_id, payload.topic.strip(), payload.label.strip(), payload.value.strip(),
                 payload.reference_year, source_id),
            )
        else:
            common = {
                "id": record_id,
                "name": payload.name.strip(),
                "category_id": payload.category_id,
                "description": payload.description,
                "address": payload.address,
                "neighborhood": payload.neighborhood,
                "latitude": payload.latitude,
                "longitude": payload.longitude,
                "source_id": source_id,
                "verified_at": None,
                "status": "pendente",
                "status_note": "Aguardando revisão da fonte; não aparece no catálogo público.",
            }
            fields_by_kind = {
                "tourist_place": ["id", "name", "category_id", "description", "address", "neighborhood", "phone", "hours", "latitude", "longitude", "source_id", "verified_at", "status", "status_note"],
                "establishment": ["id", "name", "category_id", "section", "description", "address", "neighborhood", "phone", "whatsapp", "email", "hours", "latitude", "longitude", "source_id", "verified_at", "status", "operating_status", "status_note"],
                "public_service": ["id", "name", "category_id", "description", "address", "neighborhood", "phone", "email", "hours", "website", "latitude", "longitude", "source_id", "verified_at", "status", "status_note"],
                "event": ["id", "name", "category_id", "description", "event_date", "edition_year", "location", "latitude", "longitude", "source_id", "verified_at", "status", "status_note"],
            }
            values = {
                **common,
                "section": category["section"],
                "phone": payload.phone,
                "whatsapp": payload.whatsapp,
                "email": payload.email,
                "hours": payload.hours,
                "website": payload.website,
                "event_date": payload.event_date,
                "edition_year": payload.edition_year,
                "location": payload.location or payload.address,
                "operating_status": "não verificado",
            }
            fields = fields_by_kind[kind]
            quoted_columns = ", ".join(f'"{field}"' for field in fields)
            placeholders = ", ".join("?" for _ in fields)
            connection.execute(
                f'INSERT INTO "{table}" ({quoted_columns}) VALUES ({placeholders})',
                [values[field] for field in fields],
            )
        connection.execute(
            """INSERT INTO update_history (entity_type, entity_id, action, changed_at, source_id, notes)
               VALUES (?, ?, 'rascunho_admin', ?, ?, 'Registro privado pendente de revisão; não publicado.')""",
            (table, record_id, datetime.now(timezone.utc).isoformat(), source_id),
        )
        connection.commit()
    return {"id": record_id, "status": "pendente", "mensagem": "Registro guardado em rascunho privado; não foi publicado."}


@router.post("/catalogo/{kind}/{record_id}/publicar")
def publish_catalog_draft(
    kind: str, record_id: str, payload: PublishRequest, request: Request
) -> dict[str, str]:
    _require_session(request)
    _check_origin(request)
    if not payload.confirma_revisao:
        raise HTTPException(status_code=422, detail="Confirme que revisou a informação e a fonte.")
    table = RECORD_TABLES.get(kind)
    if not table:
        raise HTTPException(status_code=404, detail="Tipo de registro não encontrado.")
    if not DB_PATH.exists():
        create_catalog()
    today = date.today().isoformat()
    with closing(sqlite3.connect(DB_PATH)) as connection:
        connection.row_factory = sqlite3.Row
        record = connection.execute(
            f'SELECT source_id, status FROM "{table}" WHERE id=?', (record_id,)
        ).fetchone()
        if not record or record["status"] != "pendente":
            raise HTTPException(status_code=404, detail="Rascunho pendente não encontrado.")
        source = connection.execute(
            "SELECT url, status FROM sources WHERE id=?", (record["source_id"],)
        ).fetchone()
        if not source or source["status"] != "pendente" or not str(source["url"] or "").startswith("https://"):
            raise HTTPException(status_code=422, detail="A fonte HTTPS precisa estar registrada e pendente.")
        connection.execute("UPDATE sources SET status='validada' WHERE id=?", (record["source_id"],))
        connection.execute(
            f'UPDATE "{table}" SET status=\'confirmado\', verified_at=? WHERE id=?',
            (today, record_id),
        )
        connection.execute(
            """INSERT INTO update_history (entity_type, entity_id, action, changed_at, source_id, notes)
               VALUES (?, ?, 'publicacao_admin', ?, ?, 'Fonte revisada pelo administrador e registro publicado.')""",
            (table, record_id, datetime.now(timezone.utc).isoformat(), record["source_id"]),
        )
        connection.commit()
    return {"id": record_id, "status": "confirmado", "mensagem": "Registro publicado com a fonte revisada."}
