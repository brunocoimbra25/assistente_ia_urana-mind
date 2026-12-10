"""Clientes Ollama local e mock para desenvolvimento.

O mock permite implementar conectores sem Ollama. Ele não produz respostas
factuais sobre Maués e não deve ser usado como cliente em produção.
"""

import asyncio
import json
import os
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any, Protocol

from dotenv import load_dotenv


Message = dict[str, str]
ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ASSISTENTE_DIR.parent / ".env")


class ChatClient(Protocol):
    """Contrato compatível com o formato básico de resposta do Ollama /api/chat."""

    async def chat(
        self,
        *,
        model: str,
        messages: list[Message],
        stream: bool = False,
    ) -> dict[str, Any]:
        """Gera uma resposta no formato local do Ollama."""
        ...


class MockOllamaClient:
    """Resposta determinística para desenvolvimento quando Ollama está ausente."""

    async def chat(
        self,
        *,
        model: str,
        messages: list[Message],
        stream: bool = False,
    ) -> dict[str, Any]:
        """Retorna estrutura simulada, sem usar ou armazenar o conteúdo recebido."""
        del model, messages, stream
        return {
            "model": "mock",
            "message": {
                "role": "assistant",
                "content": (
                    "Resposta simulada: o fluxo chegou ao cliente LLM mock. "
                    "Isto não é informação factual sobre Maués."
                ),
            },
            "done": True,
            "done_reason": "stop",
        }


class OllamaClientError(RuntimeError):
    """Falha ao chamar o serviço Ollama local."""


class OllamaChatClient:
    """Cliente HTTP local para /api/chat e /api/embed, sem fallback de nuvem."""

    def __init__(
        self,
        *,
        base_url: str | None = None,
        model: str | None = None,
        embedding_model: str | None = None,
        timeout: float = 180,
    ) -> None:
        self.base_url = (
            base_url or os.getenv("OLLAMA_URL", "http://localhost:11434")
        ).rstrip("/")
        self.model = model or os.getenv("OLLAMA_MODEL", "qwen3.5:2b")
        self.embedding_model = embedding_model or os.getenv(
            "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text-v2-moe"
        )
        self.timeout = timeout
        self.num_ctx = int(os.getenv("OLLAMA_NUM_CTX", "4096"))
        self.num_predict = int(os.getenv("OLLAMA_NUM_PREDICT", "128"))

    async def chat(
        self,
        *,
        model: str,
        messages: list[Message],
        stream: bool = False,
    ) -> dict[str, Any]:
        return await asyncio.to_thread(
            self._chat_sync,
            model or self.model,
            messages,
            stream,
        )

    def _chat_sync(
        self, model: str, messages: list[Message], stream: bool
    ) -> dict[str, Any]:
        data = self._post(
            "/api/chat",
            {
                "model": model,
                "messages": messages,
                "stream": stream,
                "think": False,
                "options": {
                    "num_ctx": self.num_ctx,
                    "num_predict": self.num_predict,
                    "temperature": 0.2,
                },
            },
        )
        if not isinstance(data.get("message"), dict):
            raise OllamaClientError("Ollama devolveu uma resposta de chat inválida.")
        return data

    def embed(self, text: str, *, prefix: str = "search_query:") -> list[float]:
        """Gera um embedding local; não trunca entradas silenciosamente."""
        data = self._post(
            "/api/embed",
            {
                "model": self.embedding_model,
                "input": f"{prefix} {text}".strip(),
                "truncate": False,
            },
        )
        embeddings = data.get("embeddings")
        if not isinstance(embeddings, list) or not embeddings:
            raise OllamaClientError("Ollama não devolveu um embedding.")
        return embeddings[0]

    def _post(self, endpoint: str, payload: dict[str, Any]) -> dict[str, Any]:
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        request = urllib.request.Request(
            f"{self.base_url}{endpoint}",
            data=body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        try:
            with urllib.request.urlopen(request, timeout=self.timeout) as response:
                data = json.loads(response.read().decode("utf-8"))
        except urllib.error.HTTPError as error:
            raise OllamaClientError(
                f"Ollama respondeu HTTP {error.code} em {endpoint}."
            ) from error
        except (urllib.error.URLError, TimeoutError, OSError) as error:
            raise OllamaClientError(
                f"Não foi possível acessar o Ollama local em {self.base_url}."
            ) from error
        except json.JSONDecodeError as error:
            raise OllamaClientError("Ollama devolveu JSON inválido.") from error
        if not isinstance(data, dict):
            raise OllamaClientError("Ollama devolveu uma resposta inválida.")
        return data
