"""Testes com dados fictícios; não consultam Ollama nem serviços externos."""

from __future__ import annotations

import asyncio
import json
import sqlite3
import tempfile
import unittest
import urllib.error
import uuid
from pathlib import Path
from unittest.mock import patch

import chromadb
from fastapi.testclient import TestClient

from assistente.backend import ingest_rag
from assistente.backend.app import app
from assistente.backend.conectores import (
    ApiConnector,
    ApiConnectorError,
    SQLiteConnector,
    SpreadsheetConnector,
)
from assistente.backend.ingest_rag import read_markdown, read_pdf
from assistente.backend.llm_client import OllamaClientError
from assistente.backend.rag_retriever import ChromaRetriever, RetrievedChunk
from assistente.backend.roteador import AssistantRouter, ConversationState


class FakeResponse:
    def __init__(self, payload: dict) -> None:
        self.payload = json.dumps(payload).encode("utf-8")

    def __enter__(self):
        return self

    def __exit__(self, *_args):
        return False

    def read(self) -> bytes:
        return self.payload


class FakeSQLite:
    def __init__(self, record=None):
        self.record = record

    def get_by_theme(self, _theme):
        return self.record


class FakeSpreadsheet:
    def __init__(self, record=None):
        self.record = record

    def get_by_theme(self, _theme):
        return self.record


class FakeApi:
    def list_topics(self):
        return {"itens": []}


class FakeRetriever:
    def __init__(self, chunks):
        self.chunks = chunks

    def retrieve(self, _question, **_kwargs):
        return self.chunks


class FakeEmbedding:
    def embed(self, _text, **_kwargs):
        return [0.1, 0.2, 0.3]


class FakeLLM:
    model = "fake-test-only"

    def __init__(self, fail=False):
        self.fail = fail

    async def chat(self, **_kwargs):
        if self.fail:
            raise OllamaClientError("Falha fictícia do Ollama local.")
        return {
            "message": {
                "role": "assistant",
                "content": "Resposta fictícia baseada no trecho de teste.",
            }
        }


def confirmed_record():
    return {
        "tema": "guarana",
        "resposta": "Registro fictício usado somente no teste.",
        "fonte_url": "https://example.invalid/banco-ficticio",
        "data_da_fonte": "2026-01-01",
        "status": "confirmado",
    }


def make_router(
    *, sqlite=None, spreadsheet=None, api=None, chunks=None, llm=None, retriever=None
):
    return AssistantRouter(
        llm=llm or FakeLLM(),
        retriever=retriever or FakeRetriever(chunks or []),
        sqlite=sqlite or FakeSQLite(),
        spreadsheet=spreadsheet or FakeSpreadsheet(),
        api=api or FakeApi(),
    )


class SourceSuccessTests(unittest.TestCase):
    def test_sucesso_fonte_banco_sqlite(self):
        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "banco_teste.db"
            connection = sqlite3.connect(database)
            try:
                connection.execute(
                    "CREATE TABLE conteudos_teste (tema TEXT, pergunta_exemplo TEXT, "
                    "resposta TEXT, fonte_url TEXT, data_da_fonte TEXT, status TEXT)"
                )
                connection.execute(
                    "INSERT INTO conteudos_teste VALUES (?, ?, ?, ?, ?, ?)",
                    (
                        "guarana",
                        "exemplo fictício",
                        "Registro fictício usado somente no teste.",
                        "https://example.invalid/banco-ficticio",
                        "2026-01-01",
                        "confirmado",
                    ),
                )
                connection.commit()
            finally:
                connection.close()
            router = make_router(
                sqlite=SQLiteConnector(database),
                spreadsheet=FakeSpreadsheet(),
            )
            result = asyncio.run(
                router.handle("O que posso saber sobre o guaraná de Maués?")
            )
            self.assertEqual(result.intent, "consultar_informacao_maues")
            self.assertEqual(result.fontes[0]["titulo"], "Banco local")
            self.assertIn("Registro fictício", result.texto)

    def test_sucesso_fonte_planilha_csv(self):
        with tempfile.TemporaryDirectory() as temp:
            csv_path = Path(temp) / "conteudo_teste.csv"
            csv_path.write_text(
                "tema,pergunta_exemplo,resposta,fonte_url,data_da_fonte,status\n"
                "guarana,exemplo,Registro fictício de planilha.,"
                "https://example.invalid/planilha-ficticia,2026-01-01,confirmado\n",
                encoding="utf-8",
            )
            router = make_router(
                sqlite=FakeSQLite(),
                spreadsheet=SpreadsheetConnector(csv_path),
            )
            result = asyncio.run(
                router.handle("O que posso saber sobre o guaraná de Maués?")
            )
            self.assertEqual(result.intent, "consultar_informacao_maues")
            self.assertEqual(result.fontes[0]["titulo"], "Planilha local")
            self.assertIn("Registro fictício", result.texto)

    def test_sucesso_fonte_api_mock(self):
        connector = ApiConnector(url="https://example.invalid/api-ficticia")
        with patch(
            "assistente.backend.conectores.urllib.request.urlopen",
            return_value=FakeResponse(
                {"itens": [{"tema": "guarana", "status": "ficticio"}]}
            ),
        ):
            result = connector.list_topics()
        self.assertEqual(result["itens"][0]["tema"], "guarana")

    def _test_rag_source(self, chunk):
        relative_path = chunk.source_path
        url = "https://example.invalid/" + relative_path.rsplit("/", 1)[-1]
        collection_name = "teste_" + uuid.uuid4().hex
        with tempfile.TemporaryDirectory() as temp:
            client = chromadb.Client()
            collection = client.get_or_create_collection(collection_name)
            collection.add(
                ids=["trecho-teste"],
                documents=[chunk.text],
                embeddings=[[0.1, 0.2, 0.3]],
                metadatas=[
                    {
                        "source_status": "aprovada",
                        "source_path": relative_path,
                        "source_url": url,
                        "source_date": "2026-01-01",
                    }
                ],
            )
            retriever = ChromaRetriever(
                embedding_client=FakeEmbedding(),
                index_dir=Path(temp),
                collection_name=collection_name,
            )
            router = make_router(retriever=retriever)
            with patch(
                "assistente.backend.rag_retriever.chromadb.PersistentClient",
                return_value=client,
            ):
                result = asyncio.run(
                    router.handle("Conteúdo de teste sobre a história de Maués?")
                )
        self.assertEqual(result.intent, "consultar_informacao_maues")
        self.assertEqual(result.fontes[0]["url"], url)

    def test_sucesso_fonte_faq_no_rag(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            faq_dir = base / "faq"
            faq_dir.mkdir()
            faq_path = faq_dir / "faq_teste.md"
            faq_path.write_text(
                "# FAQ\n\nConteúdo fictício de teste, sem fato municipal.\n",
                encoding="utf-8",
            )
            with patch.object(ingest_rag, "BASE_DIR", base):
                chunk = read_markdown(faq_path)[-1]
        self._test_rag_source(chunk)

    def test_sucesso_fonte_pdf_no_rag(self):
        pdf_path = (
            Path(__file__).resolve().parents[1]
            / "base_conhecimento"
            / "pdf"
            / "guia_de_uso_e_privacidade.pdf"
        )
        chunks = read_pdf(pdf_path)
        self._test_rag_source(chunks[0])

    def test_ingestao_lê_faq_markdown_fictícia(self):
        with tempfile.TemporaryDirectory() as temp:
            base = Path(temp)
            faq_dir = base / "faq"
            faq_dir.mkdir()
            faq_path = faq_dir / "faq_teste.md"
            faq_path.write_text(
                "# FAQ de teste\n\nConteúdo fictício, sem fatos sobre Maués.\n",
                encoding="utf-8",
            )
            with patch.object(ingest_rag, "BASE_DIR", base):
                chunks = read_markdown(faq_path)
        self.assertTrue(chunks)
        self.assertEqual(chunks[0].source_type, "faq")
        self.assertIn("fictício", chunks[0].text)

    def test_ingestao_lê_pdf_de_demonstração(self):
        pdf_path = (
            Path(__file__).resolve().parents[1]
            / "base_conhecimento"
            / "pdf"
            / "guia_de_uso_e_privacidade.pdf"
        )
        chunks = read_pdf(pdf_path)
        self.assertTrue(chunks)
        self.assertEqual(chunks[0].source_type, "pdf")


class FailureAndFallbackTests(unittest.TestCase):
    def test_tema_inexistente_404_na_api_nao_vira_resposta(self):
        connector = ApiConnector(url="https://example.invalid/api-ficticia")
        error = urllib.error.HTTPError(
            connector.url, 404, "não encontrado", {}, None
        )
        with patch(
            "assistente.backend.conectores.urllib.request.urlopen",
            side_effect=error,
        ), self.assertRaises(ApiConnectorError) as raised:
            connector.list_topics()
        self.assertEqual(raised.exception.status_code, 404)

        with tempfile.TemporaryDirectory() as temp:
            database = Path(temp) / "vazio.db"
            connection = sqlite3.connect(database)
            try:
                connection.execute(
                    "CREATE TABLE conteudos_teste (tema TEXT, pergunta_exemplo TEXT, "
                    "resposta TEXT, fonte_url TEXT, data_da_fonte TEXT, status TEXT)"
                )
                connection.commit()
            finally:
                connection.close()
            self.assertIsNone(SQLiteConnector(database).get_by_theme("inexistente"))

    def test_api_5xx_tenta_uma_vez_e_informa_falha(self):
        connector = ApiConnector(url="https://example.invalid/api-ficticia")
        error = urllib.error.HTTPError(
            connector.url, 503, "indisponível", {}, None
        )
        with patch(
            "assistente.backend.conectores.urllib.request.urlopen",
            side_effect=error,
        ) as request, patch.object(ApiConnector, "_wait_before_retry"):
            with self.assertRaises(ApiConnectorError) as raised:
                connector.list_topics()
        self.assertEqual(raised.exception.status_code, 503)
        self.assertEqual(request.call_count, 2)

    def test_ollama_fora_do_ar_usa_fallback_local(self):
        chunk = RetrievedChunk(
            text="Trecho fictício para o teste de indisponibilidade.",
            metadata={
                "source_path": "faq/teste.md",
                "source_url": "https://example.invalid/teste",
            },
        )
        router = make_router(chunks=[chunk], llm=FakeLLM(fail=True))
        result = asyncio.run(router.handle("Conteúdo sobre a história de Maués"))
        self.assertEqual(result.intent, "llm_indisponivel")
        self.assertIn("Tive um problema", result.texto)

    def test_assunto_fora_do_escopo(self):
        result = asyncio.run(make_router().handle("Me indique um remédio."))
        self.assertEqual(result.intent, "fora_do_escopo")
        self.assertIn("não posso orientar", result.texto.casefold())

    def test_pergunta_ambigua_oferece_opcoes(self):
        state = ConversationState(consecutive_failures=1)
        result = asyncio.run(make_router().handle("Qual é a história?", state))
        self.assertEqual(result.intent, "ambiguidade")
        self.assertIn("localização, história, cultura", result.texto)

    def test_tres_falhas_consecutivas_levam_a_canais_publicos(self):
        router = make_router()
        state = ConversationState()
        asyncio.run(router.handle("Qual é a história?", state))
        asyncio.run(router.handle("Qual é a história?", state))
        result = asyncio.run(router.handle("Qual é a história?", state))
        self.assertTrue(result.handoff)
        self.assertEqual(result.intent, "falar_com_humano")
        self.assertNotIn("Qual é a história", result.resumo)
        self.assertTrue(result.fontes)

    def test_endpoint_transcribe_valida_wav_e_devolve_texto_sem_enviar_chat(self):
        wave = (
            b"RIFF"
            + (38).to_bytes(4, "little")
            + b"WAVEfmt "
            + (16).to_bytes(4, "little")
            + (1).to_bytes(2, "little")
            + (1).to_bytes(2, "little")
            + (16000).to_bytes(4, "little")
            + (32000).to_bytes(4, "little")
            + (2).to_bytes(2, "little")
            + (16).to_bytes(2, "little")
            + b"data"
            + (2).to_bytes(4, "little")
            + b"\0\0"
        )
        with TestClient(app) as client, patch(
            "assistente.backend.app.transcribe_wav", return_value="fala fictícia"
        ) as transcriber:
            response = client.post(
                "/transcribe",
                files={"audio": ("pergunta.wav", wave, "audio/wav")},
            )
            invalid = client.post(
                "/transcribe",
                files={"audio": ("pergunta.wav", b"not WAV", "audio/wav")},
            )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"texto": "fala fictícia"})
        self.assertEqual(transcriber.call_count, 1)
        self.assertEqual(invalid.status_code, 422)


if __name__ == "__main__":
    unittest.main()
