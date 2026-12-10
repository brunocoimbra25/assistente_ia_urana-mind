"""Interface e cliente LLM simulado para desenvolvimento local.

O mock permite implementar conectores sem Ollama. Ele não produz respostas
factuais sobre Maués e não deve ser usado como cliente em produção.
"""

from typing import Any, Protocol


Message = dict[str, str]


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
