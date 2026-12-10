"""Mede 20 perguntas locais sem gravar perguntas, respostas ou dados pessoais."""

from __future__ import annotations

import math
import sys
import time
import uuid

from fastapi.testclient import TestClient

from assistente.backend.app import app


QUESTIONS = [
    "Onde fica Maués no estado do Amazonas?",
    "Quando Luséa foi elevada à categoria de vila?",
    "Em que ano a sede de Maués foi elevada à categoria de cidade?",
    "Qual foi a população de Maués no Censo 2022?",
    "Qual era a estimativa de população do IBGE para Maués em 2026?",
    "Qual foi o valor da produção de guaraná de Maués em 2025?",
    "Quantas toneladas de guaraná foram produzidas no Amazonas em 2025?",
    "O que posso saber sobre a Festa do Guaraná e suas datas?",
    "Cereçaporanga e Onhiámuáçabe são a mesma narrativa?",
    "Quem aparece como prefeita na estrutura da Prefeitura de Maués?",
]


def main() -> None:
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    elapsed: list[float] = []
    rows: list[tuple[int, float, int, bool]] = []
    with TestClient(app) as client:
        for round_number in range(2):
            for question_number, question in enumerate(QUESTIONS, start=1):
                started = time.perf_counter()
                response = client.post(
                    "/chat",
                    json={"mensagem": question, "sessao_id": str(uuid.uuid4())},
                )
                duration = time.perf_counter() - started
                if response.status_code != 200:
                    raise RuntimeError(
                        f"Consulta {question_number} retornou HTTP {response.status_code}."
                    )
                result = response.json()
                sources = result.get("fontes") or []
                has_sources = bool(sources)
                elapsed.append(duration)
                rows.append((question_number, duration, len(sources), has_sources))
                print(
                    f"R{round_number + 1} Q{question_number:02d} "
                    f"{duration:.2f}s | fontes={len(sources)} | "
                    f"intent={result.get('intent')} | {result.get('texto', '')}"
                )

    ordered = sorted(elapsed)
    p90 = ordered[math.ceil(0.90 * len(ordered)) - 1]
    with_sources = sum(row[3] for row in rows)
    under_five = sum(value <= 5 for value in elapsed)
    print("\nResumo (20 perguntas ao assistente; sem voz do navegador):")
    print(f"Média: {sum(elapsed) / len(elapsed):.2f}s")
    print(f"P90: {p90:.2f}s")
    print(f"Até 5s: {under_five}/20 ({under_five / 20:.0%})")
    print(f"Com fonte recuperada: {with_sources}/20")
    print("As respostas foram exibidas só no terminal e não foram gravadas em arquivo.")


if __name__ == "__main__":
    main()
