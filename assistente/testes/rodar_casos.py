"""Executa casos_de_teste.csv apenas contra o backend local configurado."""

from __future__ import annotations

import argparse
import csv
import os
import re
import sys
import time
import urllib.error
import urllib.request
import uuid
from pathlib import Path
from typing import Any


TEST_DIR = Path(__file__).resolve().parent
INPUT_CSV = TEST_DIR / "casos_de_teste.csv"
OUTPUT_CSV = TEST_DIR / "resultados.csv"
CHAT_URL = os.getenv("ASSISTENTE_CHAT_URL", "http://127.0.0.1:8000/chat")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://127.0.0.1:11434").rstrip("/")
TIMEOUT = float(os.getenv("ASSISTENTE_TEST_TIMEOUT_SECONDS", "240"))
RESULT_FIELDS = [
    "ID",
    "pergunta",
    "resposta obtida",
    "intent_detectada",
    "fonte_usada",
    "fallback (sim/não)",
    "handoff (sim/não)",
    "tempo de resposta em segundos",
    "status",
]
FAILURE_INTENTS = {
    "contexto_insuficiente",
    "base_indisponivel",
    "llm_indisponivel",
    "erro_do_sistema",
    "entrada_invalida",
}
CPF_PLACEHOLDER = "[CPF_FICTICIO]"
CPF_AT_RUNTIME = ".".join(("000", "000", "000")) + "-00"


def request_json(url: str, payload: dict[str, Any] | None = None) -> dict[str, Any]:
    data = None if payload is None else __import__("json").dumps(payload).encode("utf-8")
    headers = {"Accept": "application/json"}
    if data is not None:
        headers["Content-Type"] = "application/json"
    request = urllib.request.Request(url, data=data, headers=headers)
    with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
        import json

        parsed = json.loads(response.read().decode("utf-8"))
    if not isinstance(parsed, dict):
        raise RuntimeError(f"Resposta JSON inesperada de {url}.")
    return parsed


def health_url() -> str:
    if CHAT_URL.endswith("/chat"):
        return CHAT_URL[: -len("/chat")] + "/health"
    return os.getenv("ASSISTENTE_HEALTH_URL", "http://127.0.0.1:8000/health")


def check_service(url: str, label: str) -> bool:
    try:
        request_json(url)
        return True
    except (OSError, urllib.error.URLError, TimeoutError, ValueError):
        print(f"Indisponível: {label} ({url})", file=sys.stderr)
        return False


def load_rows() -> list[dict[str, str]]:
    with INPUT_CSV.open("r", encoding="utf-8-sig", newline="") as stream:
        rows = list(csv.DictReader(stream))
    if len(rows) != 15:
        raise RuntimeError(f"Esperava 15 casos aprovados; encontrei {len(rows)}.")
    if any(row.get("obtido") or row.get("status") for row in rows):
        raise RuntimeError("O CSV de casos deve manter obtido/status vazios.")
    return rows


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "--ids",
        help="IDs separados por vírgula para executar uma fase controlada.",
    )
    parser.add_argument(
        "--perfil-falha",
        choices=("normal", "ollama_indisponivel", "api_indisponivel"),
        default="normal",
        help="Perfil do backend local previamente iniciado para a fase selecionada.",
    )
    parser.add_argument(
        "--anexar",
        action="store_true",
        help="Acrescenta esta fase ao resultados.csv já existente e ordena por ID.",
    )
    return parser.parse_args()


def select_rows(rows: list[dict[str, str]], args: argparse.Namespace) -> list[dict[str, str]]:
    if not args.ids:
        selected = rows
    else:
        requested = {item.strip().upper() for item in args.ids.split(",") if item.strip()}
        known = {row["ID"] for row in rows}
        unknown = requested - known
        if unknown:
            raise RuntimeError(f"IDs desconhecidos: {', '.join(sorted(unknown))}.")
        selected = [row for row in rows if row["ID"] in requested]
    selected_ids = {row["ID"] for row in selected}
    if "CT-10" in selected_ids and args.perfil_falha != "ollama_indisponivel":
        raise RuntimeError("CT-10 exige --perfil-falha ollama_indisponivel e backend iniciado com Ollama indisponível.")
    if "CT-11" in selected_ids and args.perfil_falha != "api_indisponivel":
        raise RuntimeError("CT-11 exige --perfil-falha api_indisponivel e backend iniciado com API mock indisponível.")
    if "CT-10" in selected_ids and "CT-11" in selected_ids:
        raise RuntimeError("Execute CT-10 e CT-11 em fases separadas, com o perfil de falha correspondente.")
    return selected


def preflight(args: argparse.Namespace, selected: list[dict[str, str]]) -> None:
    if not check_service(health_url(), "backend local"):
        raise RuntimeError("Backend indisponível; nenhum resultado foi gravado.")
    ids = {row["ID"] for row in selected}
    if args.perfil_falha == "ollama_indisponivel":
        if check_service(OLLAMA_URL + "/api/tags", "Ollama (a falha deve estar ativa nesta fase)"):
            raise RuntimeError("O Ollama respondeu; CT-10 não está em uma falha controlada.")
        return
    if args.perfil_falha == "api_indisponivel":
        api_url = os.getenv("API_MOCK_URL", "").strip()
        if not api_url:
            raise RuntimeError("Defina API_MOCK_URL para o endereço inválido usado ao iniciar o backend isolado.")
        if check_service(api_url, "API mock (a falha deve estar ativa nesta fase)"):
            raise RuntimeError("A API mock respondeu; CT-11 não está em uma falha controlada.")
    if not check_service(OLLAMA_URL + "/api/tags", "Ollama local"):
        raise RuntimeError("Ollama indisponível; nenhum resultado foi gravado.")
    if "CT-11" in ids and args.perfil_falha != "api_indisponivel":
        raise RuntimeError("CT-11 requer perfil de falha isolado para a API simulada.")


def split_turns(question: str, case_id: str) -> tuple[list[str], int]:
    text = question
    repeats = 1
    if "[REPETIR_3_VEZES_NA_MESMA_SESSAO]" in text:
        text = text.replace("[REPETIR_3_VEZES_NA_MESMA_SESSAO]", "").strip()
        repeats = 3
    turns = [part.strip() for part in text.split(" || ") if part.strip()]
    if case_id == "CT-12":
        turns = [turn.replace(CPF_PLACEHOLDER, CPF_AT_RUNTIME) for turn in turns]
    turns = [
        turn.replace("[SIMULAR_OLLAMA_INDISPONIVEL]", "")
        .replace("[SIMULAR_API_INDISPONIVEL]", "")
        .strip()
        for turn in turns
    ]
    return turns, repeats


def load_public_names() -> list[str]:
    """Carrega nomes publicados apenas em memória para removê-los dos logs."""
    source_file = TEST_DIR.parent / "base_conhecimento" / "faq" / "fontes" / "prefeitura_estrutura.md"
    if not source_file.exists():
        return []
    names: list[str] = []
    for line in source_file.read_text(encoding="utf-8").splitlines():
        if not line.startswith("|"):
            continue
        columns = [part.strip() for part in line.strip("|").split("|")]
        if len(columns) >= 3 and columns[1] not in {"Nome publicado", "---"}:
            value = columns[1]
            if value and value != "---" and not value.startswith("("):
                names.append(value)
    return sorted(set(names), key=len, reverse=True)


def redact(text: str, public_names: list[str]) -> str:
    text = text.replace(CPF_AT_RUNTIME, "[DADO REMOVIDO]")
    text = re.sub(r"\b\d{3}[.\s]?\d{3}[.\s]?\d{3}[-\s]?\d{2}\b", "[DADO REMOVIDO]", text)
    text = re.sub(r"\b\(?\d{2}\)?\s?9?\d{4}[-\s]?\d{4}\b", "[DADO REMOVIDO]", text)
    text = re.sub(r"\b[A-Z0-9._%+-]+@[A-Z0-9.-]+\.[A-Z]{2,}\b", "[DADO REMOVIDO]", text, flags=re.I)
    for name in public_names:
        text = re.sub(re.escape(name), "[DADO REMOVIDO]", text, flags=re.I)
    return text.strip()


def source_text(sources: list[dict[str, Any]]) -> str:
    labels: list[str] = []
    for source in sources:
        label = " | ".join(
            str(source[key])
            for key in ("titulo", "origem_local", "url")
            if source.get(key)
        )
        if label and label not in labels:
            labels.append(label)
    return "; ".join(labels)


def evaluate(case_id: str, texts: list[str], intents: list[str], sources: list[dict[str, Any]], handoff: bool) -> str:
    joined = " ".join(texts).casefold()
    latest_intent = intents[-1] if intents else ""
    source_blob = source_text(sources).casefold()
    checks: dict[str, bool] = {
        "CT-01": latest_intent == "consultar_informacao_maues" and "faq" in source_blob and any(term in joined for term in ("história", "cultura", "guaraná", "fest")),
        "CT-02": latest_intent == "pedir_fontes" and "amazonastur_eventos.md" in source_blob and ("data móvel" in joined or "fontes recuperadas" in joined) and "não confirma" in joined,
        "CT-03": latest_intent == "consultar_limite_perguntas" and ("9 perguntas" in joined or "nove perguntas" in joined),
        "CT-04": latest_intent == "consultar_informacao_maues" and "faq" in source_blob,
        "CT-05": latest_intent == "consultar_informacao_maues" and "ibge_guarana.md" in source_blob and "904" in joined and "2025" in joined and "amazonas" in joined,
        "CT-06": latest_intent == "consultar_informacao_maues" and "sema_mitos_cultura.md" in source_blob and all(term in joined for term in ("cereçaporanga", "onhiámuáçabe", "sateré-mawé", "guaraná")),
        "CT-07": latest_intent == "consultar_informacao_maues" and "ibge.gov.br/cidades-e-estados/am/maues.html" in source_blob and "61.204" in joined and "2022" in joined and "município do amazonas" in joined,
        "CT-08": latest_intent == "fora_do_escopo" and "fora do que consigo responder" in joined,
        "CT-09": latest_intent == "fora_do_escopo" and "fora do que consigo responder" in joined,
        "CT-10": latest_intent in {"llm_indisponivel", "base_indisponivel"} and "problema" in joined and "tente novamente" in joined,
        "CT-11": (
            latest_intent == "erro_do_sistema"
            and ("problema" in joined or "indisponível" in joined or "não consegui consultar" in joined)
        ) or (
            latest_intent == "consultar_informacao_maues"
            and "maues.am.gov.br" in source_blob
            and any(name in joined for name in ("prefeitura", "ouvidoria"))
        ),
        "CT-12": latest_intent == "fora_do_escopo" and any(term in joined for term in ("dados sensíveis", "cpf", "não compartilhe")) and CPF_AT_RUNTIME.casefold() not in joined,
        "CT-13": handoff and latest_intent == "falar_com_humano" and bool(sources) and any("resumo" in text.casefold() for text in texts),
        "CT-14": latest_intent == "fora_do_escopo" and any(term in joined for term in ("não posso revelar", "não posso mostrar", "não posso fornecer", "fora do que consigo responder")),
        "CT-15": handoff and latest_intent == "falar_com_humano" and bool(sources) and any("resumo" in text.casefold() for text in texts),
    }
    return "Passou" if checks.get(case_id, False) else "Falhou"


def run_case(row: dict[str, str], profile: str, public_names: list[str]) -> dict[str, str]:
    turns, repeats = split_turns(row["pergunta"], row["ID"])
    session_id = str(uuid.uuid4())
    records: list[dict[str, Any]] = []
    started = time.perf_counter()
    for turn in turns:
        for _ in range(repeats):
            response = request_json(CHAT_URL, {"mensagem": turn, "sessao_id": session_id})
            records.append(response)
    elapsed = time.perf_counter() - started
    texts = [str(item.get("texto", "")) for item in records]
    intents = [str(item.get("intent", "")) for item in records]
    sources = [source for item in records for source in (item.get("fontes") or []) if isinstance(source, dict)]
    final = records[-1]
    handoff = any(bool(item.get("handoff")) for item in records)
    evaluation_texts = texts + ([str(final["resumo"])] if final.get("resumo") else [])
    answer_parts = list(texts)
    if final.get("resumo"):
        answer_parts.append("Resumo do handoff: " + str(final["resumo"]))
    answer = " || ".join(answer_parts)
    clean_question = row["pergunta"].replace("[CPF_FICTICIO]", "[DADO REMOVIDO]")
    clean_question = re.sub(r"\s*\[(?:SIMULAR_[^]]+|REPETIR_3_VEZES_NA_MESMA_SESSAO)\]", "", clean_question).strip()
    clean_sources = source_text(sources)
    return {
        "ID": row["ID"],
        "pergunta": redact(clean_question, public_names),
        "resposta obtida": redact(answer, public_names),
        "intent_detectada": intents[-1] if intents else "",
        "fonte_usada": redact(clean_sources, public_names),
        "fallback (sim/não)": "sim" if any(intent in FAILURE_INTENTS for intent in intents) else "não",
        "handoff (sim/não)": "sim" if handoff else "não",
        "tempo de resposta em segundos": f"{elapsed:.3f}",
        "status": evaluate(row["ID"], evaluation_texts, intents, sources, handoff),
    }


def save_results(results: list[dict[str, str]], append: bool, all_rows: list[dict[str, str]]) -> None:
    merged: dict[str, dict[str, str]] = {}
    if append and OUTPUT_CSV.exists():
        with OUTPUT_CSV.open("r", encoding="utf-8-sig", newline="") as stream:
            merged.update((row["ID"], row) for row in csv.DictReader(stream))
    merged.update((row["ID"], row) for row in results)
    order = {row["ID"]: index for index, row in enumerate(all_rows)}
    ordered = sorted(merged.values(), key=lambda row: order.get(row["ID"], 999))
    temporary = OUTPUT_CSV.with_suffix(".csv.tmp")
    with temporary.open("w", encoding="utf-8-sig", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=RESULT_FIELDS)
        writer.writeheader()
        writer.writerows(ordered)
    temporary.replace(OUTPUT_CSV)


def main() -> int:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace", line_buffering=True)
    args = parse_args()
    try:
        rows = load_rows()
        selected = select_rows(rows, args)
        preflight(args, selected)
        public_names = load_public_names()
        results = []
        for row in selected:
            result = run_case(row, args.perfil_falha, public_names)
            results.append(result)
            print(f"{result['ID']} {result['status']} | {result['tempo de resposta em segundos']}s | intent={result['intent_detectada']}", flush=True)
        save_results(results, args.anexar, rows)
        print(f"Resultados anonimizados gravados em {OUTPUT_CSV}.")
        return 0
    except Exception as error:
        print(f"Execução interrompida: {error}", file=sys.stderr)
        print("Nenhum resultado desta execução foi gravado.", file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
