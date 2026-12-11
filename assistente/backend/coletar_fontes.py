"""Coleta versões locais de fontes públicas para revisão humana.

Este módulo nunca aprova fontes, altera a base ativa ou reconstrói o índice.
Execute-o manualmente; os arquivos ficam em base_conhecimento/pendentes/,
diretório ignorado pelo Git e não lido pelo ingestor do RAG.
"""

from __future__ import annotations

import hashlib
import json
import re
import urllib.error
import urllib.parse
import urllib.request
from datetime import datetime
from html.parser import HTMLParser
from io import BytesIO
from pathlib import Path
from typing import Any

from pypdf import PdfReader


ASSISTENTE_DIR = Path(__file__).resolve().parents[1]
BASE_DIR = ASSISTENTE_DIR / "base_conhecimento"
REGISTRY_PATH = BASE_DIR / "fontes_aprovadas.json"
PENDING_DIR = BASE_DIR / "pendentes"
MAX_DOWNLOAD_BYTES = 32 * 1024 * 1024
REQUEST_TIMEOUT_SECONDS = 20
USER_AGENT = "UranaMind-FontePublica/1.0 (coleta local para revisao humana)"

# A coleta fica restrita às instituições já cadastradas no registro aprovado.
ALLOWED_HOSTS = {
    "ibge.gov.br",
    "www.ibge.gov.br",
    "sema.am.gov.br",
    "www.sema.am.gov.br",
    "legisla.imprensaoficial.am.gov.br",
    "amazonastur.am.gov.br",
    "www.amazonastur.am.gov.br",
    "maues.am.gov.br",
    "www.maues.am.gov.br",
}


class _SameHostHttpsRedirect(urllib.request.HTTPRedirectHandler):
    """Não permite que uma fonte redirecione a coleta para outro domínio."""

    def redirect_request(self, request, response, code, message, headers, new_url):
        old = urllib.parse.urlsplit(request.full_url)
        new = urllib.parse.urlsplit(new_url)
        if new.scheme != "https" or (new.hostname or "").casefold() != (
            old.hostname or ""
        ).casefold():
            raise urllib.error.HTTPError(
                new_url,
                code,
                "Redirecionamento bloqueado: a fonte deve permanecer no mesmo domínio HTTPS.",
                headers,
                None,
            )
        return super().redirect_request(
            request, response, code, message, headers, new_url
        )


class _VisibleText(HTMLParser):
    """Extrai texto visível e título sem executar nem interpretar scripts."""

    _IGNORED_TAGS = {
        "script", "style", "noscript", "svg", "nav", "footer", "button", "form"
    }
    _SUPPRESSED_ATTRIBUTE = re.compile(r"cookie|consent|gdpr|privacy", re.IGNORECASE)
    _BLOCK_TAGS = {
        "address", "article", "br", "dd", "div", "h1", "h2", "h3", "h4",
        "li", "main", "p", "section", "td", "th", "tr", "ul", "ol",
    }

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._ignored_stack: list[str] = []
        self._in_title = False
        self.title_parts: list[str] = []
        self.text_parts: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        tag = tag.casefold()
        if self._ignored_stack:
            self._ignored_stack.append(tag)
            return
        attr_text = " ".join(f"{key}={value or ''}" for key, value in attrs)
        if tag in self._IGNORED_TAGS or self._SUPPRESSED_ATTRIBUTE.search(attr_text):
            self._ignored_stack.append(tag)
            return
        if tag == "title":
            self._in_title = True
        if tag in self._BLOCK_TAGS:
            self.text_parts.append("\n")

    def handle_endtag(self, tag: str) -> None:
        tag = tag.casefold()
        if self._ignored_stack:
            for index in range(len(self._ignored_stack) - 1, -1, -1):
                if self._ignored_stack[index] == tag:
                    del self._ignored_stack[index:]
                    break
            return
        if tag == "title":
            self._in_title = False
        if tag in self._BLOCK_TAGS:
            self.text_parts.append("\n")

    def handle_startendtag(
        self, tag: str, attrs: list[tuple[str, str | None]]
    ) -> None:
        self.handle_starttag(tag, attrs)
        self.handle_endtag(tag)

    def handle_data(self, data: str) -> None:
        if self._in_title:
            self.title_parts.append(data)
        if not self._ignored_stack:
            text = data.strip()
            if text:
                self.text_parts.append(text)

    @property
    def title(self) -> str:
        return _clean_text(" ".join(self.title_parts))

    @property
    def text(self) -> str:
        return _clean_text(" ".join(self.text_parts))


def _clean_text(value: str) -> str:
    value = value.replace("\xa0", " ")
    value = re.sub(r"[ \t\r\f\v]+", " ", value)
    value = re.sub(r" *\n *", "\n", value)
    value = re.sub(r"\n{3,}", "\n\n", value)
    return value.strip()


def _validate_url(url: str) -> urllib.parse.SplitResult:
    parsed = urllib.parse.urlsplit(url)
    hostname = (parsed.hostname or "").casefold()
    if parsed.scheme != "https" or hostname not in ALLOWED_HOSTS:
        raise ValueError("A URL não usa HTTPS ou não pertence a uma fonte permitida.")
    if parsed.username or parsed.password:
        raise ValueError("A URL não pode conter usuário ou senha.")
    return parsed


def _approved_sources() -> list[dict[str, Any]]:
    data = json.loads(REGISTRY_PATH.read_text(encoding="utf-8"))
    sources: list[dict[str, Any]] = []
    for item in data.get("fontes", []):
        if not isinstance(item, dict):
            continue
        if str(item.get("status", "")).casefold() != "aprovada":
            continue
        url = str(item.get("url", "")).strip()
        if not url:
            continue
        _validate_url(url)
        sources.append(item)
    return sources


def _download(url: str) -> tuple[bytes, str, str]:
    parsed = _validate_url(url)
    request = urllib.request.Request(
        url,
        headers={"User-Agent": USER_AGENT, "Accept": "text/html,application/pdf"},
        method="GET",
    )
    opener = urllib.request.build_opener(_SameHostHttpsRedirect())
    try:
        with opener.open(request, timeout=REQUEST_TIMEOUT_SECONDS) as response:
            final_url = response.geturl()
            final = _validate_url(final_url)
            if final.hostname != parsed.hostname:
                raise ValueError("A fonte redirecionou para outro domínio.")
            content_type = response.headers.get_content_type().casefold()
            if content_type not in {"text/html", "application/pdf"}:
                raise ValueError(f"Tipo de conteúdo não permitido: {content_type}.")
            declared_size = response.headers.get("Content-Length")
            if declared_size and int(declared_size) > MAX_DOWNLOAD_BYTES:
                raise ValueError("O arquivo ultrapassa o limite local de 32 MiB.")
            body = response.read(MAX_DOWNLOAD_BYTES + 1)
            if len(body) > MAX_DOWNLOAD_BYTES:
                raise ValueError("O arquivo ultrapassa o limite local de 32 MiB.")
            return body, content_type, final_url
    except urllib.error.HTTPError as error:
        raise RuntimeError(f"A fonte respondeu HTTP {error.code}.") from error
    except (urllib.error.URLError, TimeoutError) as error:
        raise RuntimeError(f"Não foi possível acessar a fonte: {error}.") from error


def _extract(body: bytes, content_type: str, url: str) -> tuple[str, str, str | None]:
    parsed = urllib.parse.urlsplit(url)
    fragment = urllib.parse.parse_qs(parsed.fragment)
    page_text = next(iter(fragment.get("page", [])), "")
    if content_type == "application/pdf" or body.startswith(b"%PDF-"):
        reader = PdfReader(BytesIO(body))
        if page_text:
            try:
                page_number = int(page_text)
            except ValueError as error:
                raise ValueError("O número de página da URL não é válido.") from error
            if page_number < 1 or page_number > len(reader.pages):
                raise ValueError(f"A página {page_number} não existe no PDF.")
            pages = [(page_number, reader.pages[page_number - 1])]
        else:
            pages = list(enumerate(reader.pages, start=1))
        text = "\n\n".join(
            f"[Página {page_number}]\n{page.extract_text() or ''}"
            for page_number, page in pages
        )
        return _clean_text(text), "PDF", f"página {page_text}" if page_text else None

    charset = "utf-8"
    try:
        from email.message import Message

        headers = Message()
        headers["content-type"] = content_type
        charset = headers.get_content_charset() or "utf-8"
    except (LookupError, ValueError):
        pass
    html = body.decode(charset, errors="replace")
    parser = _VisibleText()
    parser.feed(html)
    text = parser.text
    if not text:
        raise ValueError("A página não contém texto legível para revisão.")
    return text, parser.title or "Página HTML", None


def _safe_stem(source: dict[str, Any], index: int) -> str:
    path = Path(str(source.get("caminho", ""))).stem
    cleaned = re.sub(r"[^a-zA-Z0-9_-]+", "_", path).strip("_")
    return cleaned or f"fonte_{index:02d}"


def collect_sources() -> Path:
    """Baixa cópias de revisão sem alterar fontes ativas nem o índice RAG."""
    sources = _approved_sources()
    batch_id = datetime.now().astimezone().strftime("%Y%m%d_%H%M%S")
    batch_dir = PENDING_DIR / batch_id
    batch_dir.mkdir(parents=True, exist_ok=False)
    entries: list[dict[str, Any]] = []

    for index, source in enumerate(sources, start=1):
        url = str(source["url"]).strip()
        entry: dict[str, Any] = {
            "caminho_atual": str(source.get("caminho", "")),
            "url": url,
            "referencia_atual": str(source.get("data_fonte", "")),
            "status": "aguardando_revisao",
            "coletado_em": datetime.now().astimezone().isoformat(timespec="seconds"),
        }
        try:
            body, content_type, final_url = _download(url)
            text, title, page = _extract(body, content_type, url)
            if title == "PDF":
                title = Path(str(source.get("caminho", ""))).stem.replace("_", " ")
            if not text:
                raise ValueError("A fonte não trouxe texto extraível.")
            digest = hashlib.sha256(body).hexdigest()
            approved_digest = str(source.get("sha256_aprovado", "")).strip()
            changed = not approved_digest or digest != approved_digest
            filename = f"{index:02d}_{_safe_stem(source, index)}.txt"
            if changed:
                (batch_dir / filename).write_text(text + "\n", encoding="utf-8")
            entry.update(
                {
                    "titulo_encontrado": title,
                    "url_final": final_url,
                    "tipo": content_type,
                    "pagina_selecionada": page,
                    "caracteres_extraidos": len(text),
                    "sha256": digest,
                    "sha256_aprovado_anteriormente": approved_digest or None,
                    "status_coleta": "coletada_para_revisao" if changed else "sem_mudanca",
                }
            )
            if changed:
                entry["arquivo_para_revisao"] = filename
        except Exception as error:  # registra a falha para revisão, sem ocultar a fonte
            entry.update({"status_coleta": "falhou", "erro": str(error)})
        entries.append(entry)

    manifest = {
        "aviso": (
            "Conteúdo candidato, ainda não aprovado. Estes arquivos não entram no RAG, "
            "não alteram fontes_aprovadas.json e não podem ser usados nas respostas. "
            "A aprovação deve ser dada pelo autor depois de revisar cada item."
        ),
        "identificador_lote": batch_id,
        "fontes": entries,
    }
    manifest_path = batch_dir / "manifesto.json"
    manifest_path.write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    _write_review_summary(batch_dir, manifest)
    return batch_dir


def _write_review_summary(batch_dir: Path, manifest: dict[str, Any]) -> None:
    lines = [
        "# Fontes coletadas para revisão",
        "",
        "> Este lote está pendente. Nenhum conteúdo foi aprovado, copiado para a base ativa ou indexado.",
        "> Leia o arquivo de cada fonte e indique quais informações podem ser resumidas e aprovadas.",
        "",
    ]
    for index, source in enumerate(manifest["fontes"], start=1):
        lines.extend(
            [
                f"## Fonte {index}: {source.get('titulo_encontrado', source.get('caminho_atual'))}",
                f"- Arquivo atual relacionado: `{source.get('caminho_atual', '')}`",
                f"- URL: {source.get('url', '')}",
                f"- Coleta: {source.get('coletado_em', '')}",
                f"- Resultado: {source.get('status_coleta', '')}",
            ]
        )
        if source.get("arquivo_para_revisao"):
            lines.append(f"- Texto extraído: `{source['arquivo_para_revisao']}`")
            lines.append(f"- Tamanho extraído: {source.get('caracteres_extraidos', 0)} caracteres")
            if source.get("pagina_selecionada"):
                lines.append(f"- Trecho solicitado: {source['pagina_selecionada']}")
        elif source.get("status_coleta") == "sem_mudanca":
            lines.append("- Resultado da comparação: o conteúdo é igual ao hash da última versão aprovada.")
        elif source.get("erro"):
            lines.append(f"- Falha: {source['erro']}")
        lines.append("")
    lines.extend(
        [
            "## Aprovação",
            "",
            "A aprovação é feita pelo autor nesta conversa, fonte por fonte. Não existe aprovação automática.",
            "Depois da aprovação, o conteúdo deverá ser resumido/parafraseado, citado e só então copiado para a base ativa e reindexado.",
        ]
    )
    (batch_dir / "revisao.md").write_text("\n".join(lines) + "\n", encoding="utf-8")


def main() -> None:
    try:
        batch_dir = collect_sources()
    except (OSError, json.JSONDecodeError, ValueError) as error:
        raise SystemExit(f"Não foi possível preparar a coleta: {error}") from error
    manifest = json.loads((batch_dir / "manifesto.json").read_text(encoding="utf-8"))
    collected = sum(
        source.get("status_coleta") == "coletada_para_revisao"
        for source in manifest["fontes"]
    )
    unchanged = sum(
        source.get("status_coleta") == "sem_mudanca" for source in manifest["fontes"]
    )
    print(f"Fontes aprovadas cadastradas: {len(manifest['fontes'])}")
    print(f"Novos conteúdos aguardando revisão: {collected}")
    print(f"Fontes sem mudança desde a última aprovação: {unchanged}")
    print(f"Fontes com erro de coleta: {len(manifest['fontes']) - collected - unchanged}")
    print(f"Lote pendente: {batch_dir}")
    print(f"Resumo para revisão: {batch_dir / 'revisao.md'}")
    print("Nenhuma fonte foi aprovada ou adicionada ao índice RAG.")


if __name__ == "__main__":
    main()
