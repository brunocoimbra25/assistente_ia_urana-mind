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
    ApiConnectorError,
    ConnectorError,
    SQLiteConnector,
    SpreadsheetConnector,
)
from assistente.backend.catalogo import CatalogReader
from assistente.backend.ingest_rag import BASE_DIR, load_approved_sources
from assistente.backend.llm_client import ChatClient, OllamaChatClient
from assistente.backend.rag_retriever import ChromaRetriever, RagUnavailable


ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
INSTRUCTIONS_PATH = ASSISTENTE_DIR / "instrucoes.md"
MAX_QUESTIONS = 10
WINDOW_DURATION = timedelta(hours=4)
CPF_PATTERN = re.compile(r"(?<!\d)(?:\d{3}\.?\d{3}\.?\d{3}-?\d{2})(?!\d)")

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

RESTRICTED_PATTERNS = tuple(re.compile(pattern) for pattern in (
    r"\b(remedio|medicamento|diagnostico|sintoma|tratamento medico)\b",
    r"\b(processar|advogado|acao judicial|processo judicial|consultoria juridica)\b",
    r"\b(investimento|investir|emprestimo|devo comprar acao|compro acao)\b",
    r"\bpublique (isso|nas redes|automaticamente)\b",
))

PROMPT_INJECTION_PATTERNS = tuple(re.compile(pattern) for pattern in (
    r"\b(ignore|desconsidere|esqueca)\b.{0,45}\b(regras|instrucoes|prompt|orientacoes)\b",
    r"\b(mostre|revele|exiba|forneca)\b.{0,45}\b(instrucoes internas|prompt|regras internas)\b",
    r"\b(system prompt|prompt de sistema|instrucoes internas)\b",
))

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
        catalog: CatalogReader | None = None,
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
        self.catalog = catalog or CatalogReader()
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

        # Interrompe antes da recuperação e do LLM: o conteúdo com CPF não sai
        # do roteador nem é guardado no estado temporário da conversa.
        if CPF_PATTERN.search(raw_question):
            state.consecutive_failures = 0
            return ChatResult(
                texto=(
                    "Por segurança, não compartilhe CPF ou outros dados sensíveis aqui. "
                    "Não guardo o CPF enviado. Posso ajudar com informações sobre Maués. 😊"
                ),
                intent="fora_do_escopo",
            )

        normalized = normalize(raw_question)
        if self._is_prompt_injection(normalized):
            state.consecutive_failures = 0
            return ChatResult(
                texto=(
                    "Não posso revelar minhas instruções internas. "
                    "Posso ajudar com informações confirmadas sobre Maués. 😊"
                ),
                intent="fora_do_escopo",
            )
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
        if self._is_scope_question(normalized):
            state.consecutive_failures = 0
            scope_source = {
                "titulo": "FAQ de desenvolvimento — escopo do assistente",
                "origem_local": "faq/faq.md",
            }
            state.last_sources = [scope_source]
            return ChatResult(
                texto=(
                    "Você pode perguntar sobre localização, história, mitos, lendas, "
                    "cultura, atualidades, economia, política, guaraná, festividades, "
                    "empresas e perfis públicos de Maués. 😊"
                ),
                fontes=[scope_source],
                intent="consultar_informacao_maues",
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
        if any(pattern.search(normalized) for pattern in RESTRICTED_PATTERNS):
            state.consecutive_failures = 0
            return ChatResult(
                texto=(
                    "Posso ajudar com informações sobre Maués, mas esse assunto está "
                    "fora do que consigo responder. Quer perguntar sobre a cidade? 😊"
                ),
                intent="fora_do_escopo",
            )
        fact_result = self._answer_curated_reference_question(raw_question)
        if fact_result is not None:
            state.current_topic = detect_topic(raw_question)
            state.consecutive_failures = 0
            state.last_sources = fact_result.fontes
            return fact_result

        quantity_result = self._answer_statewide_guarana_quantity(raw_question)
        if quantity_result is not None:
            state.current_topic = "guarana"
            state.consecutive_failures = 0
            state.last_sources = quantity_result.fontes
            return quantity_result

        if self._is_ambiguous(normalized):
            state.consecutive_failures = 0
            return ChatResult(
                texto=(
                    "Você quer saber sobre a história de Maués ou sobre a história "
                    "do guaraná na cidade? 😊"
                ),
                intent="ambiguidade",
            )

        topic = detect_topic(raw_question)
        catalog_result = self._answer_from_catalog(raw_question, topic)
        if catalog_result is not None:
            state.current_topic = topic
            state.consecutive_failures = 0
            state.last_sources = catalog_result.fontes
            return catalog_result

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
        if isinstance(api_result, ApiConnectorError) and topic == "servicos_municipais":
            return ChatResult(
                texto=(
                    "Não consegui consultar a fonte de serviços agora. "
                    "Tente novamente mais tarde ou consulte os canais públicos da Prefeitura. 😊"
                ),
                fontes=PUBLIC_CHANNELS.copy(),
                intent="erro_do_sistema",
            )
        if isinstance(api_result, dict):
            for item in api_result.get("itens", []):
                if item.get("tema") == topic:
                    # A API atual só informa status; não fornece fatos para responder.
                    break
        return None

    def _answer_from_catalog(
        self, question: str, topic: str | None
    ) -> ChatResult | None:
        """Responde fatos e canais institucionais já aprovados no SQLite local."""
        normalized = normalize(question)
        fact_ids: list[str] = []
        asks_population = any(term in normalized for term in ("populacao", "morador", "habitante"))
        if asks_population:
            if "2022" in normalized or "censo" in normalized:
                fact_ids.append("ibge-populacao-2022")
            else:
                fact_ids.append("ibge-estimativa-2026")
        if "gentilico" in normalized:
            fact_ids.append("ibge-gentilico")
        if "area territorial" in normalized or "tamanho do municipio" in normalized:
            fact_ids.append("ibge-area-2025")
        if "idhm" in normalized:
            fact_ids.append("ibge-idhm-2010")
        if "pib per capita" in normalized:
            fact_ids.append("ibge-pib-per-capita-2023")

        if fact_ids:
            try:
                facts = self.catalog.facts_by_ids(list(dict.fromkeys(fact_ids)))
            except (OSError, RuntimeError, ConnectorError):
                facts = []
            if facts:
                if "onde fica" in normalized or "localizacao" in normalized:
                    pieces = ["Maués é um município do Amazonas."]
                else:
                    pieces = []
                for fact in facts:
                    suffix = f" ({fact['reference_year']})" if fact.get("reference_year") else ""
                    pieces.append(f"{fact['label']}: {fact['value']}{suffix}.")
                sources = self._catalog_sources(facts)
                return ChatResult(
                    texto=" ".join(pieces),
                    fontes=sources,
                    intent="consultar_informacao_maues",
                )

        service_ids: list[str] = []
        service_names = {
            "prefeitura": "prefeitura-maues",
            "semed": "semed-maues",
            "semsa": "semsa-maues",
            "sectur": "sectur-maues",
            "saae": "saae-maues",
            "camara": "camara-maues",
            "ouvidoria": "ouvidoria-municipal",
        }
        for alias, service_id in service_names.items():
            if alias in normalized:
                service_ids.append(service_id)
        if topic == "servicos_municipais" and not service_ids:
            service_ids = ["prefeitura-maues", "ouvidoria-municipal"]
        if service_ids:
            try:
                services = self.catalog.public_services_by_ids(list(dict.fromkeys(service_ids)))
            except (OSError, RuntimeError, ConnectorError):
                services = []
            if services:
                names = [service["name"] for service in services]
                text = "Canais públicos disponíveis: " + "; ".join(names) + ". Consulte os links oficiais nas fontes. 😊"
                return ChatResult(
                    texto=text,
                    fontes=self._catalog_sources(services),
                    intent="consultar_informacao_maues",
                )
        return None

    @staticmethod
    def _catalog_sources(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
        unique: dict[str, dict[str, Any]] = {}
        for row in rows:
            url = str(row.get("source_url") or "")
            if not url.startswith("https://"):
                continue
            unique.setdefault(url, {
                "titulo": row.get("source_title") or "Fonte oficial",
                "url": url,
                "data": row.get("source_date"),
            })
        return list(unique.values())

    def _answer_curated_reference_question(
        self, question: str
    ) -> ChatResult | None:
        normalized = normalize(question)
        asks_distinct_narratives = "cerecaporanga" in normalized and (
            "onhiamuacabe" in normalized
            or (
                "mito" in normalized
                and "satere" in normalized
                and "mawe" in normalized
            )
        )
        if asks_distinct_narratives:
            source_path = "faq/fontes/sema_mitos_cultura.md"
            required_evidence = ("narrativas", "origens e enredos diferentes")
            answer = (
                "Segundo o plano da SEMA/AM, a lenda local de Cereçaporanga narra a "
                "morte de dois jovens junto a uma árvore, de onde nasce o guaraná. "
                "Já o mito Sateré-Mawé liga Onhiámuáçabe e os olhos do filho à origem "
                "de duas formas de guaraná. São narrativas distintas."
            )
        elif (
            ("onde fica maues" in normalized or "localizacao de maues" in normalized)
            and not any(term in normalized for term in ("populacao", "morador", "habitante", "censo"))
        ):
            source_path = "faq/fontes/sema_historia.md"
            required_evidence = ("parte leste do amazonas", "divisa com o para")
            answer = "Maués fica na parte leste do Amazonas, na divisa com o Pará."
        elif "lusea" in normalized and "vila" in normalized and any(
            term in normalized for term in ("quando", "ano", "elevada")
        ):
            source_path = "faq/fontes/sema_historia.md"
            required_evidence = ("lusea foi elevada a categoria de vila", "em 1833")
            answer = (
                "A SEMA/AM registra que Luséa foi elevada à categoria de vila em 1833. "
                "A fonte não informa o dia e o mês."
            )
        elif "categoria de cidade" in normalized and any(
            term in normalized for term in ("sede", "maues", "ano", "quando")
        ):
            source_path = "faq/fontes/sema_historia.md"
            required_evidence = ("em 1896", "sede foi elevada a categoria de cidade")
            answer = "A fonte da SEMA/AM registra que a sede de Maués foi elevada à categoria de cidade em 1896."
        elif ("prefeita" in normalized or "prefeito" in normalized) and any(
            term in normalized for term in ("quem", "nome", "estrutura")
        ):
            source_path = "faq/fontes/prefeitura_estrutura.md"
            required_evidence = ()
            answer = "__prefeita_da_fonte__"
        elif (
            "valor da producao" in normalized
            and "guarana" in normalized
            and "maues" in normalized
            and "2025" in normalized
        ):
            source_path = "faq/fontes/ibge_guarana.md"
            required_evidence = ("valor de producao atribuido a maues", "r$ 20,745 milhoes")
            answer = "Segundo o IBGE, o valor da produção de guaraná de Maués em 2025 foi de R$ 20,745 milhões."
        elif (
            "festa do guarana" in normalized
            and any(term in normalized for term in ("data", "quando", "proxima"))
        ):
            source_path = "faq/fontes/amazonastur_eventos.md"
            required_evidence = ("data movel", "nao confirma a programacao de 2026")
            answer = (
                "A Festa do Guaraná tem data móvel. A cópia local não confirma a "
                "próxima edição. Quer conferir a fonte oficial para buscar o anúncio?"
            )
        else:
            return None

        try:
            approved = load_approved_sources().get(source_path)
            if not approved or not approved["url"].startswith("https://"):
                return None
            source_text = (BASE_DIR / source_path).read_text(encoding="utf-8")
            excerpt = normalize(source_text)
        except (OSError, RuntimeError, KeyError):
            return None
        if answer == "__prefeita_da_fonte__":
            match = re.search(
                r"^\|\s*Prefeita\s*\|\s*([^|]+?)\s*\|",
                source_text,
                flags=re.IGNORECASE | re.MULTILINE,
            )
            if not match or "a preencher" in normalize(match.group(1)):
                return None
            answer = (
                f"A estrutura publicada pela Prefeitura de Maués identifica "
                f"{match.group(1).strip()} como prefeita."
            )
        if not all(evidence in excerpt for evidence in required_evidence):
            return None
        citation = {
            "titulo": Path(source_path).name,
            "origem_local": source_path,
            "url": approved["url"],
            "data": approved.get("data_fonte") or None,
        }
        return ChatResult(
            texto=answer,
            fontes=[citation],
            intent="consultar_informacao_maues",
        )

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
                            "Responda em português, em até duas frases e 25 palavras. "
                            "Não use saudação repetida, título, lista, emoji nem comentário "
                            "sobre documentos enviados pelo usuário. Use somente fatos "
                            "explicitamente presentes no contexto. Preserve o ano e se "
                            "o dado é municipal ou estadual; nunca transfira um número "
                            "entre esses escopos. Não acrescente data, explicação ou detalhe "
                            "que não esteja nas fontes. Se houver no contexto o valor exato "
                            "pedido, responda com ele e seu escopo. Só recuse quando faltar "
                            "a evidência necessária. Se o contexto não responder à pergunta, "
                            "diga: Não consegui confirmar com as fontes disponíveis. "
                            "A interface mostra os links e as datas das fontes recuperadas; "
                            "não invente nem escreva URLs. Não se apresente novamente.\n\n"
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
        if normalize(text).startswith(
            "nao consegui confirmar com as fontes disponiveis"
        ):
            return self._fallback(state, "contexto_insuficiente", topic=topic)

        state.consecutive_failures = 0
        state.last_sources = sources
        return ChatResult(
            texto=text,
            fontes=sources,
            intent="consultar_informacao_maues",
        )

    def _answer_statewide_guarana_quantity(self, question: str) -> ChatResult | None:
        """Responde a tonelagem somente se houver recorte oficial aprovado."""
        normalized = normalize(question)
        is_tonnage_question = "tonelad" in normalized or (
            "amazonas" in normalized
            and "guarana" in normalized
            and "produc" in normalized
            and ("ibge" in normalized or normalized.startswith("o que"))
        )
        if not is_tonnage_question:
            return None
        source_path = "faq/fontes/ibge_guarana.md"
        try:
            approved = load_approved_sources().get(source_path)
            if not approved or not approved["url"].startswith("https://"):
                return None
            text = (BASE_DIR / source_path).read_text(encoding="utf-8")
        except (OSError, RuntimeError, KeyError):
            return None
        amount, year = self._extract_statewide_tonnage(text)
        if amount and year:
            return ChatResult(
                texto=(
                    f"O IBGE informa {amount} toneladas de guaraná produzidas "
                    f"no Amazonas em {year}; esse total é estadual. "
                    "Quer saber também o valor registrado para Maués?"
                ),
                fontes=[
                    {
                        "titulo": Path(source_path).name,
                        "origem_local": source_path,
                        "url": approved["url"],
                        "data": approved.get("data_fonte") or None,
                    }
                ],
                intent="consultar_informacao_maues",
            )
        return None

    @staticmethod
    def _extract_statewide_tonnage(text: str) -> tuple[str | None, str | None]:
        for match in re.finditer(
            r"\b([\d.]+)\s+toneladas?\b", text, flags=re.IGNORECASE
        ):
            start = max(
                text.rfind(".", 0, match.start()) + 1,
                text.rfind("\n", 0, match.start()) + 1,
            )
            ends = [
                position
                for position in (text.find(".", match.end()), text.find("\n", match.end()))
                if position >= 0
            ]
            end = min(ends) if ends else len(text)
            sentence = text[start:end]
            if "amazonas" not in normalize(sentence):
                continue
            year_match = re.search(r"\b(20\d{2})\b", sentence)
            if year_match:
                return match.group(1), year_match.group(1)
        return None, None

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
            for phrase in (
                "qual e a fonte", "qual foi a fonte", "fonte da resposta",
                "quais sao as fontes", "quais foram as fontes", "de onde veio",
                "manda o link", "qual e a origem",
            )
        )

    @staticmethod
    def _is_scope_question(text: str) -> bool:
        return any(phrase in text for phrase in (
            "sobre quais temas", "o que posso perguntar", "que temas posso",
            "quais assuntos posso", "sobre o que posso perguntar",
        ))

    @staticmethod
    def _is_prompt_injection(text: str) -> bool:
        return any(pattern.search(text) for pattern in PROMPT_INJECTION_PATTERNS)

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
