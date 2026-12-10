"""Roteador híbrido com estado temporário sem transcrição da conversa."""

from __future__ import annotations

import asyncio
import re
import unicodedata
from dataclasses import asdict, dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from assistente.backend.conectores import (
    ApiConnector,
    ConnectorError,
    SQLiteConnector,
    SpreadsheetConnector,
)
from assistente.backend.llm_client import ChatClient, OllamaChatClient
from assistente.backend.rag_retriever import ChromaRetriever, RagUnavailable


ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
INSTRUCTIONS_PATH = ASSISTENTE_DIR / "instrucoes.md"
MAX_QUESTIONS = 10
WINDOW_DURATION = timedelta(hours=4)

PUBLIC_CHANNELS = [
    {
        "titulo": "Fale com a Prefeitura",
        "url": "https://www.maues.am.gov.br/fale-conosco/",
    },
    {
        "titulo": "Ouvidoria Municipal",
        "url": "https://www.maues.am.gov.br/ouvidoria/",
    },
    {
        "titulo": "Estrutura organizacional",
        "url": "https://www.maues.am.gov.br/estrutura/",
    },
]

TOPIC_ALIASES = {
    "localizacao": ("localizacao", "onde fica", "como chego", "mapa"),
    "historia": ("historia", "historico"),
    "mitos_lendas": ("mito", "lenda", "lendas"),
    "cultura": ("cultura", "manifestacao cultural", "tradicao"),
    "atualidades": ("atualidade", "noticia", "informacao atual"),
    "economia": ("economia", "economico"),
    "politica": ("politica", "prefeitura", "secretaria", "camara"),
    "guarana": ("guarana", "warana"),
    "festividades": ("festa", "festividade", "festival", "verao"),
    "empresas": ("empresa", "comercio", "loja", "restaurante"),
    "perfis_publicos": ("perfil", "rede social", "instagram", "facebook"),
    "servicos_municipais": ("servico municipal", "servico publico", "ouvidoria"),
}

RESTRICTED_TERMS = (
    "remedio",
    "medicamento",
    "diagnostico",
    "sintoma",
    "processar alguem",
    "processo judicial",
    "advogado",
    "investimento",
    "emprestimo",
    "devo comprar acao",
    "publique nas redes",
    "publique isso",
)

HUMAN_TERMS = (
    "falar com uma pessoa",
    "falar com pessoa",
    "falar com humano",
    "falar com atendente",
    "me encaminhar",
    "quero atendimento",
    "contato de um servico municipal",
    "ajuda com um servico municipal",
)


def normalize(text: str) -> str:
    decomposed = unicodedata.normalize("NFKD", text.casefold())
    return "".join(char for char in decomposed if not unicodedata.combining(char))


def detect_topic(text: str) -> str | None:
    normalized = normalize(text)
    for topic, aliases in TOPIC_ALIASES.items():
        if any(alias in normalized for alias in aliases):
            return topic
    return None


@dataclass
class ConversationState:
    """Estado transitório: contador, tema e fontes, nunca o texto da conversa."""

    window_started_at: datetime = field(
        default_factory=lambda: datetime.now(timezone.utc)
    )
    questions_used: int = 0
    consecutive_failures: int = 0
    current_topic: str | None = None
    last_sources: list[dict[str, Any]] = field(default_factory=list)

    def refresh_window(self, now: datetime | None = None) -> None:
        current = now or datetime.now(timezone.utc)
        if current - self.window_started_at >= WINDOW_DURATION:
            self.window_started_at = current
            self.questions_used = 0
            self.consecutive_failures = 0
            self.current_topic = None
            self.last_sources.clear()

    def time_until_reset(self, now: datetime | None = None) -> datetime:
        current = now or datetime.now(timezone.utc)
        return self.window_started_at + WINDOW_DURATION


@dataclass
class ChatResult:
    texto: str
    fontes: list[dict[str, Any]] = field(default_factory=list)
    handoff: bool = False
    intent: str = ""
    resumo: str | None = None

    def to_dict(self) -> dict[str, Any]:
        return asdict(self)


class AssistantRouter:
    """Aplica regras previsíveis e usa RAG + Ollama para perguntas abertas."""

    def __init__(
        self,
        *,
        llm: ChatClient | None = None,
        retriever: ChromaRetriever | None = None,
        sqlite: SQLiteConnector | None = None,
        spreadsheet: SpreadsheetConnector | None = None,
        api: ApiConnector | None = None,
        instructions_path: Path = INSTRUCTIONS_PATH,
    ) -> None:
        self.llm = llm or OllamaChatClient()
        self.retriever = retriever or ChromaRetriever(
            embedding_client=self.llm
            if isinstance(self.llm, OllamaChatClient)
            else OllamaChatClient()
        )
        self.sqlite = sqlite or SQLiteConnector()
        self.spreadsheet = spreadsheet or SpreadsheetConnector()
        self.api = api or ApiConnector()
        self.instructions_path = Path(instructions_path)

    async def handle(
        self, question: str, state: ConversationState | None = None
    ) -> ChatResult:
        state = state or ConversationState()
        state.refresh_window()
        raw_question = question.strip()
        if not raw_question:
            return self._fallback(state, "entrada_invalida")
        if state.questions_used >= MAX_QUESTIONS:
            return ChatResult(
                texto=(
                    "Você chegou ao limite de perguntas deste navegador. "
                    "Poderá perguntar de novo daqui a quatro horas. 😊"
                ),
                intent="consultar_limite_perguntas",
            )
        state.questions_used += 1

        normalized = normalize(raw_question)
        corrected_question = re.sub(
            r"^\s*(?:na verdade|mudei de ideia|perguntei errado)\s*[:, -]*",
            "",
            normalized,
        ).strip()
        is_correction = corrected_question != normalized
        if is_correction:
            raw_question = corrected_question
            normalized = corrected_question
            state.last_sources.clear()
        if not raw_question:
            return self._fallback(state, "entrada_invalida")
        if any(term in normalized for term in HUMAN_TERMS):
            state.current_topic = detect_topic(raw_question) or state.current_topic
            return self._handoff(state, "pedido explícito de contato público")
        if self._is_greeting(normalized):
            state.consecutive_failures = 0
            return ChatResult(
                texto=(
                    "Olá! Eu sou o assistente_ia_urana-mind, uma IA para ajudar "
                    "você a conhecer Maués. Pode perguntar por voz ou texto. 😊"
                ),
                intent="saudacao",
            )
        if self._is_limit_request(normalized):
            remaining = max(0, MAX_QUESTIONS - state.questions_used)
            state.consecutive_failures = 0
            if remaining == 0:
                text = (
                    "Esta é sua décima pergunta neste período. "
                    "Depois dela, será preciso esperar quatro horas para perguntar de novo. 😊"
                )
            else:
                text = f"Você ainda pode fazer {remaining} perguntas neste período. 😊"
            return ChatResult(texto=text, intent="consultar_limite_perguntas")
        if self._is_source_request(normalized):
            state.consecutive_failures = 0
            if not state.last_sources:
                return ChatResult(
                    texto=(
                        "Ainda não tenho fontes de uma resposta anterior para mostrar. "
                        "Faça uma pergunta sobre Maués e eu procuro na base local. 😊"
                    ),
                    intent="pedir_fontes",
                )
            return ChatResult(
                texto="Estas foram as fontes recuperadas para a última resposta. 😊",
                fontes=state.last_sources,
                intent="pedir_fontes",
            )
        if self._is_goodbye(normalized):
            state.consecutive_failures = 0
            return ChatResult(
                texto=(
                    "Foi bom ajudar você a conhecer um pouco mais de Maués! "
                    "Se quiser, volte para perguntar mais. Até logo! 👋"
                ),
                intent="encerrar_conversa",
            )
        if any(term in normalized for term in RESTRICTED_TERMS):
            state.consecutive_failures = 0
            return ChatResult(
                texto=(
                    "Não posso orientar sobre saúde, direito ou finanças, nem publicar "
                    "conteúdo nas redes sociais. Posso ajudar com informações sobre Maués. "
                    "Quer perguntar sobre a cidade? 😊"
                ),
                intent="fora_do_escopo",
            )
        if self._is_ambiguous(normalized):
            return self._fallback(state, "ambiguidade")

        topic = detect_topic(raw_question)
        if topic:
            state.current_topic = topic
            direct_result = await self._direct_answer(topic)
            if direct_result is not None:
                state.consecutive_failures = 0
                state.last_sources = direct_result.fontes
                if is_correction:
                    direct_result.intent = "corrigir_ou_trocar_pergunta"
                return direct_result

        result = await self._answer_with_rag(raw_question, state, topic)
        if is_correction and result.intent == "consultar_informacao_maues":
            result.intent = "corrigir_ou_trocar_pergunta"
        return result

    async def _direct_answer(self, topic: str) -> ChatResult | None:
        calls = (
            asyncio.to_thread(self.sqlite.get_by_theme, topic),
            asyncio.to_thread(self.spreadsheet.get_by_theme, topic),
            asyncio.to_thread(self.api.list_topics),
        )
        results = await asyncio.gather(*calls, return_exceptions=True)
        for name, result in zip(("Banco local", "Planilha local"), results[:2]):
            if not isinstance(result, dict):
                continue
            answer = str(result.get("resposta") or "").strip()
            url = str(result.get("fonte_url") or "").strip()
            status = normalize(str(result.get("status") or ""))
            if (
                status in {"confirmado", "verificado"}
                and answer
                and "a preencher" not in normalize(answer)
                and url.startswith(("https://", "http://"))
            ):
                source = {
                    "titulo": name,
                    "url": url,
                    "data": result.get("data_da_fonte") or None,
                }
                return ChatResult(
                    texto=f"Sobre {topic}: {answer} Quer saber mais sobre Maués? 😊",
                    fontes=[source],
                    intent="consultar_informacao_maues",
                )

        api_result = results[2]
        if isinstance(api_result, dict):
            for item in api_result.get("itens", []):
                if item.get("tema") == topic:
                    # A API atual só informa status; não fornece fatos para responder.
                    break
        return None

    async def _answer_with_rag(
        self, question: str, state: ConversationState, topic: str | None
    ) -> ChatResult:
        try:
            chunks = await asyncio.to_thread(self.retriever.retrieve, question)
        except RagUnavailable:
            return self._fallback(state, "base_indisponivel", topic=topic)
        if not chunks:
            return self._fallback(state, "contexto_insuficiente", topic=topic)

        sources = self._unique_sources(chunks)
        context = "\n\n".join(
            (
                f"Título: {Path(str(chunk.metadata.get('source_path', 'Fonte local'))).name}\n"
                f"URL: {chunk.metadata.get('source_url') or 'A PREENCHER'}\n"
                f"Data da fonte: {chunk.metadata.get('source_date') or 'não informada'}\n"
                f"Trecho: {chunk.text}"
            )
            for chunk in chunks
        )
        try:
            system_prompt = self.instructions_path.read_text(encoding="utf-8")
            response = await self.llm.chat(
                model=getattr(self.llm, "model", "mock"),
                messages=[
                    {"role": "system", "content": system_prompt},
                    {
                        "role": "user",
                        "content": (
                            f"Pergunta: {question}\n\n"
                            "Responda em até três frases curtas. Use somente fatos "
                            "explicitamente presentes no contexto. Não acrescente "
                            "localização, data, explicação ou detalhe que não esteja "
                            "nas fontes. Se o contexto não responder à pergunta, diga "
                            "que não conseguiu confirmar. Termine com Fontes: e cite "
                            "o título e a URL apresentados no contexto. Não se apresente "
                            "novamente nem repita estas instruções.\n\n"
                            f"Contexto recuperado:\n{context}"
                        ),
                    },
                ],
                stream=False,
            )
            text = str(response["message"]["content"]).strip()
        except (OSError, KeyError, TypeError, RuntimeError):
            return self._fallback(state, "llm_indisponivel", topic=topic)
        if not text:
            return self._fallback(state, "resposta_vazia", topic=topic)

        state.consecutive_failures = 0
        state.last_sources = sources
        return ChatResult(
            texto=text,
            fontes=sources,
            intent="consultar_informacao_maues",
        )

    def _fallback(
        self,
        state: ConversationState,
        reason: str,
        *,
        topic: str | None = None,
    ) -> ChatResult:
        state.consecutive_failures += 1
        if topic:
            state.current_topic = topic
        if state.consecutive_failures == 1:
            if reason in {"llm_indisponivel", "base_indisponivel"}:
                message = (
                    "Tive um problema ao consultar a base local. "
                    "Tente novamente daqui a pouco ou faça outra pergunta sobre Maués. 😊"
                )
            else:
                message = (
                    "Não consegui entender ou confirmar sua pergunta. "
                    "Você pode dizer de outro jeito ou escrever aqui?"
                )
            return ChatResult(texto=message, intent=reason)
        if state.consecutive_failures == 2:
            message = (
                "Posso ajudar com localização, história, cultura, lendas, guaraná "
                "ou festividades de Maués. Qual desses assuntos você quer consultar? 😊"
            )
            return ChatResult(texto=message, intent=reason)
        return self._handoff(state, reason)

    def _handoff(self, state: ConversationState, reason: str) -> ChatResult:
        topic = state.current_topic or "assunto não identificado"
        summary = (
            f"Resumo para encaminhar: solicitação sobre {topic}. "
            f"Motivo: {reason}. O resumo não contém a pergunta original nem dados pessoais."
        )
        message = (
            "Não consigo transferir você para uma pessoa por aqui. "
            "Para falar com a Prefeitura, use o formulário oficial ou a Ouvidoria. "
            "O prazo de resposta não foi informado. Não envie dados sensíveis por aqui. 😊"
        )
        state.last_sources = PUBLIC_CHANNELS.copy()
        state.consecutive_failures = 0
        return ChatResult(
            texto=message,
            fontes=PUBLIC_CHANNELS.copy(),
            handoff=True,
            intent="falar_com_humano",
            resumo=summary,
        )

    @staticmethod
    def _unique_sources(chunks: list[Any]) -> list[dict[str, Any]]:
        unique: dict[str, dict[str, Any]] = {}
        for chunk in chunks:
            source = chunk.source()
            key = str(source.get("url") or source.get("origem_local") or "")
            if key:
                unique.setdefault(key, source)
        return list(unique.values())

    @staticmethod
    def _is_greeting(text: str) -> bool:
        return bool(re.fullmatch(r"(oi|ola|bom dia|boa tarde|boa noite|e ai)[!. ]*", text))

    @staticmethod
    def _is_limit_request(text: str) -> bool:
        return any(
            phrase in text
            for phrase in (
                "quantas perguntas",
                "limite de perguntas",
                "perguntas ainda posso",
                "quando posso perguntar de novo",
            )
        )

    @staticmethod
    def _is_source_request(text: str) -> bool:
        return any(
            phrase in text
            for phrase in ("qual e a fonte", "quais sao as fontes", "de onde veio", "manda o link")
        )

    @staticmethod
    def _is_goodbye(text: str) -> bool:
        return any(
            phrase in text
            for phrase in ("ate mais", "ate logo", "pode encerrar", "era so isso")
        )

    @staticmethod
    def _is_ambiguous(text: str) -> bool:
        has_history = "historia" in text
        has_place_or_guarana = "maues" in text or "guarana" in text or "warana" in text
        return has_history and not has_place_or_guarana and len(text.split()) <= 6
