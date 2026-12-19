"""Optional live test. Requires a running local Ollama and the configured model."""
import os

import pytest
from dotenv import load_dotenv

from assistant.chat import Chat
from assistant.config import BASE, Settings


@pytest.mark.skipif(os.getenv("RUN_OLLAMA_TEST") != "1", reason="Test Ollama réel opt-in")
def test_five_turn_conversation():
    load_dotenv(BASE / ".env")
    chat = Chat(Settings.from_env())
    for question in ["Bonjour", "Je m’appelle Sami", "Comment je m’appelle ?", "Résume notre échange", "Au revoir"]:
        assert chat.reply(question, "fr")
    assert len(chat.history) == 10
