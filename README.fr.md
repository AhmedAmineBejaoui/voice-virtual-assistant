# Assistant vocal en terminal

 [English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Un assistant vocal local avec historique, en français, anglais et derja tunisienne. ElevenLabs reste optionnel et doit être activé explicitement.

## Architecture

Microphone → faster-whisper → Ollama (Qwen 2.5 3B) → Piper → haut-parleurs. Les cinq derniers échanges restent en mémoire.

## Installation

Installer Python 3.11 et Ollama, puis lancer les commandes à la racine du dépôt. Exécuter `ollama serve` si le serveur ne tourne pas. Whisper télécharge son modèle au premier usage.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
ollama pull qwen2.5:3b
.\.venv\Scripts\python.exe download_voices.py
.\.venv\Scripts\python.exe main.py
```

## Utilisation

Entrée lance un enregistrement de huit secondes. `/lang fr`, `/lang en` et `/lang tn` changent la langue. `/text` permet la saisie, `/reset` efface l’historique et `/quit` termine la session.

## Vérification

Les tests unitaires simulent les appels réseau. Définir `RUN_OLLAMA_TEST=1` pour tester cinq échanges avec un serveur Ollama actif.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Limites et confidentialité

La voix Piper de secours est jordanienne. La prononciation et la reconnaissance des passages mixtes peuvent varier. Aucun audio n’est conservé par défaut. Pour ElevenLabs, définir `VOICE_PROVIDER=elevenlabs`, `ELEVENLABS_API_KEY` et `ELEVENLABS_VOICE_ID` dans `.env`, puis installer ffmpeg. L’audio et les réponses sont envoyés à ElevenLabs avec des frais possibles. Ne jamais publier les clés.

