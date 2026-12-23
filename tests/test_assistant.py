from unittest.mock import Mock, patch
import io
import wave

import numpy as np
import pytest
import requests

from assistant.audio import wav_bytes
from assistant.chat import Chat
from assistant.config import Settings
from assistant.eleven import ElevenAudio


def test_settings_reject_cloud_without_credentials(monkeypatch):
    monkeypatch.setenv("VOICE_PROVIDER", "elevenlabs")
    monkeypatch.setenv("ELEVENLABS_API_KEY", "")
    monkeypatch.setenv("ELEVENLABS_VOICE_ID", "")
    with pytest.raises(ValueError, match="ELEVENLABS"):
        Settings.from_env()


def test_chat_keeps_five_turns_and_resets():
    response = Mock()
    response.json.return_value = {"message": {"content": "Bonjour"}}
    chat = Chat(Settings())
    with patch("assistant.chat.requests.post", return_value=response) as post:
        for i in range(7):
            assert chat.reply(str(i), "fr") == "Bonjour"
        assert len(chat.history) == 10
        assert post.call_args.kwargs["json"]["stream"] is False
    chat.reset()
    assert not chat.history


def test_failed_chat_does_not_add_history():
    chat = Chat(Settings())
    with patch("assistant.chat.requests.post", side_effect=requests.ConnectionError):
        with pytest.raises(RuntimeError, match="Ollama"):
            chat.reply("Hello", "en")
    assert not chat.history


def test_cloud_transcription_mocked():
    response = Mock()
    response.status_code = 200
    response.json.return_value = {"text": "Bonjour"}
    settings = Settings(provider="elevenlabs", eleven_key="test", eleven_voice="test")
    with patch("assistant.eleven.requests.post", return_value=response) as post:
        assert ElevenAudio(settings).transcribe(b"wav", "fr") == "Bonjour"
        assert post.call_args.kwargs["data"]["language_code"] == "fra"
        assert post.call_args.kwargs["allow_redirects"] is False


def test_recording_format():
    data = wav_bytes(np.array([0, 100, -100], dtype=np.int16))
    with wave.open(io.BytesIO(data), "rb") as wav:
        assert (wav.getnchannels(), wav.getsampwidth(), wav.getframerate()) == (1, 2, 16000)
        assert wav.getnframes() == 3
