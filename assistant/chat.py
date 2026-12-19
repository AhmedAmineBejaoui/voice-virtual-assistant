"""Ollama chat with bounded in-memory conversation history."""
import requests

PROMPTS = {
    "fr": "Réponds en français, brièvement et clairement, pour une conversation orale.",
    "en": "Respond in English, briefly and clearly, for a spoken conversation.",
    "tn": "جاوب بالدارجة التونسية بالحروف العربية، بطريقة طبيعية ومختصرة للمحادثة الصوتية.",
}


class Chat:
    def __init__(self, settings):
        self.settings = settings
        self.history = []

    def reset(self):
        self.history.clear()

    def reply(self, question, language):
        messages = [
            {"role": "system", "content": PROMPTS[language]},
            *self.history,
            {"role": "user", "content": question},
        ]
        try:
            response = requests.post(
                self.settings.ollama_url + "/api/chat",
                json={"model": self.settings.ollama_model, "messages": messages, "stream": False},
                timeout=180,
            )
            response.raise_for_status()
            content = response.json()["message"]["content"]
            if not isinstance(content, str) or not content.strip():
                raise ValueError("Réponse vide.")
            answer = content.strip()
        except (requests.RequestException, ValueError, KeyError, TypeError) as exc:
            raise RuntimeError("Ollama indisponible ou réponse invalide. Vérifier le serveur et le modèle.") from exc
        self.history.extend([{"role": "user", "content": question}, {"role": "assistant", "content": answer}])
        self.history = self.history[-10:]
        return answer
