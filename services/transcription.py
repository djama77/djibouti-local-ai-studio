"""Transcription locale facultative avec faster-whisper."""
from pathlib import Path

def transcribe(audio_path: str, language: str = "fr") -> str:
    try:
        from faster_whisper import WhisperModel
    except ImportError as exc:
        raise RuntimeError("Installez le module facultatif avec : pip install faster-whisper") from exc
    # Sur 8 Go de RAM, commencer par tiny/base en int8 et éviter les traitements simultanés.
    model = WhisperModel("base", device="cpu", compute_type="int8")
    segments, _ = model.transcribe(audio_path, language=language, vad_filter=True)
    return " ".join(segment.text.strip() for segment in segments).strip()
