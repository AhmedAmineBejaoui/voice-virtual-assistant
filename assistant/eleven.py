"""Explicit opt-in ElevenLabs adapter. No network calls until used."""
import requests

from .audio import play_mp3


def _require_success(response):
    # Reject all non-2xx responses, including redirects (raise_for_status handles only 4xx/5xx).
    response.raise_for_status()
    if not 200 <= response.status_code < 300:
        raise requests.HTTPError("Unexpected ElevenLabs response status.")


class ElevenAudio:
    def __init__(self, settings):
        self.settings = settings
        self.headers = {"xi-api-key": settings.eleven_key}

    def transcribe(self, data, language):
        try:
            response = requests.post(
                "https://api.elevenlabs.io/v1/speech-to-text",
                headers=self.headers,
                data={"model_id": "scribe_v2", "language_code": {"fr": "fra", "en": "eng", "tn": "ara"}[language]},
                files={"file": ("question.wav", data, "audio/wav")},
                timeout=90,
                allow_redirects=False,
            )
            _require_success(response)
            return response.json()["text"].strip()
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            raise RuntimeError("Transcription ElevenLabs impossible. Vérifier la clé, le réseau et les crédits.") from exc

    def speak(self, text, language):
        try:
            response = requests.post(
                "https://api.elevenlabs.io/v1/text-to-speech/" + self.settings.eleven_voice,
                headers=self.headers,
                json={"text": text, "model_id": "eleven_multilingual_v2"},
                timeout=90,
                allow_redirects=False,
            )
            _require_success(response)
        except requests.RequestException as exc:
            raise RuntimeError("Synthèse ElevenLabs impossible. Vérifier la clé, la voix et les crédits.") from exc
        play_mp3(response.content)
