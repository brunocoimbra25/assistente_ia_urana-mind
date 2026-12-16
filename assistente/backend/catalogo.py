"""API de leitura do catálogo local; itens sem fonte validada ficam ocultos."""

from __future__ import annotations

import sqlite3
from contextlib import closing
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from assistente.dados.criar_catalogo import DB_PATH, create_catalog


router = APIRouter(prefix="/api/v1", tags=["catálogo local"])
SECTIONS = {"discover", "food", "commerce", "health", "public-services", "events", "about", "map"}


def _connect() -> sqlite3.Connection:
    if not DB_PATH.exists():
        create_catalog()
    connection = sqlite3.connect(f"{DB_PATH.resolve().as_uri()}?mode=ro", uri=True)
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA query_only = ON")
    return connection


class CatalogReader:
    """Leitor somente leitura dos fatos e serviços já aprovados no catálogo."""

    def facts_by_ids(self, identifiers: list[str]) -> list[dict[str, Any]]:
        if not identifiers:
            return []
        placeholders = ",".join("?" for _ in identifiers)
        with closing(_connect()) as connection:
            rows = connection.execute(
                f"""SELECT f.id, f.topic, f.label, f.value, f.reference_year,
                           s.title source_title, s.url source_url,
                           s.accessed_on source_date
                    FROM municipal_facts f JOIN sources s ON s.id=f.source_id
                    WHERE f.status='confirmado' AND s.status='validada'
                      AND f.id IN ({placeholders})""",
                identifiers,
            )
            return [dict(row) for row in rows]

    def public_services_by_ids(self, identifiers: list[str]) -> list[dict[str, Any]]:
        if not identifiers:
            return []
        placeholders = ",".join("?" for _ in identifiers)
        with closing(_connect()) as connection:
            rows = connection.execute(
                f"""SELECT p.id, p.name, p.address, p.phone, p.email, p.hours,
                           p.website, s.title source_title, s.url source_url,
                           s.accessed_on source_date
                    FROM public_services p JOIN sources s ON s.id=p.source_id
                    WHERE p.status='confirmado' AND s.status='validada'
                      AND p.id IN ({placeholders})""",
                identifiers,
            )
            return [dict(row) for row in rows]


def _like(value: str) -> str:
    return "%" + value.replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_") + "%"


@router.get("/catalogo")
def catalog(
    section: str = Query(..., min_length=2, max_length=32),
    q: str = Query(default="", max_length=100),
    category: str | None = Query(default=None, max_length=50),
) -> dict[str, Any]:
    if section not in SECTIONS:
        raise HTTPException(status_code=422, detail="Área inválida.")
    if section == "map":
        section = "discover"
    search = _like(q.strip())
    with closing(_connect()) as connection:
        rows: list[dict[str, Any]] = []
        if section in {"discover", "map"}:
            rows.extend(dict(row) for row in connection.execute(
                """SELECT 'tourist_place' kind, p.id, p.name, c.label category,
                          p.description, p.address, p.phone, p.hours, p.latitude,
                          p.longitude, p.verified_at, p.status_note,
                          s.title source_title, s.url source_url, s.accessed_on source_date
                   FROM tourist_places p JOIN categories c ON c.id=p.category_id
                   JOIN sources s ON s.id=p.source_id
                   WHERE p.status='confirmado' AND s.status='validada'
                     AND (?='' OR c.id=?) AND (p.name LIKE ? ESCAPE '\\' OR COALESCE(p.description,'') LIKE ? ESCAPE '\\')""",
                (category or "", category or "", search, search),
            ))
        if section in {"food", "commerce", "health"}:
            target = "commerce" if section == "commerce" else section
            rows.extend(dict(row) for row in connection.execute(
                """SELECT 'establishment' kind, e.id, e.name, c.label category,
                          e.description, e.address, e.phone, e.hours, e.latitude,
                          e.longitude, e.verified_at, e.status_note,
                          s.title source_title, s.url source_url, s.accessed_on source_date
                   FROM establishments e JOIN categories c ON c.id=e.category_id
                   JOIN sources s ON s.id=e.source_id
                   WHERE e.status='confirmado' AND s.status='validada' AND e.section=?
                     AND (?='' OR c.id=?) AND (e.name LIKE ? ESCAPE '\\' OR COALESCE(e.description,'') LIKE ? ESCAPE '\\')""",
                (target, category or "", category or "", search, search),
            ))
        if section == "public-services":
            rows.extend(dict(row) for row in connection.execute(
                """SELECT 'public_service' kind, p.id, p.name, c.label category,
                          p.description, p.address, p.phone, p.email, p.hours,
                          p.website, p.latitude, p.longitude, p.verified_at,
                          p.status_note, s.title source_title, s.url source_url,
                          s.accessed_on source_date
                   FROM public_services p JOIN categories c ON c.id=p.category_id
                   JOIN sources s ON s.id=p.source_id
                   WHERE p.status='confirmado' AND s.status='validada'
                     AND (?='' OR c.id=?) AND (p.name LIKE ? ESCAPE '\\' OR COALESCE(p.description,'') LIKE ? ESCAPE '\\')""",
                (category or "", category or "", search, search),
            ))
        if section == "events":
            rows.extend(dict(row) for row in connection.execute(
                """SELECT 'event' kind, e.id, e.name, c.label category, e.description,
                          e.event_date, e.edition_year, e.location, e.latitude,
                          e.longitude, e.verified_at, e.status_note,
                          s.title source_title, s.url source_url, s.accessed_on source_date
                   FROM events e JOIN categories c ON c.id=e.category_id
                   JOIN sources s ON s.id=e.source_id
                   WHERE e.status='confirmado' AND s.status='validada'
                     AND (?='' OR c.id=?) AND (e.name LIKE ? ESCAPE '\\' OR COALESCE(e.description,'') LIKE ? ESCAPE '\\')""",
                (category or "", category or "", search, search),
            ))
        categories = [dict(row) for row in connection.execute(
            "SELECT id, label FROM categories WHERE section=? ORDER BY label", (section,)
        )]
    return {"section": section, "itens": rows, "categorias": categories, "quantidade": len(rows)}


@router.get("/fatos")
def facts(q: str = Query(default="", max_length=100)) -> dict[str, Any]:
    search = _like(q.strip())
    with closing(_connect()) as connection:
        rows = [dict(row) for row in connection.execute(
            """SELECT f.topic, f.label, f.value, f.reference_year,
                      s.title source_title, s.url source_url, s.accessed_on source_date
               FROM municipal_facts f JOIN sources s ON s.id=f.source_id
               WHERE f.status='confirmado' AND s.status='validada'
                 AND (f.label LIKE ? ESCAPE '\\' OR f.value LIKE ? ESCAPE '\\' OR f.topic LIKE ? ESCAPE '\\')
               ORDER BY f.topic, f.label""", (search, search, search)
        )]
    return {"fatos": rows, "quantidade": len(rows)}
