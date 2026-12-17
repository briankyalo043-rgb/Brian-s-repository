"""Tests for the VoiceStudio and FreeLLMAPI tools, run against mock servers."""

from __future__ import annotations

import io
import wave
from pathlib import Path

import pytest

from mock_services import FAKE_MP4, PNG_BYTES
from tools.audio.voicestudio_tts import VoiceStudioTTS, join_wav, split_text
from tools.base_tool import ToolStatus
from tools.graphics.freellmapi_image import FreeLLMAPIImage
from tools.tool_registry import ToolRegistry
from tools.video.freellmapi_video import FreeLLMAPIVideo


def wav_seconds(path: Path) -> float:
    with wave.open(io.BytesIO(path.read_bytes()), "rb") as reader:
        return reader.getnframes() / reader.getframerate()


# ---------------------------------------------------------------- text splitting

class TestSplitText:
    def test_short_text_is_one_chunk(self):
        assert split_text("Hello there.") == ["Hello there."]

    def test_empty_text_has_no_chunks(self):
        assert split_text("   ") == []

    def test_chunks_respect_the_limit_and_keep_every_word(self):
        sentence = "This is one sentence of narration that goes on a little. "
        text = (sentence * 40 + "\n\n") * 6
        chunks = split_text(text, limit=500)
        assert len(chunks) > 1
        assert all(len(chunk) <= 500 for chunk in chunks)
        assert " ".join(" ".join(chunks).split()) == " ".join(text.split())

    def test_one_giant_sentence_is_hard_cut(self):
        text = "word " * 2000
        chunks = split_text(text, limit=300)
        assert all(len(chunk) <= 300 for chunk in chunks)
        assert sum(len(chunk.split()) for chunk in chunks) == 2000

    def test_join_wav_rejects_mismatched_formats(self):
        from mock_services import make_wav

        with pytest.raises(ValueError):
            join_wav([make_wav(0.1, 16000), make_wav(0.1, 22050)])


# --------------------------------------------------------------------- VoiceStudio

class TestVoiceStudioStatus:
    def test_unavailable_when_nothing_listens(self, monkeypatch):
        monkeypatch.setenv("VOICESTUDIO_URL", "http://127.0.0.1:9")
        assert VoiceStudioTTS().get_status() == ToolStatus.UNAVAILABLE

    def test_available_when_health_is_ok(self, voicestudio_env):
        assert VoiceStudioTTS().get_status() == ToolStatus.AVAILABLE

    def test_unavailable_while_backend_is_starting(self, voicestudio_env):
        voicestudio_env.state.health_status = 503
        assert VoiceStudioTTS().get_status() == ToolStatus.UNAVAILABLE

    def test_execute_explains_how_to_install_when_down(self, monkeypatch, tmp_path):
        monkeypatch.setenv("VOICESTUDIO_URL", "http://127.0.0.1:9")
        result = VoiceStudioTTS().execute({"text": "hi", "output_path": str(tmp_path / "x.wav")})
        assert result.success is False
        assert "not reachable" in result.error and "voicestudio.sh" in result.error


class TestVoiceStudioSpeech:
    def test_writes_audio_and_sends_the_right_request(self, voicestudio_env, tmp_path):
        out = tmp_path / "narration.wav"
        result = VoiceStudioTTS().execute({
            "text": "Welcome to the show.",
            "voice": "my-voice",
            "language": "en",
            "instructions": "calm and warm",
            "speed": 1.1,
            "seed": 7,
            "output_path": str(out),
        })
        assert result.success, result.error
        assert out.read_bytes()[:4] == b"RIFF"
        assert result.data["audio_duration_seconds"] == pytest.approx(0.5, abs=0.01)
        assert result.cost_usd == 0.0
        sent = voicestudio_env.state.find("/v1/audio/speech")[0]["json"]
        assert sent == {
            "model": "tts-1",
            "input": "Welcome to the show.",
            "voice": "my-voice",
            "response_format": "wav",
            "speed": 1.1,
            "language": "en",
            "instruct": "calm and warm",
            "seed": 7,
        }

    def test_voice_falls_back_to_voice_id_then_env_then_default(self, voicestudio_env, monkeypatch, tmp_path):
        tool = VoiceStudioTTS()
        tool.execute({"text": "a", "voice_id": "from-selector", "output_path": str(tmp_path / "a.wav")})
        monkeypatch.setenv("VOICESTUDIO_VOICE", "from-env")
        tool.execute({"text": "b", "output_path": str(tmp_path / "b.wav")})
        monkeypatch.delenv("VOICESTUDIO_VOICE")
        tool.execute({"text": "c", "output_path": str(tmp_path / "c.wav")})
        voices = [r["json"]["voice"] for r in voicestudio_env.state.find("/v1/audio/speech")]
        assert voices == ["from-selector", "from-env", "default"]

    def test_bearer_key_is_sent_only_when_configured(self, voicestudio_env, monkeypatch, tmp_path):
        tool = VoiceStudioTTS()
        tool.execute({"text": "a", "output_path": str(tmp_path / "a.wav")})
        monkeypatch.setenv("OMNIVOICE_API_KEY", "secret")
        tool.execute({"text": "b", "output_path": str(tmp_path / "b.wav")})
        first, second = voicestudio_env.state.find("/v1/audio/speech")
        assert "authorization" not in first["headers"]
        assert second["headers"]["authorization"] == "Bearer secret"

    def test_long_script_is_split_and_joined(self, voicestudio_env, tmp_path):
        paragraph = "This is a sentence of narration. " * 60  # about 2,000 characters
        text = "\n\n".join([paragraph] * 5)  # about 10,000 characters
        out = tmp_path / "long.wav"
        result = VoiceStudioTTS().execute({"text": text, "output_path": str(out)})
        assert result.success, result.error
        calls = voicestudio_env.state.find("/v1/audio/speech")
        assert len(calls) == result.data["chunks"] >= 3
        assert all(len(call["json"]["input"]) <= 4096 for call in calls)
        assert wav_seconds(out) == pytest.approx(0.5 * len(calls), abs=0.05)

    def test_http_error_is_reported_not_saved(self, voicestudio_env, tmp_path):
        voicestudio_env.state.speech_status = 400
        out = tmp_path / "bad.wav"
        result = VoiceStudioTTS().execute({"text": "hi", "output_path": str(out)})
        assert result.success is False
        assert "engine not ready" in result.error
        assert not out.exists()

    def test_json_body_with_200_is_never_saved_as_audio(self, voicestudio_env, tmp_path):
        voicestudio_env.state.speech_json_ok = True
        out = tmp_path / "bad.wav"
        result = VoiceStudioTTS().execute({"text": "hi", "output_path": str(out)})
        assert result.success is False
        assert not out.exists()

    def test_rejects_empty_text_and_bad_format(self, voicestudio_env, tmp_path):
        tool = VoiceStudioTTS()
        assert tool.execute({"text": "  "}).success is False
        assert tool.execute({"text": "hi", "response_format": "ogg"}).success is False


class TestVoiceStudioCloning:
    def test_clones_once_then_reuses_the_profile(self, voicestudio_env, tmp_path):
        reference = tmp_path / "me.wav"
        reference.write_bytes(b"RIFF....WAVE")
        tool = VoiceStudioTTS()
        first = tool.execute({
            "text": "one", "clone_from_audio": str(reference), "clone_name": "Brian", "language": "en",
            "output_path": str(tmp_path / "1.wav"),
        })
        second = tool.execute({
            "text": "two", "clone_from_audio": str(reference), "clone_name": "brian",
            "output_path": str(tmp_path / "2.wav"),
        })
        assert first.success and second.success, (first.error, second.error)
        assert first.data["voice_cloned_now"] is True
        assert len(voicestudio_env.state.find("/elevenlabs/v1/voices/add")) == 1
        voices = [r["json"]["voice"] for r in voicestudio_env.state.find("/v1/audio/speech")]
        assert voices == ["voice-1", "voice-1"]

    def test_missing_reference_file_is_a_clear_error(self, voicestudio_env, tmp_path):
        result = VoiceStudioTTS().execute({"text": "hi", "clone_from_audio": str(tmp_path / "nope.wav")})
        assert result.success is False and "not found" in result.error


# -------------------------------------------------------------------- FreeLLMAPI

class TestFreeLLMAPIStatus:
    def test_unavailable_without_a_key(self, server, monkeypatch):
        monkeypatch.setenv("FREELLMAPI_URL", server.url)
        assert FreeLLMAPIImage().get_status() == ToolStatus.UNAVAILABLE
        assert FreeLLMAPIVideo().get_status() == ToolStatus.UNAVAILABLE

    def test_unavailable_with_a_rejected_key(self, server, monkeypatch):
        monkeypatch.setenv("FREELLMAPI_URL", server.url)
        monkeypatch.setenv("FREELLMAPI_API_KEY", "wrong")
        assert FreeLLMAPIImage().get_status() == ToolStatus.UNAVAILABLE

    def test_available_with_the_right_key(self, freellmapi_env):
        assert FreeLLMAPIImage().get_status() == ToolStatus.AVAILABLE
        assert FreeLLMAPIVideo().get_status() == ToolStatus.AVAILABLE
        probe = freellmapi_env.state.find("/v1/models")[0]
        assert probe["query"] == "available=true"

    def test_unavailable_when_gateway_is_down(self, monkeypatch):
        monkeypatch.setenv("FREELLMAPI_URL", "http://127.0.0.1:9")
        monkeypatch.setenv("FREELLMAPI_API_KEY", "x")
        assert FreeLLMAPIImage().get_status() == ToolStatus.UNAVAILABLE


class TestFreeLLMAPIImage:
    def test_generates_and_records_the_routed_provider(self, freellmapi_env, tmp_path):
        out = tmp_path / "scene.png"
        result = FreeLLMAPIImage().execute({
            "prompt": "a lighthouse at dawn", "width": 1280, "height": 720, "output_path": str(out),
        })
        assert result.success, result.error
        assert out.read_bytes() == PNG_BYTES
        assert result.data["routed_provider"] == "demo" and result.cost_usd == 0.0
        sent = freellmapi_env.state.find("/v1/images/generations")[0]
        assert sent["json"] == {
            "prompt": "a lighthouse at dawn", "model": "auto", "n": 1, "size": "1280x720", "response_format": "b64_json",
        }
        assert sent["headers"]["authorization"] == "Bearer freellmapi-test"

    def test_handles_a_data_url_response(self, freellmapi_env, tmp_path):
        freellmapi_env.state.image_use_url = True
        result = FreeLLMAPIImage().execute({"prompt": "x", "output_path": str(tmp_path / "a.png")})
        assert result.success, result.error
        assert (tmp_path / "a.png").read_bytes() == PNG_BYTES

    def test_default_filename_follows_the_real_format(self, freellmapi_env):
        freellmapi_env.state.image_bytes = b"\xff\xd8\xff\xe0" + b"\x00" * 32
        result = FreeLLMAPIImage().execute({"prompt": "x"})
        assert result.success, result.error
        assert result.data["output"].endswith(".jpg")

    def test_edit_sends_a_data_url(self, freellmapi_env, tmp_path):
        source = tmp_path / "src.png"
        source.write_bytes(PNG_BYTES)
        result = FreeLLMAPIImage().execute({
            "prompt": "make the sky orange", "image_path": str(source), "output_path": str(tmp_path / "e.png"),
        })
        assert result.success, result.error
        assert result.data["edited"] is True
        sent = freellmapi_env.state.find("/v1/images/generations")[0]["json"]
        assert sent["image"].startswith("data:image/png;base64,")

    def test_rejects_plain_http_source_and_missing_file(self, freellmapi_env, tmp_path):
        tool = FreeLLMAPIImage()
        assert tool.execute({"prompt": "x", "image_url": "http://example.com/a.png"}).success is False
        assert tool.execute({"prompt": "x", "image_path": str(tmp_path / "none.png")}).success is False
        assert freellmapi_env.state.find("/v1/images/generations") == []

    def test_gateway_error_is_readable(self, freellmapi_env, tmp_path):
        freellmapi_env.state.image_status = 503
        out = tmp_path / "no.png"
        result = FreeLLMAPIImage().execute({"prompt": "x", "output_path": str(out)})
        assert result.success is False
        assert "503" in result.error and "usable key" in result.error
        assert not out.exists()

    def test_non_image_bytes_are_refused(self, freellmapi_env, tmp_path):
        freellmapi_env.state.image_bytes = b"<html>nope</html>"
        out = tmp_path / "no.png"
        result = FreeLLMAPIImage().execute({"prompt": "x", "output_path": str(out)})
        assert result.success is False and not out.exists()

    def test_missing_key_tells_you_what_to_set(self, monkeypatch):
        result = FreeLLMAPIImage().execute({"prompt": "x"})
        assert result.success is False and "FREELLMAPI_API_KEY" in result.error


class TestFreeLLMAPIVideo:
    def test_generates_an_mp4(self, freellmapi_env, tmp_path):
        out = tmp_path / "clip.mp4"
        result = FreeLLMAPIVideo().execute({
            "prompt": "waves on a quiet beach", "duration": 6, "aspect_ratio": "9:16", "seed": 3, "output_path": str(out),
        })
        assert result.success, result.error
        assert out.read_bytes() == FAKE_MP4
        assert result.data["routed_provider"] == "demo" and result.data["routed_model"] == "demo-video"
        sent = freellmapi_env.state.find("/v1/videos/generations")[0]["json"]
        assert sent == {
            "prompt": "waves on a quiet beach", "model": "auto", "duration": 6, "aspect_ratio": "9:16", "seed": 3,
        }

    def test_image_to_video_sends_the_start_frame(self, freellmapi_env, tmp_path):
        result = FreeLLMAPIVideo().execute({
            "prompt": "slow push in", "image_url": "https://example.com/frame.png", "output_path": str(tmp_path / "c.mp4"),
        })
        assert result.success, result.error
        sent = freellmapi_env.state.find("/v1/videos/generations")[0]["json"]
        assert sent["image"] == "https://example.com/frame.png"

    def test_rejects_local_or_plain_http_start_frames(self, freellmapi_env):
        result = FreeLLMAPIVideo().execute({"prompt": "x", "image_url": "http://example.com/a.png"})
        assert result.success is False
        assert freellmapi_env.state.find("/v1/videos/generations") == []

    def test_provider_timeout_is_reported(self, freellmapi_env, tmp_path):
        freellmapi_env.state.video_status = 504
        out = tmp_path / "c.mp4"
        result = FreeLLMAPIVideo().execute({"prompt": "x", "output_path": str(out)})
        assert result.success is False and "504" in result.error and not out.exists()

    def test_non_mp4_bytes_are_refused(self, freellmapi_env, tmp_path):
        freellmapi_env.state.video_bytes = b"not a video at all, just text"
        out = tmp_path / "c.mp4"
        result = FreeLLMAPIVideo().execute({"prompt": "x", "output_path": str(out)})
        assert result.success is False and not out.exists()


# ---------------------------------------------------------------------- registry

class TestRegistry:
    def test_tools_are_discovered_with_the_right_capabilities(self):
        registry = ToolRegistry()
        registry.discover("tools")
        assert registry.get("voicestudio_tts") in registry.get_by_capability("tts")
        assert registry.get("freellmapi_image") in registry.get_by_capability("image_generation")
        assert registry.get("freellmapi_video") in registry.get_by_capability("video_generation")
        assert {t.provider for t in registry.get_by_provider("freellmapi")} == {"freellmapi"}

    def test_get_info_is_complete(self):
        for tool in (VoiceStudioTTS(), FreeLLMAPIImage(), FreeLLMAPIVideo()):
            info = tool.get_info()
            assert info["name"] == tool.name
            assert "prompt" in info["input_schema"]["properties"] or "text" in info["input_schema"]["properties"]
            assert info["input_schema"]["required"]
            assert tool.estimate_cost({}) == 0.0

    def test_the_skill_the_tools_point_to_ships_with_the_plugin(self):
        skill = Path(__file__).resolve().parent.parent / "openmontage-plugin" / "skills" / "voicestudio-freellmapi" / "SKILL.md"
        assert skill.is_file()
        assert skill.read_text(encoding="utf-8").startswith("---\nname: voicestudio-freellmapi\n")
        for tool in (VoiceStudioTTS(), FreeLLMAPIImage(), FreeLLMAPIVideo()):
            assert "voicestudio-freellmapi" in tool.agent_skills
