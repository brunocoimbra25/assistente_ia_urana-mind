"""Conectores locais para SQLite, API simulada e planilha."""

from __future__ import annotations

import csv
import json
import os
import sqlite3
import time
import urllib.error
import urllib.request
from pathlib import Path
from typing import Any

from dotenv import load_dotenv


ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
load_dotenv(ASSISTENTE_DIR.parent / ".env")
BANCO_PADRAO = ASSISTENTE_DIR / "dados" / "conteudos_teste.db"
PLANILHA_PADRAO = (
    ASSISTENTE_DIR / "base_conhecimento" / "planilha" / "temas_teste.csv"
)
API_MOCK_PADRAO = "http://127.0.0.1:8000/api/v1/temas"
CHAVE_EXEMPLO = "coloque_sua_chave_aqui"


class ConnectorError(RuntimeError):
    """Erro de leitura ou indisponibilidade de uma fonte."""


class ApiConnectorError(ConnectorError):
    """Erro HTTP com status disponível para o roteador."""

    def __init__(self, message: str, status_code: int | None = None) -> None:
        super().__init__(message)
        self.status_code = status_code


class SQLiteConnector:
    """Consulta o banco de demonstração em modo estritamente somente leitura."""

    def __init__(self, path: Path = BANCO_PADRAO) -> None:
        self.path = Path(path)

    def get_by_theme(self, theme: str) -> dict[str, Any] | None:
        if not self.path.is_file():
            raise ConnectorError("Banco SQLite de demonstração não encontrado.")
        try:
            uri = f"{self.path.resolve().as_uri()}?mode=ro"
            connection = sqlite3.connect(uri, uri=True, timeout=2)
            try:
                connection.row_factory = sqlite3.Row
                row = connection.execute(
                    """
                    SELECT tema, pergunta_exemplo, resposta, fonte_url,
                           data_da_fonte, status
                    FROM conteudos_teste
                    WHERE lower(tema) = lower(?)
                    LIMIT 1
                    """,
                    (theme.strip(),),
                ).fetchone()
            finally:
                connection.close()
        except sqlite3.Error as error:
            raise ConnectorError("Falha ao consultar o banco SQLite.") from error
        return dict(row) if row is not None else None


class SpreadsheetConnector:
    """Pesquisa por tema em CSV ou XLSX local, sem alterar o arquivo."""

    def __init__(self, path: Path = PLANILHA_PADRAO) -> None:
        self.path = Path(path)

    def get_by_theme(self, theme: str) -> dict[str, str] | None:
        if not self.path.is_file():
            raise ConnectorError("Planilha de demonstração não encontrada.")
        suffix = self.path.suffix.casefold()
        try:
            if suffix == ".csv":
                records = self._read_csv()
            elif suffix == ".xlsx":
                records = self._read_xlsx()
            else:
                raise ConnectorError("Formato aceito: CSV ou XLSX.")
        except ConnectorError:
            raise
        except Exception as error:
            raise ConnectorError("Falha ao ler a planilha.") from error
        for record in records:
            if record.get("tema", "").strip().casefold() == theme.strip().casefold():
                return record
        return None

    def _read_csv(self) -> list[dict[str, str]]:
        with self.path.open("r", encoding="utf-8-sig", newline="") as stream:
            return [
                {str(key): str(value or "").strip() for key, value in row.items() if key}
                for row in csv.DictReader(stream)
            ]

    def _read_xlsx(self) -> list[dict[str, str]]:
        from openpyxl import load_workbook

        workbook = load_workbook(self.path, read_only=True, data_only=True)
        records: list[dict[str, str]] = []
        try:
            for sheet in workbook.worksheets:
                rows = sheet.iter_rows(values_only=True)
                headers = next(rows, ())
                for row in rows:
                    record: dict[str, str] = {}
                    for index, value in enumerate(row):
                        if index >= len(headers) or headers[index] is None:
                            continue
                        record[str(headers[index]).strip()] = str(value or "").strip()
                    if record:
                        records.append(record)
        finally:
            workbook.close()
        return records


class ApiConnector:
    """Consulta a rota mock local ou uma URL externa configurada explicitamente.

    A chamada não recebe a pergunta do usuário. Ela solicita apenas o catálogo
    estático de temas. Chave externa só é enviada se API_EXTERNA_URL estiver
    configurada e a chave não for o valor de exemplo.
    """

    def __init__(
        self,
        *,
        url: str | None = None,
        timeout: float | None = None,
        api_key: str | None = None,
    ) -> None:
        external_url = os.getenv("API_EXTERNA_URL", "").strip()
        configured_url = url or external_url or os.getenv(
            "API_MOCK_URL", API_MOCK_PADRAO
        )
        self.url = configured_url.strip()
        try:
            configured_timeout = float(
                timeout
                if timeout is not None
                else os.getenv("API_TIMEOUT_SECONDS", "5")
            )
        except (TypeError, ValueError):
            configured_timeout = 5.0
        self.timeout = max(configured_timeout, 0.1)
        raw_key = api_key if api_key is not None else os.getenv("API_EXTERNA_KEY", "")
        self.api_key = raw_key.strip()
        self.send_external_key = bool(external_url) and self.url == external_url

    def list_topics(self) -> dict[str, Any]:
        headers = {"Accept": "application/json"}
        if (
            self.send_external_key
            and self.api_key
            and self.api_key != CHAVE_EXEMPLO
        ):
            headers["Authorization"] = f"Bearer {self.api_key}"
        request = urllib.request.Request(self.url, headers=headers, method="GET")

        for attempt in range(2):
            try:
                with urllib.request.urlopen(request, timeout=self.timeout) as response:
                    result = json.loads(response.read().decode("utf-8"))
                if not isinstance(result, dict) or not isinstance(
                    result.get("itens"), list
                ):
                    raise ApiConnectorError("Resposta da API em formato inválido.")
                return result
            except urllib.error.HTTPError as error:
                if error.code in (429, 500, 502, 503, 504) and attempt == 0:
                    self._wait_before_retry(error)
                    continue
                raise ApiConnectorError(
                    f"API respondeu HTTP {error.code}.", error.code
                ) from error
            except (urllib.error.URLError, TimeoutError, OSError) as error:
                raise ApiConnectorError(
                    "API indisponível ou tempo de espera excedido."
                ) from error
            except (json.JSONDecodeError, UnicodeDecodeError) as error:
                raise ApiConnectorError("API devolveu JSON inválido.") from error
        raise ApiConnectorError("API indisponível após uma nova tentativa.")

    @staticmethod
    def _wait_before_retry(error: urllib.error.HTTPError) -> None:
        if error.code == 429:
            try:
                delay = min(max(float(error.headers.get("Retry-After", "1")), 0), 2)
            except (TypeError, ValueError):
                delay = 1
        else:
            delay = 0.25
        time.sleep(delay)
