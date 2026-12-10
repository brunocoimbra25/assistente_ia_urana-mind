"""Cria localmente o SQLite de teste usando o seed fictício versionado."""

from pathlib import Path
import sqlite3


PASTA = Path(__file__).resolve().parent
ARQUIVO_BANCO = PASTA / "conteudos_teste.db"
ARQUIVO_SEED = Path(__file__).resolve().parents[1] / "base_conhecimento" / "dados" / "seed.sql"


def main() -> None:
    sql = ARQUIVO_SEED.read_text(encoding="utf-8")
    with sqlite3.connect(ARQUIVO_BANCO) as conexao:
        conexao.executescript(sql)
    print(f"Banco de teste criado: {ARQUIVO_BANCO}")


if __name__ == "__main__":
    main()
