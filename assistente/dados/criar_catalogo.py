"""Cria o catálogo local a partir do esquema e dos dados revisados."""

from __future__ import annotations

import json
import sqlite3
from pathlib import Path
from typing import Any


ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
DATA_DIR = ASSISTENTE_DIR / "base_conhecimento" / "dados"
DB_PATH = ASSISTENTE_DIR / "dados" / "catalogo.db"

TABLE_KEYS = {
    "categories": "categories",
    "sources": "sources",
    "establishments": "establishments",
    "tourist_places": "tourist_places",
    "public_services": "public_services",
    "events": "events",
    "municipal_facts": "municipal_facts",
}


def _insert_rows(connection: sqlite3.Connection, table: str, rows: list[dict[str, Any]]) -> None:
    if not rows:
        return
    columns = [row[1] for row in connection.execute(f"PRAGMA table_info({table})")]
    valid_rows = [{key: value for key, value in row.items() if key in columns} for row in rows]
    for row in valid_rows:
        names = list(row)
        placeholders = ", ".join("?" for _ in names)
        quoted_names = ", ".join(f'"{name}"' for name in names)
        connection.execute(
            f'INSERT OR REPLACE INTO "{table}" ({quoted_names}) VALUES ({placeholders})',
            [row[name] for name in names],
        )


def create_catalog(db_path: Path = DB_PATH) -> Path:
    """Cria ou atualiza a cópia local; não substitui registros existentes."""
    schema = (DATA_DIR / "catalogo_schema.sql").read_text(encoding="utf-8")
    seed = json.loads((DATA_DIR / "catalogo_seed.json").read_text(encoding="utf-8"))
    db_path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(db_path) as connection:
        connection.executescript(schema)
        for table, key in TABLE_KEYS.items():
            _insert_rows(connection, table, seed.get(key, []))
        for table in ("tourist_places", "establishments", "public_services", "events"):
            rows = seed.get(table, [])
            _insert_rows(connection, table, rows)
            for row in rows:
                exists = connection.execute(
                    "SELECT 1 FROM update_history WHERE entity_type=? AND entity_id=? AND action='carga_inicial' LIMIT 1",
                    (table, row["id"]),
                ).fetchone()
                if not exists:
                    connection.execute(
                        """INSERT INTO update_history
                           (entity_type, entity_id, action, changed_at, source_id, notes)
                           VALUES (?, ?, 'carga_inicial', ?, ?, ?)""",
                        (table, row["id"], row.get("verified_at") or seed["verified_at"],
                         row.get("source_id"), row.get("status_note") or "Importado do arquivo de dados do projeto."),
                    )
        connection.commit()
    return db_path


if __name__ == "__main__":
    print(create_catalog())
