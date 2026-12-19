"""Run a turn-based voice conversation in the terminal."""
from dotenv import load_dotenv

from assistant.audio import LocalAudio, record
from assistant.chat import Chat
from assistant.config import BASE, Settings
from assistant.eleven import ElevenAudio


def main():
    load_dotenv(BASE / ".env")
    try:
        settings = Settings.from_env()
    except ValueError as exc:
        print(f"Configuration invalide : {exc}")
        return 1
    audio = ElevenAudio(settings) if settings.provider == "elevenlabs" else LocalAudio(settings)
    chat = Chat(settings)
    language = "fr"
    print(f"Assistant vocal ({settings.provider}). Entrée pour enregistrer {settings.record_seconds} s.")
    print("Commandes : /lang fr|en|tn, /text, /reset, /quit")
    try:
        while True:
            command = input(f"[{language}] > ").strip()
            if command == "/quit":
                break
            if command == "/reset":
                chat.reset()
                print("Conversation réinitialisée.")
                continue
            if command.startswith("/lang"):
                parts = command.split()
                if len(parts) == 2 and parts[1] in {"fr", "en", "tn"}:
                    language = parts[1]
                    print(f"Langue : {language}")
                else:
                    print("Utilisation : /lang fr|en|tn")
                continue
            try:
                if command == "/text":
                    question = input("Question : ").strip()
                elif command == "":
                    print("Enregistrement…")
                    question = audio.transcribe(record(settings.record_seconds), language)
                    print(f"Transcription : {question}")
                else:
                    print("Commande inconnue. Utiliser /text pour saisir une question.")
                    continue
                if not question:
                    print("Aucune question détectée.")
                    continue
                answer = chat.reply(question, language)
                print(f"Assistant : {answer}")
                try:
                    audio.speak(answer, language)
                except RuntimeError as exc:
                    print(f"Lecture audio impossible : {exc} La réponse reste affichée.")
                except Exception as exc:
                    print(f"Lecture audio impossible ({type(exc).__name__}). La réponse reste affichée.")
            except RuntimeError as exc:
                print(f"Erreur : {exc}")
            except Exception as exc:
                print(f"Opération impossible ({type(exc).__name__}). Vérifier les modèles et périphériques.")
    except (KeyboardInterrupt, EOFError):
        print("\nSession terminée.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
