"""VoiceStudio local text-to-speech provider tool.

VoiceStudio (https://github.com/debpalash/VoiceStudio) runs a local speech
server with an OpenAI-compatible API. This tool sends narration to it, so
OpenMontage can use saved, designed or cloned voices with no per-character cost
and no audio leaving the machine.

Environment:
    VOICESTUDIO_URL       Backend URL, default http://127.0.0.1:3900
    OMNIVOICE_API_KEY     Bearer key, only needed for a remote or protected backend
    VOICESTUDIO_VOICE     Default voice (profile id or name), default "default"
    VOICESTUDIO_MODEL     Default engine id, default "tts-1" (the active engine)
    VOICESTUDIO_TIMEOUT   Seconds to wait for one request, default 300
"""

from __future__ import annotations

import io
import json
import os
import re
import shutil
import subprocess
import time
import wave
from pathlib import Path
from typing import Any

from tools.base_tool import (
    BaseTool,
    Determinism,
    ExecutionMode,
    ResourceProfile,
    RetryPolicy,
    ToolResult,
    ToolRuntime,
    ToolStability,
    ToolStatus,
    ToolTier,
)

_DEFAULT_URL = "http://127.0.0.1:3900"
_MAX_CHARS = 4096          # VoiceStudio's per-request limit
_CHUNK_CHARS = 3500        # stay well under it when splitting long scripts
_PROBE_TTL_SECONDS = 10.0
_probe_cache: dict[str, tuple[float, bool]] = {}
_FORMAT_SUFFIX = {"mp3": ".mp3", "wav": ".wav", "opus": ".opus", "flac": ".flac", "aac": ".aac", "pcm": ".pcm"}


def split_text(text: str, limit: int = _CHUNK_CHARS) -> list[str]:
    """Split a long script into pieces of at most ``limit`` characters.

    Breaks on paragraphs first, then sentences, then hard-cuts as a last resort,
    so a narration is never cut in the middle of a sentence when it can be avoided.
    """
    text = text.strip()
    if len(text) <= limit:
        return [text] if text else []

    units: list[str] = []
    for paragraph in re.split(r"\n\s*\n", text):
        paragraph = paragraph.strip()
        if not paragraph:
            continue
        if len(paragraph) <= limit:
            units.append(paragraph)
            continue
        for sentence in re.split(r"(?<=[.!?])\s+", paragraph):
            sentence = sentence.strip()
            while len(sentence) > limit:
                cut = sentence.rfind(" ", 0, limit)
                cut = cut if cut > 0 else limit
                units.append(sentence[:cut].strip())
                sentence = sentence[cut:].strip()
            if sentence:
                units.append(sentence)

    chunks: list[str] = []
    current = ""
    for unit in units:
        joined = f"{current}\n\n{unit}" if current else unit
        if len(joined) <= limit:
            current = joined
        else:
            if current:
                chunks.append(current)
            current = unit
    if current:
        chunks.append(current)
    return chunks


def join_wav(parts: list[bytes]) -> bytes:
    """Concatenate WAV byte strings that share the same format."""
    if len(parts) == 1:
        return parts[0]
    out = io.BytesIO()
    params = None
    with wave.open(out, "wb") as writer:
        for index, part in enumerate(parts):
            with wave.open(io.BytesIO(part), "rb") as reader:
                current = reader.getparams()[:3]
                if params is None:
                    params = current
                    writer.setparams(reader.getparams())
                elif current != params:
                    raise ValueError(f"chunk {index + 1} has a different audio format than chunk 1")
                writer.writeframes(reader.readframes(reader.getnframes()))
    return out.getvalue()


def wav_duration(data: bytes) -> float | None:
    try:
        with wave.open(io.BytesIO(data), "rb") as reader:
            return round(reader.getnframes() / float(reader.getframerate()), 3)
    except Exception:
        return None


class VoiceStudioTTS(BaseTool):
    name = "voicestudio_tts"
    version = "0.1.0"
    tier = ToolTier.VOICE
    capability = "tts"
    provider = "voicestudio"
    stability = ToolStability.EXPERIMENTAL
    execution_mode = ExecutionMode.SYNC
    determinism = Determinism.SEEDED
    runtime = ToolRuntime.LOCAL

    dependencies = []  # reachability is probed in get_status()
    install_instructions = (
        "Install and start VoiceStudio, then check it is up:\n"
        "  curl -fsSL https://voicestudio.sh/install | sh\n"
        "  curl http://127.0.0.1:3900/health\n"
        "Install a speech model from the app (it asks before downloading one).\n"
        "For a backend on another machine set VOICESTUDIO_URL and OMNIVOICE_API_KEY."
    )
    fallback = "piper_tts"
    fallback_tools = ["piper_tts"]
    agent_skills = ["voicestudio-freellmapi", "text-to-speech"]

    capabilities = [
        "text_to_speech",
        "voice_selection",
        "voice_cloning",
        "offline_generation",
    ]
    supports = {
        "voice_cloning": True,
        "multilingual": True,
        "offline": True,
        "native_audio": True,
        "style_instructions": True,
        "speed_control": True,
    }
    best_for = [
        "narration in a cloned or designed voice",
        "free local narration with no per-character cost",
        "privacy-sensitive scripts that must stay on the machine",
        "long scripts in many languages",
    ]
    not_good_for = [
        "machines with no VoiceStudio backend running",
        "quick previews when no speech model is installed yet",
    ]

    input_schema = {
        "type": "object",
        "required": ["text"],
        "properties": {
            "text": {
                "type": "string",
                "description": "Narration text. Scripts over 4,096 characters are split and joined automatically.",
            },
            "voice": {
                "type": "string",
                "description": "Voice profile id or name, or 'default'. Falls back to VOICESTUDIO_VOICE.",
            },
            "voice_id": {"type": "string", "description": "Alias for voice (used by tts_selector)."},
            "model": {
                "type": "string",
                "description": "VoiceStudio engine id, or an OpenAI alias such as tts-1 for the active engine.",
            },
            "language": {"type": "string", "description": "Language code such as en, sw, fr."},
            "instructions": {
                "type": "string",
                "description": "Delivery or style instruction, e.g. 'calm, warm documentary narrator'.",
            },
            "speed": {"type": "number", "default": 1.0, "minimum": 0.25, "maximum": 4.0},
            "seed": {"type": "integer", "description": "Fix the seed to reproduce a take."},
            "response_format": {
                "type": "string",
                "enum": ["wav", "mp3", "opus", "flac", "aac", "pcm"],
                "default": "wav",
                "description": "wav needs nothing extra. Compressed formats need ffmpeg on the VoiceStudio host.",
            },
            "clone_from_audio": {
                "type": "string",
                "description": "Path to a clean 5-15 second recording. Clones it into a new voice profile first.",
            },
            "clone_name": {
                "type": "string",
                "description": "Profile name for the clone. An existing profile with this name is reused.",
            },
            "output_path": {"type": "string"},
        },
    }

    resource_profile = ResourceProfile(
        cpu_cores=2, ram_mb=1024, vram_mb=0, disk_mb=50, network_required=False
    )
    retry_policy = RetryPolicy(max_retries=1, retryable_errors=["timeout"])
    idempotency_key_fields = ["text", "voice", "voice_id", "model", "language", "speed", "seed", "instructions"]
    side_effects = [
        "writes audio file to output_path",
        "may create a voice profile in VoiceStudio when clone_from_audio is set",
    ]
    user_visible_verification = ["Listen to the narration for pacing, pronunciation and voice match"]

    # ---- configuration -------------------------------------------------

    @staticmethod
    def _base_url() -> str:
        return (os.environ.get("VOICESTUDIO_URL") or _DEFAULT_URL).strip().rstrip("/") or _DEFAULT_URL

    @staticmethod
    def _headers() -> dict[str, str]:
        key = (os.environ.get("OMNIVOICE_API_KEY") or os.environ.get("VOICESTUDIO_API_KEY") or "").strip()
        return {"Authorization": f"Bearer {key}"} if key else {}

    @staticmethod
    def _timeout() -> float:
        try:
            return float(os.environ.get("VOICESTUDIO_TIMEOUT", "300"))
        except ValueError:
            return 300.0

    # ---- status --------------------------------------------------------

    def get_status(self) -> ToolStatus:
        base = self._base_url()
        now = time.monotonic()
        cached = _probe_cache.get(base)
        if cached and now - cached[0] < _PROBE_TTL_SECONDS:
            return ToolStatus.AVAILABLE if cached[1] else ToolStatus.UNAVAILABLE
        try:
            import requests

            ok = requests.get(f"{base}/health", headers=self._headers(), timeout=1.5).status_code == 200
        except Exception:
            ok = False
        _probe_cache[base] = (now, ok)
        return ToolStatus.AVAILABLE if ok else ToolStatus.UNAVAILABLE

    def estimate_cost(self, inputs: dict[str, Any]) -> float:
        return 0.0

    # ---- voice cloning -------------------------------------------------

    def _find_voice(self, name: str) -> str | None:
        import requests

        resp = requests.get(
            f"{self._base_url()}/elevenlabs/v1/voices", headers=self._headers(), timeout=30
        )
        if resp.status_code != 200:
            return None
        payload = resp.json()
        voices = payload.get("voices", []) if isinstance(payload, dict) else payload
        wanted = name.strip().casefold()
        for voice in voices:
            if str(voice.get("name", "")).strip().casefold() == wanted and voice.get("voice_id"):
                return str(voice["voice_id"])
        return None

    def _clone_voice(self, audio_path: Path, name: str, language: str | None) -> str:
        """Return the id of a profile cloned from ``audio_path``, reusing one with the same name."""
        import requests

        existing = self._find_voice(name)
        if existing:
            return existing
        data: dict[str, str] = {"name": name}
        if language:
            data["labels"] = json.dumps({"language": language})
        with audio_path.open("rb") as handle:
            resp = requests.post(
                f"{self._base_url()}/elevenlabs/v1/voices/add",
                headers=self._headers(),
                data=data,
                files={"files": (audio_path.name, handle)},
                timeout=self._timeout(),
            )
        if resp.status_code != 200:
            raise RuntimeError(f"voice cloning failed: {self._describe_error(resp)}")
        voice_id = resp.json().get("voice_id")
        if not voice_id:
            raise RuntimeError("voice cloning failed: VoiceStudio returned no voice_id")
        return str(voice_id)

    # ---- generation ----------------------------------------------------

    @staticmethod
    def _describe_error(resp: Any) -> str:
        try:
            body = resp.json()
            err = body.get("error", body) if isinstance(body, dict) else body
            message = err.get("message") if isinstance(err, dict) else None
            message = message or (body.get("detail") if isinstance(body, dict) else None) or str(err)
        except Exception:
            message = (getattr(resp, "text", "") or "").strip()[:300] or "no response body"
        return f"HTTP {resp.status_code}: {message}"

    def _speak(self, text: str, voice: str, fmt: str, inputs: dict[str, Any]) -> bytes:
        import requests

        payload: dict[str, Any] = {
            "model": inputs.get("model") or os.environ.get("VOICESTUDIO_MODEL") or "tts-1",
            "input": text,
            "voice": voice,
            "response_format": fmt,
            "speed": inputs.get("speed", 1.0),
        }
        if inputs.get("language"):
            payload["language"] = inputs["language"]
        if inputs.get("instructions"):
            payload["instruct"] = inputs["instructions"]
        if inputs.get("seed") is not None:
            payload["seed"] = inputs["seed"]

        resp = requests.post(
            f"{self._base_url()}/v1/audio/speech",
            headers={**self._headers(), "Content-Type": "application/json"},
            json=payload,
            timeout=self._timeout(),
        )
        if resp.status_code != 200:
            raise RuntimeError(self._describe_error(resp))
        content_type = resp.headers.get("Content-Type", "")
        if "json" in content_type or content_type.startswith("text/"):
            # An error body must never be written out as if it were audio.
            raise RuntimeError(f"VoiceStudio returned {content_type!r} instead of audio: {resp.text[:200]}")
        if not resp.content:
            raise RuntimeError("VoiceStudio returned an empty audio body")
        return resp.content

    @staticmethod
    def _convert(wav_path: Path, target: Path, fmt: str) -> None:
        ffmpeg = shutil.which("ffmpeg")
        if not ffmpeg:
            raise RuntimeError("ffmpeg is needed to convert joined chunks to " + fmt)
        proc = subprocess.run(
            [ffmpeg, "-y", "-loglevel", "error", "-i", str(wav_path), str(target)],
            capture_output=True,
            text=True,
            timeout=300,
        )
        if proc.returncode != 0:
            raise RuntimeError(f"ffmpeg conversion failed: {proc.stderr.strip()[:300]}")

    def execute(self, inputs: dict[str, Any]) -> ToolResult:
        start = time.time()
        text = (inputs.get("text") or "").strip()
        if not text:
            return ToolResult(success=False, error="text is required")
        if self.get_status() != ToolStatus.AVAILABLE:
            return ToolResult(
                success=False,
                error=f"VoiceStudio is not reachable at {self._base_url()}. " + self.install_instructions,
            )

        fmt = inputs.get("response_format", "wav")
        if fmt not in _FORMAT_SUFFIX:
            return ToolResult(success=False, error=f"unsupported response_format {fmt!r}")
        output_path = Path(inputs.get("output_path") or f"voicestudio_tts{_FORMAT_SUFFIX[fmt]}")

        try:
            voice = inputs.get("voice") or inputs.get("voice_id") or os.environ.get("VOICESTUDIO_VOICE") or "default"
            cloned = False
            if inputs.get("clone_from_audio"):
                reference = Path(inputs["clone_from_audio"])
                if not reference.is_file():
                    return ToolResult(success=False, error=f"clone_from_audio not found: {reference}")
                name = inputs.get("clone_name") or reference.stem
                voice = self._clone_voice(reference, name, inputs.get("language"))
                cloned = True

            chunks = split_text(text)
            if len(chunks) == 1:
                audio = self._speak(chunks[0], voice, fmt, inputs)
                final_format = fmt
                output_path.parent.mkdir(parents=True, exist_ok=True)
                output_path.write_bytes(audio)
            else:
                parts = [self._speak(chunk, voice, "wav", inputs) for chunk in chunks]
                audio = join_wav(parts)
                output_path.parent.mkdir(parents=True, exist_ok=True)
                if fmt == "wav":
                    output_path.write_bytes(audio)
                    final_format = "wav"
                else:
                    scratch = output_path.with_suffix(".joined.wav")
                    scratch.write_bytes(audio)
                    try:
                        self._convert(scratch, output_path, fmt)
                        final_format = fmt
                    finally:
                        scratch.unlink(missing_ok=True)
        except Exception as exc:
            return ToolResult(success=False, error=f"VoiceStudio TTS failed: {exc}")

        data: dict[str, Any] = {
            "provider": self.provider,
            "voice": voice,
            "voice_cloned_now": cloned,
            "model": inputs.get("model") or os.environ.get("VOICESTUDIO_MODEL") or "tts-1",
            "text_length": len(text),
            "chunks": len(chunks),
            "output": str(output_path),
            "format": final_format,
        }
        if final_format == "wav":
            duration = wav_duration(output_path.read_bytes())
            if duration is not None:
                data["audio_duration_seconds"] = duration

        return ToolResult(
            success=True,
            data=data,
            artifacts=[str(output_path)],
            cost_usd=0.0,
            duration_seconds=round(time.time() - start, 2),
            seed=inputs.get("seed"),
            model=f"voicestudio/{data['model']}",
        )
