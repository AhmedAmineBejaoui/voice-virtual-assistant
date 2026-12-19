# Sprachassistent im Terminal

 [English](README.md) · [Deutsch](README.de.md) · [Français](README.fr.md)

Ein lokaler Sprachassistent mit Gesprächsverlauf für Französisch, Englisch und tunesisches Arabisch. ElevenLabs ist optional und muss ausdrücklich aktiviert werden.

## Architektur

Mikrofon → faster-whisper → Ollama (Qwen 2.5 3B) → Piper → Lautsprecher. Die letzten fünf Gesprächsrunden bleiben im Speicher.

## Installation

Python 3.11 und Ollama installieren und die Befehle im Repository ausführen. Falls der Server noch nicht läuft, `ollama serve` starten. Whisper lädt sein Modell beim ersten Einsatz herunter.

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
Copy-Item .env.example .env
ollama pull qwen2.5:3b
.\.venv\Scripts\python.exe download_voices.py
.\.venv\Scripts\python.exe main.py
```

## Bedienung

Enter startet eine achtsekündige Aufnahme. `/lang fr`, `/lang en` und `/lang tn` wechseln die Sprache. `/text` ermöglicht Texteingabe, `/reset` löscht den Verlauf und `/quit` beendet die Sitzung.

## Tests

Unit-Tests simulieren Netzwerkanfragen. Mit `RUN_OLLAMA_TEST=1` lässt sich der optionale Test mit fünf Gesprächsrunden gegen einen laufenden Ollama-Server ausführen.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```

## Grenzen und Datenschutz

Für tunesisches Arabisch wird eine jordanische Piper-Stimme verwendet. Aussprache und Erkennung gemischter Sprachen können variieren. Audio wird standardmäßig nicht gespeichert. Für ElevenLabs `VOICE_PROVIDER=elevenlabs`, `ELEVENLABS_API_KEY` und `ELEVENLABS_VOICE_ID` in `.env` setzen und ffmpeg installieren. Audio und Antworten werden an ElevenLabs gesendet. Kosten sind möglich. Schlüssel niemals committen.

