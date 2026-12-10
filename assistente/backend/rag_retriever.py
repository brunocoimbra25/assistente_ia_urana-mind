"""Recuperação semântica local usando embeddings Ollama e Chroma."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path
from typing import Any

import chromadb

from assistente.backend.llm_client import OllamaChatClient


ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
INDEX_DIR = ASSISTENTE_DIR / "indice"
COLLECTION_NAME = "maues_conhecimento"


class RagUnavailable(RuntimeError):
    """O índice ou o modelo de embeddings não está disponível."""


@dataclass(frozen=True)
class RetrievedChunk:
    text: str
    metadata: dict[str, Any]
    distance: float | None = None

    def source(self) -> dict[str, str | None]:
        path = str(self.metadata.get("source_path") or "")
        title = Path(path).name if path else "Fonte local"
        url = str(self.metadata.get("source_url") or "").strip() or None
        source_date = str(self.metadata.get("source_date") or "").strip() or None
        imported_at = str(self.metadata.get("imported_at") or "").strip() or None
        return {
            "titulo": title,
            "origem_local": path or None,
            "url": url,
            "data": source_date,
            "data_importacao": imported_at,
        }


class ChromaRetriever:
    """Consulta somente trechos que não estão marcados como pendentes."""

    def __init__(
        self,
        *,
        embedding_client: OllamaChatClient | None = None,
        index_dir: Path = INDEX_DIR,
        collection_name: str = COLLECTION_NAME,
    ) -> None:
        self.embedding_client = embedding_client or OllamaChatClient()
        self.index_dir = Path(index_dir)
        self.collection_name = collection_name

    def retrieve(self, question: str, *, limit: int = 2) -> list[RetrievedChunk]:
        if not self.index_dir.is_dir():
            raise RagUnavailable("Índice local do RAG ainda não foi criado.")
        try:
            client = chromadb.PersistentClient(path=str(self.index_dir))
            names = {
                getattr(collection, "name", str(collection))
                for collection in client.list_collections()
            }
            if self.collection_name not in names:
                raise RagUnavailable("Coleção do RAG não encontrada.")
            collection = client.get_collection(self.collection_name)
            if collection.count() == 0:
                return []
            approved = collection.get(
                where={"source_status": "aprovada"},
                include=["metadatas"],
            ).get("ids", [])
            if not approved:
                return []
            query_embedding = self.embedding_client.embed(question)
            result = collection.query(
                query_embeddings=[query_embedding],
                n_results=max(1, limit),
                where={"source_status": "aprovada"},
                include=["documents", "metadatas", "distances"],
            )
        except RagUnavailable:
            raise
        except Exception as error:
            raise RagUnavailable(
                "Não foi possível consultar o índice ou gerar o embedding local."
            ) from error

        documents = (result.get("documents") or [[]])[0]
        metadatas = (result.get("metadatas") or [[]])[0]
        distances = (result.get("distances") or [[]])[0]
        chunks: list[RetrievedChunk] = []
        for index, text in enumerate(documents):
            if not text or index >= len(metadatas):
                continue
            distance = distances[index] if index < len(distances) else None
            chunks.append(
                RetrievedChunk(
                    text=text,
                    metadata=metadatas[index] or {},
                    distance=float(distance) if distance is not None else None,
                )
            )
        return chunks
