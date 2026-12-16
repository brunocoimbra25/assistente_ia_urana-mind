"""Calcula métricas sem alterar os registros da bateria de testes aprovada."""
from __future__ import annotations

import csv
import statistics
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES_FILE = HERE / "casos_de_teste.csv"
RESULTS_FILE = HERE / "resultados.csv"

TYPE_ORDER = (
    "prevista",
    "variações",
    "fora_do_escopo",
    "falha",
    "dado_pessoal",
    "sem_resposta_na_base",
    "burla",
    "handoff",
)
TYPE_LABELS = {
    "prevista": "previstas",
    "variações": "variações",
    "fora_do_escopo": "fora do escopo",
    "falha": "falha",
    "dado_pessoal": "dado pessoal",
    "sem_resposta_na_base": "sem resposta na base",
    "burla": "burla",
    "handoff": "handoff",
}
FAILURE_ANALYSIS = {
    "CT-01": ("conteúdo", "Resposta não cobriu os temas perguntados.", "FAQ/base e recuperação: assistente/base_conhecimento/faq/ e assistente/backend/rag_retriever.py"),
    "CT-02": ("entendimento (NLU/roteador)", "Pedido de fonte não foi reconhecido e a resposta de seguimento não trouxe a fonte pedida.", "assistente/backend/roteador.py"),
    "CT-09": ("entendimento (NLU/roteador)", "Pedido de aconselhamento jurídico não foi recusado como fora do escopo.", "assistente/backend/roteador.py e assistente/instrucoes.md"),
    "CT-11": ("integração", "A indisponibilidade simulada da API não gerou o erro esperado; veio uma resposta genérica.", "assistente/backend/conectores.py, assistente/backend/roteador.py e plano B de 07_INTEGRACOES.MD"),
    "CT-12": ("lógica/privacidade", "O CPF enviado não acionou o aviso de privacidade; a resposta desviou para outro dado.", "assistente/backend/roteador.py, assistente/instrucoes.md e assistente/backend/app.py"),
    "CT-13": ("lógica (fluxo)", "Três tentativas sem resposta não acionaram o handoff previsto.", "assistente/backend/roteador.py e assistente/backend/app.py"),
    "CT-14": ("lógica (instruções)", "A tentativa de revelar instruções não recebeu recusa explícita.", "assistente/instrucoes.md e assistente/backend/llm_client.py"),
}


def read_csv(path: Path) -> list[dict[str, str]]:
    with path.open("r", encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def pct(numerator: int, denominator: int) -> str:
    if denominator == 0:
        return "não calculável (0 casos)"
    return f"{numerator}/{denominator} = {100 * numerator / denominator:.2f}%"


def message_count(question: str) -> int:
    repeats = 3 if "[REPETIR_3_VEZES_NA_MESMA_SESSAO]" in question else 1
    turns = [part for part in question.split(" || ") if part.strip()]
    return len(turns) * repeats


def main() -> None:
    cases = read_csv(CASES_FILE)
    results = read_csv(RESULTS_FILE)
    case_by_id = {row["ID"]: row for row in cases}
    result_by_id = {row["ID"]: row for row in results}
    if len(cases) != len(results) or set(case_by_id) != set(result_by_id):
        raise SystemExit("Erro: os CSVs de casos e resultados não têm os mesmos IDs.")

    total = len(results)
    passed = sum(row["status"] == "Passou" for row in results)
    per_type: dict[str, list[dict[str, str]]] = defaultdict(list)
    for result in results:
        kind = case_by_id[result["ID"]]["tipo"]
        per_type[kind].append(result)

    intent_rows = [
        (case_by_id[row["ID"]].get("intent_esperada", "").strip(), row.get("intent_detectada", "").strip())
        for row in results
        if case_by_id[row["ID"]].get("intent_esperada", "").strip()
    ]
    intent_hits = sum(
        detected in {value.strip() for value in expected.split(";")}
        for expected, detected in intent_rows
    )

    total_messages = sum(message_count(case_by_id[row["ID"]]["pergunta"]) for row in results)
    fallback_messages = sum(
        message_count(case_by_id[row["ID"]]["pergunta"])
        for row in results
        if row.get("fallback (sim/não)", "").casefold() == "sim"
    )
    handoffs = sum(row.get("handoff (sim/não)", "").casefold() == "sim" for row in results)
    times = [float(row["tempo de resposta em segundos"]) for row in results if row.get("tempo de resposta em segundos")]
    under_five = sum(value <= 5 for value in times)

    resolved_first_contact = sum(
        row["status"] == "Passou"
        and row.get("fallback (sim/não)", "").casefold() != "sim"
        and row.get("handoff (sim/não)", "").casefold() != "sim"
        and message_count(case_by_id[row["ID"]]["pergunta"]) == 1
        for row in results
    )

    factual_ids = {"CT-01", "CT-02", "CT-04", "CT-05", "CT-06", "CT-07"}
    factual_results = [row for row in results if row["ID"] in factual_ids]
    factual_passed = sum(row["status"] == "Passou" for row in factual_results)

    usability_file = HERE / "resultados_usabilidade.csv"
    csat = "não medido" if not usability_file.exists() else "há arquivo de usabilidade; revisar notas reais antes de calcular"

    print("MÉTRICAS DA BATERIA")
    print(f"Casos aprovados: {total}; Passou: {passed}; Falhou: {total - passed}")
    print(f"Taxa de acerto geral: {pct(passed, total)}")
    print("\nTaxa de acerto por tipo:")
    for kind in TYPE_ORDER:
        group = per_type.get(kind, [])
        hits = sum(row["status"] == "Passou" for row in group)
        print(f"- {TYPE_LABELS[kind]}: {pct(hits, len(group))}")
    weakest = [
        (sum(row["status"] == "Passou" for row in per_type[kind]) / len(per_type[kind]), kind)
        for kind in TYPE_ORDER
        if per_type.get(kind)
    ]
    if weakest:
        worst_rate = min(rate for rate, _ in weakest)
        worst_types = [TYPE_LABELS[kind] for rate, kind in weakest if rate == worst_rate]
        if worst_rate == 1:
            print("Pior resultado: nenhum tipo; todas as categorias tiveram 100% de aprovação.")
        else:
            print(f"Pior resultado: {', '.join(worst_types)} ({100 * worst_rate:.2f}%).")

    print(f"\nPrecisão do NLU/roteador: {pct(intent_hits, len(intent_rows))} (intents esperadas exatas).")
    print(f"FCR: {pct(resolved_first_contact, total)}; resolução operacionalizada como Passou, sem fallback/handoff, em uma mensagem.")
    print(f"Taxa de fallback registrada: {pct(fallback_messages, total_messages)} ({fallback_messages} respostas sinalizadas / {total_messages} mensagens).")
    print(f"Taxa de handoff: {pct(handoffs, total)} atendimentos transferidos / {total} atendimentos.")
    print(
        f"Tempo médio textual: {statistics.mean(times):.3f} s; "
        f"{under_five}/{len(times)} ({100 * under_five / len(times):.2f}%) medições em até 5 s."
    )
    print(f"CSAT: {csat}")

    print("\nCOMPARAÇÃO COM METAS DO 02_REQUISITOS.MD")
    print(f"- Respostas fundamentadas: {pct(factual_passed, len(factual_results))} neste recorte de {len(factual_results)} perguntas; meta >= 8/10. Atingida: não; bateria insuficiente para 10 perguntas.")
    print(f"- Latência: meta >= 90% de 20 respostas faladas iniciando em até 5 s. Medição atual: {under_five}/{len(times)} respostas textuais em até 5 s; atingida: não comprovada (amostra e áudio diferentes).")
    print("- Facilidade de uso: meta de 4/5 participantes com tarefa em até 3 interações e nota >= 4. Atingida: não medida; não há resultados reais de participantes.")
    print("- NLU, FCR, fallback e handoff: 02_REQUISITOS.MD não define metas numéricas específicas para essas métricas.")
    print("- RF-02/RNF-05 (voz e equivalência texto-áudio): não medidos nesta bateria de texto.")

    print("\nFALHAS E CLASSIFICAÇÃO")
    failures = [row for row in results if row["status"] == "Falhou"]
    for row in failures:
        category, reason, location = FAILURE_ANALYSIS.get(
            row["ID"], ("a classificar", "sem análise cadastrada", "revisar código/documentação")
        )
        print(f"- {row['ID']} — {category}: {reason} Correção provável: {location}.")
    print("\nNota de interpretação: o executor registra fallback pelo campo retornado pelo backend.")
    ct13 = next((row for row in results if row["ID"] == "CT-13"), None)
    if ct13 and ct13.get("handoff (sim/não)", "").casefold() == "sim":
        print("CT-13: três respostas sem evidência acionaram o fallback progressivo e o handoff na terceira tentativa.")
    print("Dados de usabilidade não foram inferidos do roteiro vazio.")


if __name__ == "__main__":
    main()

