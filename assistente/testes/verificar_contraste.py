"""Audita pares representativos de texto comum da paleta ativa do portal."""

from pathlib import Path


CSS_PATH = Path(__file__).resolve().parents[1] / "frontend" / "styles.css"
MINIMUM = 4.5


def luminance(color: str) -> float:
    hexadecimal = color.removeprefix("#")
    if len(hexadecimal) == 3:
        hexadecimal = "".join(character * 2 for character in hexadecimal)
    channels = [int(hexadecimal[index:index + 2], 16) / 255 for index in (0, 2, 4)]
    linear = [
        value / 12.92 if value <= 0.04045 else ((value + 0.055) / 1.055) ** 2.4
        for value in channels
    ]
    return 0.2126 * linear[0] + 0.7152 * linear[1] + 0.0722 * linear[2]


def contrast_ratio(foreground: str, background: str) -> float:
    lighter, darker = sorted(
        (luminance(foreground), luminance(background)), reverse=True
    )
    return (lighter + 0.05) / (darker + 0.05)


def main() -> int:
    css = CSS_PATH.read_text(encoding="utf-8").lower()
    pairs = [
        ("Texto principal / fundo", "#17345b", "#f3f7fc"),
        ("Texto branco / azul escuro", "#fff", "#0b3978"),
        ("Texto branco / azul principal", "#fff", "#1267c5"),
        ("Texto do balão / fundo do balão", "#1c3c62", "#eef4fb"),
        ("Link de fonte / cartão branco", "#174f91", "#fff"),
        ("Botão de resposta rápida / branco", "#234d7a", "#fff"),
        ("Texto auxiliar do banner / azul", "#e6f1ff", "#1267c5"),
        ("Destaque do título / azul", "#fff2a8", "#1267c5"),
        ("Placeholder / campo claro", "#566f8b", "#fbfdff"),
        ("Mensagem de espera / fundo claro", "#594619", "#fff9e7"),
        ("Navegação / branco", "#244568", "#fff"),
    ]
    missing = sorted({color for _, fg, bg in pairs for color in (fg, bg) if color not in css})
    if missing:
        raise SystemExit("Cores esperadas não encontradas no CSS: " + ", ".join(missing))

    failed = False
    for label, foreground, background in pairs:
        ratio = contrast_ratio(foreground, background)
        result = "PASSOU" if ratio >= MINIMUM else "FALHOU"
        print(f"{label}: {ratio:.2f}:1 — {result}")
        failed |= ratio < MINIMUM
    print(f"Mínimo exigido: {MINIMUM:.1f}:1")
    return int(failed)


if __name__ == "__main__":
    raise SystemExit(main())
