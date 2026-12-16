"""Configura o acesso administrador sem exibir ou salvar a senha em texto puro."""

from __future__ import annotations

import base64
import getpass
import secrets
from pathlib import Path


ROOT = Path(__file__).resolve().parents[2]
ENV_PATH = ROOT / ".env"
ITERATIONS = 310_000


def password_digest(password: str, salt: str) -> str:
    import hashlib

    raw = hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt.encode("ascii"), ITERATIONS)
    return f"pbkdf2_sha256${ITERATIONS}${salt}${base64.urlsafe_b64encode(raw).decode('ascii')}"


def update_env(values: dict[str, str]) -> None:
    lines = ENV_PATH.read_text(encoding="utf-8").splitlines() if ENV_PATH.exists() else []
    remaining = dict(values)
    updated: list[str] = []
    for line in lines:
        key = line.split("=", 1)[0].strip() if "=" in line else ""
        if key in remaining:
            updated.append(f"{key}={remaining.pop(key)}")
        else:
            updated.append(line)
    updated.extend(f"{key}={value}" for key, value in remaining.items())
    ENV_PATH.write_text("\n".join(updated).rstrip() + "\n", encoding="utf-8")


def main() -> None:
    print("Configuração local do Urana Mind. A senha não será exibida nem salva em texto puro.")
    username = input("Login administrador: ").strip()
    if not username:
        raise SystemExit("Informe um login. Nenhuma alteração foi gravada.")
    if len(username) > 80:
        raise SystemExit("O login deve ter até 80 caracteres.")
    password = getpass.getpass("Digite a senha administrativa: ")
    confirmation = getpass.getpass("Digite a senha novamente: ")
    if password != confirmation:
        raise SystemExit("As senhas não coincidem. Nenhuma alteração foi gravada.")
    if len(password) < 8:
        raise SystemExit("Use uma senha com pelo menos 8 caracteres. Nenhuma alteração foi gravada.")
    salt = secrets.token_urlsafe(18)
    update_env({
        "URANA_ADMIN_USERNAME": username,
        "URANA_ADMIN_PASSWORD_HASH": password_digest(password, salt),
        "URANA_ADMIN_COOKIE_SECURE": "false",
    })
    print("Acesso configurado em .env local. Reinicie o backend para carregar as novas credenciais.")


if __name__ == "__main__":
    main()
