"""Aplicação FastAPI local para conversar com o assistente."""

from __future__ import annotations

import asyncio
import os
import threading
import uuid
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from dotenv import load_dotenv
from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from assistente.backend.admin import router as admin_router
from assistente.backend.mock_api import router as mock_api_router
from assistente.backend.catalogo import router as catalog_router
from assistente.backend.roteador import (
    MAX_QUESTIONS,
    WINDOW_DURATION,
    AssistantRouter,
    ChatResult,
    ConversationState,
)
from assistente.backend.voz import (
    TranscriptionError,
    WhisperUnavailable,
    transcribe_wav,
)


PROJECT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_DIR / ".env")

try:
    MAX_INPUT_CHARS = max(1, int(os.getenv("MAX_INPUT_CHARS", "2000")))
except ValueError:
    MAX_INPUT_CHARS = 2000
try:
    MAX_AUDIO_BYTES = max(44, int(os.getenv("MAX_AUDIO_BYTES", "15728640")))
except ValueError:
    MAX_AUDIO_BYTES = 15 * 1024 * 1024


class ChatRequest(BaseModel):
    mensagem: str
    sessao_id: uuid.UUID | None = None


class ChatResponse(BaseModel):
    sessao_id: str
    texto: str
    fontes: list[dict[str, Any]]
    handoff: bool
    intent: str
    resumo: str | None = None
    perguntas_restantes: int


app = FastAPI(title="assistente_ia_urana-mind", version="0.1.0")
app.include_router(mock_api_router)
app.include_router(catalog_router)
app.include_router(admin_router)
assistant_router = AssistantRouter()


@app.middleware("http")
async def prevent_stale_frontend(request, call_next):
    """Evita que o navegador reutilize HTML, JavaScript ou CSS antigos."""
    response = await call_next(request)
    if request.url.path in {"/", "/index.html", "/app.js", "/styles.css"}:
        response.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        response.headers["Pragma"] = "no-cache"
        response.headers["Expires"] = "0"
    return response

_sessions: dict[str, ConversationState] = {}
_session_locks: dict[str, asyncio.Lock] = {}
_sessions_lock = threading.RLock()


def _get_session(session_id: str) -> tuple[ConversationState, asyncio.Lock]:
    now = datetime.now(timezone.utc)
    with _sessions_lock:
        expired = [
            key
            for key, state in _sessions.items()
            if now - state.window_started_at >= WINDOW_DURATION
        ]
        for key in expired:
            _sessions.pop(key, None)
            _session_locks.pop(key, None)
        state = _sessions.setdefault(session_id, ConversationState())
        lock = _session_locks.setdefault(session_id, asyncio.Lock())
        return state, lock


def _response(session_id: str, state: ConversationState, result: ChatResult) -> ChatResponse:
    return ChatResponse(
        sessao_id=session_id,
        texto=result.texto,
        fontes=result.fontes,
        handoff=result.handoff,
        intent=result.intent,
        resumo=result.resumo,
        perguntas_restantes=max(0, MAX_QUESTIONS - state.questions_used),
    )


@app.get("/health")
def health() -> dict[str, str]:
    """Retorna disponibilidade do backend sem consultar nem expor dados."""
    return {"status": "ok"}


@app.post("/transcribe")
async def transcribe(audio: UploadFile = File(...)) -> dict[str, str]:
    """Transcreve uma gravação curta usando apenas o Whisper local."""
    if audio.content_type not in {"audio/wav", "audio/x-wav", "audio/wave", "application/octet-stream"}:
        raise HTTPException(status_code=415, detail="Envie uma gravação WAV.")
    payload = await audio.read(MAX_AUDIO_BYTES + 1)
    await audio.close()
    if len(payload) > MAX_AUDIO_BYTES:
        raise HTTPException(status_code=413, detail="A gravação passou do limite de tamanho.")
    if len(payload) < 44 or payload[:4] != b"RIFF" or payload[8:12] != b"WAVE":
        raise HTTPException(status_code=422, detail="O áudio precisa estar no formato WAV.")
    try:
        text = await asyncio.to_thread(transcribe_wav, payload)
    except WhisperUnavailable as error:
        raise HTTPException(status_code=503, detail="Whisper.cpp local não está disponível.") from error
    except TranscriptionError as error:
        raise HTTPException(status_code=502, detail="Não consegui transcrever esse áudio localmente. Tente de novo ou digite a pergunta.") from error
    if not text:
        raise HTTPException(status_code=422, detail="Não reconheci fala no áudio. Tente de novo ou digite a pergunta.")
    return {"texto": text}


@app.post("/chat", response_model=ChatResponse)
async def chat(request: ChatRequest) -> ChatResponse:
    session_id = str(request.sessao_id or uuid.uuid4())
    state, session_lock = _get_session(session_id)

    async with session_lock:
        state.refresh_window()
        if state.questions_used >= MAX_QUESTIONS:
            result = ChatResult(
                texto=(
                    "Você chegou ao limite de perguntas deste navegador. "
                    "Poderá perguntar de novo daqui a quatro horas. 😊"
                ),
                intent="consultar_limite_perguntas",
            )
        elif len(request.mensagem) > MAX_INPUT_CHARS:
            state.questions_used += 1
            result = ChatResult(
                texto=(
                    f"Sua pergunta passou do limite de {MAX_INPUT_CHARS} caracteres. "
                    "Tente resumir e enviar de novo. 😊"
                ),
                intent="entrada_invalida",
            )
        else:
            try:
                result = await assistant_router.handle(request.mensagem, state)
            except Exception:
                result = ChatResult(
                    texto=(
                        "Tive um problema ao preparar a resposta. "
                        "Tente novamente daqui a pouco. 😊"
                    ),
                    intent="erro_do_sistema",
                )
        if result.intent == "encerrar_conversa" or result.handoff:
            # Mantém apenas a contagem necessária para o limite de quatro horas.
            state.consecutive_failures = 0
            state.current_topic = None
            state.last_sources.clear()
        return _response(session_id, state, result)


# A interface e a API são servidas pelo mesmo processo local.
app.mount(
    "/",
    StaticFiles(directory=PROJECT_DIR / "assistente" / "frontend", html=True),
    name="frontend",
)
