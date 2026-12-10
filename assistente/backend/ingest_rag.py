"""Ingere FAQ, PDF e planilhas locais no índice Chroma do assistente."""

from __future__ import annotations

import csv
import hashlib
import json
import os
import re
import urllib.error
import urllib.request
from dataclasses import dataclass
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

import chromadb
from openpyxl import load_workbook
from pypdf import PdfReader


ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
BASE_DIR = ASSISTENTE_DIR / "base_conhecimento"
SOURCE_REGISTRY = BASE_DIR / "fontes_aprovadas.json"
INDEX_DIR = ASSISTENTE_DIR / "indice"
COLLECTION_NAME = "maues_conhecimento"
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/")
EMBEDDING_MODEL = os.getenv(
    "OLLAMA_EMBEDDING_MODEL", "nomic-embed-text-v2-moe"
)
MAX_CHARS = 800
EMBED_BATCH_SIZE = 4


@dataclass(frozen=True)
class Chunk:
    text: str
    source_path: str
    source_type: str
    part: str
    status: str


def split_text(text: str, max_chars: int = MAX_CHARS) -> list[str]:
    """Divide o texto em trechos curtos sem cortar palavras."""
    paragraphs = [p.strip() for p in re.split(r"\n\s*\n", text) if p.strip()]
    output: list[str] = []
    current = ""

    for paragraph in paragraphs:
        words = paragraph.split()
        piece = ""
        for word in words:
            candidate = f"{piece} {word}".strip()
            if len(candidate) > max_chars and piece:
                if current:
                    output.append(current)
                    current = ""
                output.append(piece)
                piece = word
            else:
                piece = candidate
        if piece:
            candidate = f"{current}\n\n{piece}".strip()
            if len(candidate) > max_chars and current:
                output.append(current)
                current = piece
            else:
                current = candidate
    if current:
        output.append(current)
    return output


def status_for(text: str) -> str:
    lowered = text.casefold()
    if "a preencher" in lowered or "pendente" in lowered:
        return "pendente"
    return "conteudo_de_projeto"


def make_chunks(
    text: str, source_path: Path, source_type: str, part_prefix: str = ""
) -> list[Chunk]:
    relative = source_path.relative_to(BASE_DIR).as_posix()
    pieces = split_text(text)
    return [
        Chunk(
            text=piece,
            source_path=relative,
            source_type=source_type,
            part=f"{part_prefix}{index + 1}",
            status=status_for(piece),
        )
        for index, piece in enumerate(pieces)
    ]


def read_markdown(path: Path) -> list[Chunk]:
    return make_chunks(
        path.read_text(encoding="utf-8"), path, "faq"
    )


def read_pdf(path: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    reader = PdfReader(str(path))
    for page_number, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        chunks.extend(make_chunks(text, path, "pdf", f"pagina_{page_number}_"))
    return chunks


def read_csv(path: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        for row_number, row in enumerate(csv.DictReader(stream), start=2):
            values = [
                f"{key}: {value.strip()}"
                for key, value in row.items()
                if key and value and value.strip()
            ]
            if values:
                chunks.extend(
                    make_chunks(
                        " | ".join(values), path, "planilha", f"linha_{row_number}_"
                    )
                )
    return chunks


def read_xlsx(path: Path) -> list[Chunk]:
    chunks: list[Chunk] = []
    workbook = load_workbook(path, read_only=True, data_only=True)
    try:
        for sheet in workbook.worksheets:
            rows = sheet.iter_rows(values_only=True)
            headers = next(rows, ())
            for row_number, row in enumerate(rows, start=2):
                values = []
                for index, value in enumerate(row):
                    if value is None or str(value).strip() == "":
                        continue
                    header = (
                        str(headers[index]).strip()
                        if index < len(headers) and headers[index]
                        else f"coluna_{index + 1}"
                    )
                    values.append(f"{header}: {str(value).strip()}")
                if values:
                    chunks.extend(
                        make_chunks(
                            " | ".join(values),
                            path,
                            "planilha",
                            f"{sheet.title}_linha_{row_number}_",
                        )
                    )
    finally:
        workbook.close()
    return chunks


def collect_chunks() -> tuple[list[Chunk], int]:
    chunks: list[Chunk] = []
    file_count = 0
    for path in sorted((BASE_DIR / "faq").rglob("*.md")):
        chunks.extend(read_markdown(path))
        file_count += 1
    for path in sorted((BASE_DIR / "pdf").rglob("*.pdf")):
        chunks.extend(read_pdf(path))
        file_count += 1
    for path in sorted((BASE_DIR / "planilha").rglob("*")):
        if not path.is_file():
            continue
        if path.suffix.casefold() == ".csv":
            chunks.extend(read_csv(path))
            file_count += 1
        elif path.suffix.casefold() == ".xlsx":
            chunks.extend(read_xlsx(path))
            file_count += 1
    if not chunks:
        raise RuntimeError(f"Nenhum trecho válido encontrado em {BASE_DIR}.")
    return chunks, file_count


def embed_batch(texts: list[str]) -> list[list[float]]:
    payload = json.dumps(
        {
            "model": EMBEDDING_MODEL,
            "input": [f"search_document: {text}" for text in texts],
            "truncate": False,
        }
    ).encode("utf-8")
    request = urllib.request.Request(
        f"{OLLAMA_URL}/api/embed",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    try:
        with urllib.request.urlopen(request, timeout=300) as response:
            data: dict[str, Any] = json.loads(response.read().decode("utf-8"))
    except urllib.error.HTTPError as error:
        details = error.read().decode("utf-8", errors="replace")
        raise RuntimeError(
            f"Ollama /api/embed respondeu HTTP {error.code}: {details}"
        ) from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(
            f"Não foi possível acessar o Ollama em {OLLAMA_URL}: {error}"
        ) from error

    embeddings = data.get("embeddings")
    if not isinstance(embeddings, list) or len(embeddings) != len(texts):
        raise RuntimeError("Ollama devolveu quantidade inesperada de embeddings.")
    return embeddings


def chunk_id(chunk: Chunk) -> str:
    identity = f"{chunk.source_path}|{chunk.part}|{chunk.text}".encode("utf-8")
    return hashlib.sha256(identity).hexdigest()


def load_approved_sources() -> dict[str, dict[str, str]]:
    """Carrega somente fontes explicitamente aprovadas, com URL pública."""
    if not SOURCE_REGISTRY.is_file():
        return {}
    try:
        data = json.loads(SOURCE_REGISTRY.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as error:
        raise RuntimeError("Não foi possível ler fontes_aprovadas.json.") from error
    approved: dict[str, dict[str, str]] = {}
    for item in data.get("fontes", []):
        if not isinstance(item, dict):
            continue
        path = str(item.get("caminho") or "").strip()
        url = str(item.get("url") or "").strip()
        status = str(item.get("status") or "").strip().casefold()
        if (
            path
            and url.startswith(("https://", "http://"))
            and status == "aprovada"
        ):
            approved[path.replace("\\", "/")] = {
                "url": url,
                "data_fonte": str(item.get("data_fonte") or "").strip(),
            }
    return approved


def main() -> None:
    chunks, file_count = collect_chunks()
    approved_sources = load_approved_sources()
    imported_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    client = chromadb.PersistentClient(path=str(INDEX_DIR))
    existing = {
        getattr(collection, "name", str(collection))
        for collection in client.list_collections()
    }
    if COLLECTION_NAME in existing:
        client.delete_collection(COLLECTION_NAME)
    collection = client.create_collection(
        name=COLLECTION_NAME,
        metadata={"hnsw:space": "cosine"},
    )

    for start in range(0, len(chunks), EMBED_BATCH_SIZE):
        batch = chunks[start : start + EMBED_BATCH_SIZE]
        print(
            f"Gerando embeddings {start + 1}-{start + len(batch)}/{len(chunks)}",
            flush=True,
        )
        vectors = embed_batch([chunk.text for chunk in batch])
        collection.add(
            ids=[chunk_id(chunk) for chunk in batch],
            documents=[chunk.text for chunk in batch],
            embeddings=vectors,
            metadatas=[
                {
                    "source_path": chunk.source_path,
                    "source_type": chunk.source_type,
                    "part": chunk.part,
                    "status": chunk.status,
                    "source_status": (
                        "aprovada"
                        if chunk.source_path in approved_sources
                        else "pendente_aprovacao"
                    ),
                    "source_url": approved_sources.get(chunk.source_path, {}).get(
                        "url", ""
                    ),
                    "source_date": approved_sources.get(
                        chunk.source_path, {}
                    ).get("data_fonte", ""),
                    "imported_at": imported_at,
                }
                for chunk in batch
            ],
        )

    print(f"Arquivos lidos: {file_count}")
    print(f"Trechos indexados: {collection.count()}")
    print(f"Índice local: {INDEX_DIR}")
    print(f"Coleção: {COLLECTION_NAME}")
    print(f"Fontes aprovadas com URL: {len(approved_sources)}")


if __name__ == "__main__":
    main()
