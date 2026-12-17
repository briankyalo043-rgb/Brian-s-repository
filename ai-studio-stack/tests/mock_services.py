"""A tiny stand-in for the VoiceStudio and FreeLLMAPI HTTP APIs.

Only the routes the plugin uses are implemented, shaped like the real servers
(checked against their source), so the tests never need models, GPUs or keys.
"""

from __future__ import annotations

import base64
import io
import json
import threading
import wave
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

# 1x1 transparent PNG
PNG_BYTES = base64.b64decode(
    "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNkYPhfDwAChwGA60e6kgAAAABJRU5ErkJggg=="
)
FAKE_MP4 = b"\x00\x00\x00\x18ftypmp42\x00\x00\x00\x00mp42isom" + b"\x00" * 64


def make_wav(seconds: float = 0.5, rate: int = 16000) -> bytes:
    out = io.BytesIO()
    with wave.open(out, "wb") as writer:
        writer.setnchannels(1)
        writer.setsampwidth(2)
        writer.setframerate(rate)
        writer.writeframes(b"\x00\x00" * int(rate * seconds))
    return out.getvalue()


class MockState:
    """Everything the handlers record or can be told to do."""

    def __init__(self) -> None:
        self.requests: list[dict] = []
        self.voices: list[dict] = []
        self.health_status = 200
        self.speech_status = 200
        self.speech_json_ok = False  # return 200 + JSON, which must not be saved as audio
        self.freellm_key = "freellmapi-test"
        self.image_status = 200
        self.image_bytes = PNG_BYTES
        self.image_use_url = False
        self.video_status = 200
        self.video_bytes = FAKE_MP4
        self.wav_seconds = 0.5

    def find(self, path: str) -> list[dict]:
        return [r for r in self.requests if r["path"] == path]


class _Handler(BaseHTTPRequestHandler):
    state: MockState

    def log_message(self, *_args) -> None:  # keep test output quiet
        pass

    # -- helpers --------------------------------------------------------
    def _read_body(self) -> bytes:
        length = int(self.headers.get("Content-Length", 0) or 0)
        return self.rfile.read(length) if length else b""

    def _record(self, body: bytes) -> dict:
        entry = {
            "method": self.command,
            "path": self.path.split("?", 1)[0],
            "query": self.path.split("?", 1)[1] if "?" in self.path else "",
            "headers": {k.lower(): v for k, v in self.headers.items()},
            "body": body,
        }
        try:
            entry["json"] = json.loads(body) if body and "json" in entry["headers"].get("content-type", "") else None
        except ValueError:
            entry["json"] = None
        self.state.requests.append(entry)
        return entry

    def _send(self, status: int, body: bytes, content_type: str, extra: dict | None = None) -> None:
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(body)))
        for key, value in (extra or {}).items():
            self.send_header(key, value)
        self.end_headers()
        self.wfile.write(body)

    def _json(self, status: int, payload) -> None:
        self._send(status, json.dumps(payload).encode(), "application/json")

    def _freellm_authorized(self, entry: dict) -> bool:
        if entry["headers"].get("authorization") == f"Bearer {self.state.freellm_key}":
            return True
        self._json(401, {"error": {"message": "invalid api key", "type": "authentication_error"}})
        return False

    # -- routes ---------------------------------------------------------
    def do_GET(self) -> None:
        entry = self._record(b"")
        path = entry["path"]
        if path == "/health":
            self._json(self.state.health_status, {"status": "ok", "device": "cpu"})
        elif path == "/elevenlabs/v1/voices":
            self._json(200, {"voices": self.state.voices})
        elif path == "/v1/models":
            if self._freellm_authorized(entry):
                self._json(200, {"object": "list", "data": [{"id": "auto"}, {"id": "demo-model"}]})
        else:
            self._json(404, {"error": {"message": "not found"}})

    def do_POST(self) -> None:
        body = self._read_body()
        entry = self._record(body)
        path = entry["path"]

        if path == "/v1/audio/speech":
            if self.state.speech_status != 200:
                self._json(self.state.speech_status, {"error": {"message": "engine not ready", "code": "model_not_available"}})
            elif self.state.speech_json_ok:
                self._json(200, {"detail": "this is not audio"})
            else:
                self._send(200, make_wav(self.state.wav_seconds), "audio/wav")
        elif path == "/elevenlabs/v1/voices/add":
            voice = {"voice_id": f"voice-{len(self.state.voices) + 1}", "name": _form_field(body, "name")}
            self.state.voices.append(voice)
            self._json(200, {"voice_id": voice["voice_id"], "requires_verification": False})
        elif path == "/v1/images/generations":
            if not self._freellm_authorized(entry):
                return
            if self.state.image_status != 200:
                self._json(self.state.image_status, {"error": {"message": "no image provider has a usable key"}})
            elif self.state.image_use_url:
                data_url = "data:image/png;base64," + base64.b64encode(self.state.image_bytes).decode()
                self._json(200, {"created": 1, "data": [{"url": data_url}], "model": "demo-image", "provider": "demo"})
            else:
                encoded = base64.b64encode(self.state.image_bytes).decode()
                self._json(200, {"created": 1, "data": [{"b64_json": encoded}], "model": "demo-image", "provider": "demo"})
        elif path == "/v1/videos/generations":
            if not self._freellm_authorized(entry):
                return
            if self.state.video_status != 200:
                self._json(self.state.video_status, {"error": {"message": "video generation error: timed out"}})
            else:
                self._send(200, self.state.video_bytes, "video/mp4", {"X-Provider": "demo", "X-Model": "demo-video"})
        else:
            self._json(404, {"error": {"message": "not found"}})


def _form_field(body: bytes, name: str) -> str:
    """Pull one text field out of a multipart body (enough for the tests)."""
    marker = f'name="{name}"'.encode()
    index = body.find(marker)
    if index < 0:
        return ""
    start = body.find(b"\r\n\r\n", index) + 4
    end = body.find(b"\r\n", start)
    return body[start:end].decode()


class MockServer:
    def __init__(self) -> None:
        self.state = MockState()
        handler = type("BoundHandler", (_Handler,), {"state": self.state})
        self._server = ThreadingHTTPServer(("127.0.0.1", 0), handler)
        self._thread = threading.Thread(target=self._server.serve_forever, daemon=True)

    @property
    def url(self) -> str:
        return f"http://127.0.0.1:{self._server.server_address[1]}"

    def start(self) -> "MockServer":
        self._thread.start()
        return self

    def stop(self) -> None:
        self._server.shutdown()
        self._server.server_close()
