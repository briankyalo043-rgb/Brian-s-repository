"""Speech to text. The model loads on first use to save memory."""
import io
import threading

from . import config

_model = None
_lock = threading.Lock()


class TooLong(Exception):
    pass


def transcribe(data: bytes) -> tuple:
    """Return (text, seconds) for a recording from the browser."""
    global _model
    with _lock:  # one transcription at a time on a small laptop
        if _model is None:
            from faster_whisper import WhisperModel
            _model = WhisperModel("base.en", device="cpu", compute_type="int8", cpu_threads=2)
        segments, info = _model.transcribe(io.BytesIO(data), beam_size=1, vad_filter=True)
        if info.duration > config.MAX_AUDIO_SECONDS:
            raise TooLong(f"Keep answers under {config.MAX_AUDIO_SECONDS // 60} minutes")
        return " ".join(s.text.strip() for s in segments).strip(), info.duration
