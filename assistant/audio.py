"""Audio adapters. Models are loaded on first use."""
import io
import math
import subprocess
import wave

from .config import voice_path

RATE = 16000


def wav_bytes(samples, rate=RATE):
    with wave.open(buffer := io.BytesIO(), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(rate)
        wav.writeframes(samples.astype("int16").tobytes())
    return buffer.getvalue()


def record(seconds):
    import numpy as np
    import sounddevice as sd
    from scipy.signal import resample_poly

    try:
        device = sd.query_devices(kind="input")
        rate = int(device["default_samplerate"])
        samples = sd.rec(int(seconds * rate), samplerate=rate, channels=1, dtype="int16")
        sd.wait()
        samples = samples[:, 0]
        if rate != RATE:
            divisor = math.gcd(rate, RATE)
            samples = resample_poly(samples.astype(np.float32), RATE // divisor, rate // divisor)
            samples = np.clip(samples, -32768, 32767).astype(np.int16)
        return wav_bytes(samples)
    except (sd.PortAudioError, ValueError) as exc:
        raise RuntimeError("Microphone indisponible. Utiliser /text pour écrire une question.") from exc
    finally:
        sd.stop()


def play_pcm(samples, rate):
    import sounddevice as sd

    try:
        sd.play(samples, samplerate=rate)
        sd.wait()
    except (sd.PortAudioError, ValueError) as exc:
        raise RuntimeError("Lecture audio indisponible.") from exc


def play_wav(data):
    import numpy as np

    with wave.open(io.BytesIO(data), "rb") as wav:
        if wav.getsampwidth() != 2:
            raise RuntimeError("Format WAV non pris en charge.")
        samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").copy()
        if wav.getnchannels() > 1:
            samples = samples.reshape(-1, wav.getnchannels())
        rate = wav.getframerate()
    play_pcm(samples, rate)


def play_mp3(data):
    import numpy as np

    try:
        result = subprocess.run(
            ["ffmpeg", "-v", "error", "-i", "pipe:0", "-f", "s16le", "-ac", "1", "-ar", "24000", "pipe:1"],
            input=data, capture_output=True, check=True, timeout=60,
        )
    except (OSError, subprocess.SubprocessError) as exc:
        raise RuntimeError("Lecture MP3 impossible. Installer ffmpeg et vérifier le format audio.") from exc
    play_pcm(np.frombuffer(result.stdout, dtype="<i2").copy(), 24000)


class LocalAudio:
    def __init__(self, settings):
        self.settings = settings
        self.whisper = None
        self.voices = {}

    def transcribe(self, data, language):
        import numpy as np
        from faster_whisper import WhisperModel

        if self.whisper is None:
            self.whisper = WhisperModel(self.settings.whisper_model, device="cpu", compute_type="int8")
        with wave.open(io.BytesIO(data), "rb") as wav:
            samples = np.frombuffer(wav.readframes(wav.getnframes()), dtype="<i2").astype(np.float32) / 32768
        segments, _ = self.whisper.transcribe(
            samples, language="ar" if language == "tn" else language, vad_filter=True
        )
        return " ".join(segment.text.strip() for segment in segments).strip()

    def speak(self, text, language):
        from piper_tts import PiperVoice

        path = voice_path(language)
        if not path.is_file() or not path.with_suffix(".onnx.json").is_file():
            raise RuntimeError("Voix Piper absente. Exécuter download_voices.py pour la télécharger.")
        if language not in self.voices:
            self.voices[language] = PiperVoice.load(str(path))
        buffer = io.BytesIO()
        with wave.open(buffer, "wb") as wav:
            self.voices[language].synthesize_wav(text, wav)
        play_wav(buffer.getvalue())
