<!-- portfolio-language-guide -->
# voice-virtual-assistant

**English** · [Deutsch](#deutsch) · [Français](#français)

Local voice assistant with Whisper, Ollama and Piper. · Python

<details>
<summary>Deutsch</summary>

## Deutsch

Lokaler Sprachassistent mit Whisper, Ollama und Piper. · Python

</details>

<details>
<summary>Français</summary>

## Français

Assistant vocal local avec Whisper, Ollama et Piper. · Python

</details>

---

# Voice Virtual Assistant

 [English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

A local, turn-based voice assistant for French, English and Tunisian Arabic. Optional ElevenLabs transcription and synthesis require explicit configuration.

## Architecture

Microphone → faster-whisper → Ollama (Qwen 2.5 3B) → Piper → speakers. The last five exchanges are kept in memory.

## Setup

Install Python 3.11 and Ollama, then run the commands from the repository root. Start `ollama serve` if the Ollama server is not already running. Whisper downloads its model on first use.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
ollama pull qwen2.5:3b
.\.venv\Scripts\python.exe download_voices.py
.\.venv\Scripts\python.exe main.py
```

## Usage

Press Enter to record eight seconds. Use `/lang fr`, `/lang en` or `/lang tn` to switch languages, `/text` for keyboard input, `/reset` to clear history and `/quit` to exit.

## Verification

Unit tests use mocked network calls. Set `RUN_OLLAMA_TEST=1` to run the optional live five-turn test with a running Ollama server.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Limitations and privacy

Tunisian Arabic uses a Jordanian Piper voice, so pronunciation and mixed-language recognition may vary. Audio is not saved by default. To use ElevenLabs, set `VOICE_PROVIDER=elevenlabs`, `ELEVENLABS_API_KEY` and `ELEVENLABS_VOICE_ID` in `.env` and install ffmpeg. This sends audio and response text to ElevenLabs and may incur charges. Redirects are rejected so credentials and audio are not forwarded to a different endpoint. Never commit keys.

