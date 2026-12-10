"""Transcrição temporária de áudio WAV com o Whisper.cpp local."""

from __future__ import annotations

import os
import subprocess
import tempfile
from pathlib import Path

from dotenv import load_dotenv


PROJECT_DIR = Path(__file__).resolve().parents[2]
load_dotenv(PROJECT_DIR / ".env")
DEFAULT_CLI = PROJECT_DIR / "assistente" / "local" / "whisper" / "Release" / "whisper-cli.exe"
DEFAULT_MODEL = PROJECT_DIR / "assistente" / "local" / "whisper" / "models" / "ggml-base.bin"


class WhisperUnavailable(RuntimeError):
    """O executável ou o modelo local não está instalado."""


class TranscriptionError(RuntimeError):
    """O áudio não pôde ser transcrito."""


def _configured_path(variable: str, fallback: Path) -> Path:
    configured = os.getenv(variable, "").strip()
    path = Path(configured) if configured else fallback
    return path if path.is_absolute() else PROJECT_DIR / path


def transcribe_wav(audio: bytes) -> str:
    """Transcreve WAV em memória; remove imediatamente o arquivo temporário."""
    if len(audio) < 44 or audio[:4] != b"RIFF" or audio[8:12] != b"WAVE":
        raise ValueError("O áudio precisa estar no formato WAV.")

    executable = _configured_path("WHISPER_CLI_PATH", DEFAULT_CLI)
    model = _configured_path("WHISPER_MODEL_PATH", DEFAULT_MODEL)
    if not executable.is_file() or not model.is_file():
        raise WhisperUnavailable("Whisper.cpp ou seu modelo local não foi encontrado.")

    try:
        timeout = max(1, min(180, int(os.getenv("WHISPER_TIMEOUT_SECONDS", "45"))))
    except ValueError:
        timeout = 45

    try:
        with tempfile.TemporaryDirectory(prefix="urana_whisper_") as work_dir:
            audio_path = Path(work_dir) / "pergunta.wav"
            audio_path.write_bytes(audio)
            process = subprocess.run(
                [
                    str(executable),
                    "-m", str(model),
                    "-f", str(audio_path),
                    "-l", "auto",
                    "-t", "4",
                    "-nt",
                    "-np",
                    "-ng",
                ],
                cwd=str(executable.parent),
                capture_output=True,
                text=True,
                encoding="utf-8",
                errors="replace",
                timeout=timeout,
                check=False,
            )
    except subprocess.TimeoutExpired as error:
        raise TranscriptionError("A transcrição local excedeu o tempo limite.") from error
    except OSError as error:
        raise TranscriptionError("Não foi possível iniciar o Whisper.cpp local.") from error

    if process.returncode != 0:
        raise TranscriptionError("O Whisper.cpp não conseguiu processar esse áudio.")

    text = " ".join(line.strip() for line in process.stdout.splitlines() if line.strip())
    return text.strip()
