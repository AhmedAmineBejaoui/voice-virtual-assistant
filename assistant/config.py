import os
from dataclasses import dataclass, field
from pathlib import Path

BASE = Path(__file__).resolve().parent.parent
VOICE_FILES = {
    "fr": "fr_FR-siwis-medium",
    "en": "en_US-lessac-medium",
    "tn": "ar_JO-kareem-medium",
}


@dataclass
class Settings:
    provider: str = "local"
    ollama_url: str = "http://localhost:11434"
    ollama_model: str = "qwen2.5:3b"
    whisper_model: str = "base"
    record_seconds: int = 8
    eleven_key: str = field(default="", repr=False)
    eleven_voice: str = ""

    @classmethod
    def from_env(cls):
        try:
            seconds = int(os.getenv("RECORD_SECONDS", "8"))
        except ValueError as exc:
            raise ValueError("RECORD_SECONDS doit être un entier.") from exc
        provider = os.getenv("VOICE_PROVIDER", "local").lower().strip()
        if provider not in {"local", "elevenlabs"}:
            raise ValueError("VOICE_PROVIDER doit être local ou elevenlabs.")
        if not 1 <= seconds <= 30:
            raise ValueError("RECORD_SECONDS doit être compris entre 1 et 30.")
        settings = cls(
            provider=provider,
            ollama_url=os.getenv("OLLAMA_URL", "http://localhost:11434").rstrip("/"),
            ollama_model=os.getenv("OLLAMA_MODEL", "qwen2.5:3b"),
            whisper_model=os.getenv("WHISPER_MODEL", "base"),
            record_seconds=seconds,
            eleven_key=os.getenv("ELEVENLABS_API_KEY", ""),
            eleven_voice=os.getenv("ELEVENLABS_VOICE_ID", ""),
        )
        if provider == "elevenlabs" and not (settings.eleven_key and settings.eleven_voice):
            raise ValueError("Configurer ELEVENLABS_API_KEY et ELEVENLABS_VOICE_ID dans .env.")
        return settings


def voice_path(language):
    return BASE / "models" / (VOICE_FILES[language] + ".onnx")
