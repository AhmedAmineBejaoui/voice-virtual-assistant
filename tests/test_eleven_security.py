"""Offline security regressions; neither audio nor credentials leave the process."""
import unittest
from unittest.mock import patch

import requests

from assistant.config import Settings
from assistant.eleven import ElevenAudio


def make_response(status, content=b""):
    response = requests.Response()
    response.status_code = status
    response._content = content
    response.headers["Location"] = "https://example.invalid/"
    return response


class ElevenSecurityTests(unittest.TestCase):
    def setUp(self):
        self.settings = Settings(provider="elevenlabs", eleven_key="dummy-secret", eleven_voice="dummy-voice")
        self.audio = ElevenAudio(self.settings)

    def test_settings_repr_does_not_include_api_key(self):
        self.assertNotIn("dummy-secret", repr(self.settings))
        self.assertNotIn("eleven_key", repr(self.settings))
        self.assertEqual(self.settings.eleven_key, "dummy-secret")

    def test_transcription_rejects_redirect_without_following_it(self):
        for status in (301, 302, 303, 307, 308):
            with self.subTest(status=status):
                with patch("assistant.eleven.requests.post", return_value=make_response(status)) as post:
                    with self.assertRaisesRegex(RuntimeError, "Transcription ElevenLabs"):
                        self.audio.transcribe(b"dummy-wav", "en")
                    post.assert_called_once()
                    self.assertIs(post.call_args.kwargs["allow_redirects"], False)

    def test_synthesis_rejects_redirect_without_playing_response(self):
        with patch("assistant.eleven.requests.post", return_value=make_response(307)) as post:
            with patch("assistant.eleven.play_mp3") as play:
                with self.assertRaisesRegex(RuntimeError, "Synthèse ElevenLabs"):
                    self.audio.speak("dummy text", "en")
                post.assert_called_once()
                self.assertIs(post.call_args.kwargs["allow_redirects"], False)
                play.assert_not_called()

    def test_successful_transcription_still_returns_text(self):
        response = make_response(200, b'{"text": " Bonjour "}')
        with patch("assistant.eleven.requests.post", return_value=response) as post:
            self.assertEqual(self.audio.transcribe(b"dummy-wav", "fr"), "Bonjour")
            self.assertIs(post.call_args.kwargs["allow_redirects"], False)

    def test_successful_synthesis_still_plays_audio(self):
        with patch("assistant.eleven.requests.post", return_value=make_response(200, b"dummy-mp3")) as post:
            with patch("assistant.eleven.play_mp3") as play:
                self.audio.speak("dummy text", "en")
                self.assertIs(post.call_args.kwargs["allow_redirects"], False)
                play.assert_called_once_with(b"dummy-mp3")
