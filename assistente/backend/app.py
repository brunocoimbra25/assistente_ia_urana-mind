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
from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel

from assistente.backend.mock_api import router as mock_api_router
from assistente.backend.roteador import (
    MAX_QUESTIONS,
    WINDOW_DURATION,
    AssistantRouter,
    ChatResult,
    ConversationState,
)


PROJECT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_DIR / ".env")

try:
    MAX_INPUT_CHARS = max(1, int(os.getenv("MAX_INPUT_CHARS", "2000")))
except ValueError:
    MAX_INPUT_CHARS = 2000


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
assistant_router = AssistantRouter()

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
