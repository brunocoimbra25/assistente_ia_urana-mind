import sqlite3
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from fastapi.testclient import TestClient

from assistente.backend.app import app


class CatalogTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tempdir = tempfile.TemporaryDirectory()
        cls.db_path = Path(cls.tempdir.name) / "catalogo-teste.db"
        schema_path = Path(__file__).resolve().parents[1] / "base_conhecimento" / "dados" / "catalogo_schema.sql"
        with sqlite3.connect(cls.db_path) as connection:
            connection.executescript(schema_path.read_text(encoding="utf-8"))
            connection.executemany(
                "INSERT INTO categories (id, section, label) VALUES (?, ?, ?)",
                [
                    ("hospital", "health", "Hospitais"),
                    ("supermercados", "commerce", "Supermercados"),
                    ("secretarias", "public-services", "Secretarias municipais"),
                    ("fatos-municipais", "about", "Dados de Maués"),
                ],
            )
            connection.execute(
                "INSERT INTO sources VALUES (?, ?, ?, ?, ?, ?, ?)",
                ("src-teste", "Fonte fictícia de teste", "https://example.invalid/fonte", "teste_ficticio", "2026-01-01", "Registro fictício.", "validada"),
            )
            connection.execute(
                """INSERT INTO establishments
                   (id, name, category_id, section, source_id, verified_at, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                ("hospital-teste", "Hospital Fictício", "hospital", "health", "src-teste", "2026-01-01", "confirmado"),
            )
            connection.execute(
                """INSERT INTO establishments
                   (id, name, category_id, section, source_id, verified_at, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                ("mercado-pendente", "Mercado Fictício Pendente", "supermercados", "commerce", "src-teste", "2026-01-01", "pendente"),
            )
            connection.execute(
                """INSERT INTO public_services
                   (id, name, category_id, website, source_id, verified_at, status)
                   VALUES (?, ?, ?, ?, ?, ?, ?)""",
                ("secretaria-teste", "Secretaria Fictícia — SEDEMA", "secretarias", "https://example.invalid/secretaria", "src-teste", "2026-01-01", "confirmado"),
            )
            connection.execute(
                "INSERT INTO municipal_facts VALUES (?, ?, ?, ?, ?, ?, ?, ?)",
                ("populacao-teste", "populacao", "População no Censo", "10 pessoas fictícias", "2022", "src-teste", "2026-01-01", "confirmado"),
            )
        cls.db_patcher = patch("assistente.backend.catalogo.DB_PATH", cls.db_path)
        cls.db_patcher.start()
        cls.client = TestClient(app)

    @classmethod
    def tearDownClass(cls):
        cls.db_patcher.stop()
        cls.tempdir.cleanup()

    def test_catalogo_so_retorna_servicos_confirmados_com_fonte(self):
        response = self.client.get("/api/v1/catalogo", params={"section": "health"})
        self.assertEqual(response.status_code, 200)
        items = response.json()["itens"]
        self.assertTrue(items)
        self.assertTrue(all(item["source_url"].startswith("https://") for item in items))
        self.assertTrue(all(item["verified_at"] for item in items))

    def test_estabelecimentos_nao_confirmados_nao_sao_exibidos(self):
        response = self.client.get("/api/v1/catalogo", params={"section": "food"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["itens"], [])

    def test_busca_filtra_e_preserva_fonte(self):
        response = self.client.get("/api/v1/catalogo", params={"section": "public-services", "q": "SEDEMA"})
        self.assertEqual(response.status_code, 200)
        items = response.json()["itens"]
        self.assertEqual(len(items), 1)
        self.assertEqual(items[0]["name"], "Secretaria Fictícia — SEDEMA")
        self.assertEqual(items[0]["source_url"], "https://example.invalid/fonte")

    def test_fatos_exibem_ano_de_referencia_quando_aplicavel(self):
        response = self.client.get("/api/v1/fatos")
        self.assertEqual(response.status_code, 200)
        population = next(item for item in response.json()["fatos"] if item["topic"] == "populacao")
        self.assertEqual(population["reference_year"], "2022")

    def test_mapa_nao_inventa_coordenadas(self):
        response = self.client.get("/api/v1/catalogo", params={"section": "map"})
        self.assertEqual(response.status_code, 200)
        self.assertTrue(all(item["latitude"] is None and item["longitude"] is None for item in response.json()["itens"]))

    def test_catalogo_e_so_leitura(self):
        response = self.client.get("/api/v1/catalogo", params={"section": "health"})
        self.assertEqual(response.status_code, 200)
        self.assertEqual(self.client.post("/api/v1/catalogo", json={"nome": "alterar"}).status_code, 405)

    def test_frontend_envia_cabecalhos_para_nao_reutilizar_arquivos_antigos(self):
        html = self.client.get("/").text
        self.assertRegex(html, r"styles\.css\?v=\d{8}-[a-z0-9]+")
        self.assertRegex(html, r"app\.js\?v=\d{8}-[a-z0-9]+")
        for path in ("/", "/index.html", "/app.js", "/styles.css"):
            with self.subTest(path=path):
                response = self.client.get(path)
                self.assertEqual(response.status_code, 200)
                self.assertIn("no-store", response.headers.get("cache-control", ""))


if __name__ == "__main__":
    unittest.main()
