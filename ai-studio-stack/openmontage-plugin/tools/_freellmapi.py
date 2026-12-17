"""Shared helpers for the FreeLLMAPI gateway tools.

FreeLLMAPI (https://github.com/tashfeenahmed/freellmapi) exposes one
OpenAI-compatible endpoint in front of many free-tier providers. The image and
video tools in this plugin talk to it through these helpers, so the URL, key and
readiness check live in one place.

Environment:
    FREELLMAPI_URL      Gateway base URL, default http://127.0.0.1:3001
    FREELLMAPI_API_KEY  The unified key from the dashboard's Keys page
"""

from __future__ import annotations

import os
import time
from typing import Any

DEFAULT_URL = "http://127.0.0.1:3001"
_PROBE_TTL_SECONDS = 10.0
_probe_cache: dict[tuple[str, str], tuple[float, bool]] = {}

INSTALL_INSTRUCTIONS = (
    "Run a FreeLLMAPI gateway and set its unified key:\n"
    "  curl -fsSL https://freellmapi.co/install.sh | bash   # or see the FreeLLMAPI README\n"
    "  export FREELLMAPI_API_KEY=freellmapi-...   # Keys page in the dashboard\n"
    "  export FREELLMAPI_URL=http://127.0.0.1:3001   # optional, this is the default\n"
    "Then add at least one provider key that serves the modality you need."
)


def base_url() -> str:
    return (os.environ.get("FREELLMAPI_URL") or DEFAULT_URL).strip().rstrip("/") or DEFAULT_URL


def api_key() -> str | None:
    key = (os.environ.get("FREELLMAPI_API_KEY") or os.environ.get("FREELLMAPI_KEY") or "").strip()
    return key or None


def auth_headers() -> dict[str, str]:
    key = api_key()
    return {"Authorization": f"Bearer {key}"} if key else {}


def gateway_ready() -> bool:
    """True when the gateway answers /v1/models with the configured key.

    The result is cached for a few seconds because the tool registry asks for
    status often (preflight, selectors) and a dead gateway should not stall it.
    """
    key = api_key()
    if not key:
        return False
    cache_key = (base_url(), key)
    now = time.monotonic()
    cached = _probe_cache.get(cache_key)
    if cached and now - cached[0] < _PROBE_TTL_SECONDS:
        return cached[1]
    try:
        import requests

        resp = requests.get(
            f"{base_url()}/v1/models",
            headers=auth_headers(),
            params={"available": "true"},
            timeout=2.0,
        )
        ok = resp.status_code == 200
    except Exception:
        ok = False
    _probe_cache[cache_key] = (now, ok)
    return ok


def reset_probe_cache() -> None:
    _probe_cache.clear()


def error_message(resp: Any) -> str:
    """Pull the readable message out of an OpenAI-shaped error response."""
    try:
        body = resp.json()
        err = body.get("error", body) if isinstance(body, dict) else body
        if isinstance(err, dict):
            message = err.get("message") or err.get("detail") or str(err)
        else:
            message = str(err)
    except Exception:
        message = (getattr(resp, "text", "") or "").strip()[:300] or "no response body"
    return f"HTTP {resp.status_code}: {message}"


def sniff_image_extension(data: bytes) -> str | None:
    if data.startswith(b"\x89PNG\r\n\x1a\n"):
        return ".png"
    if data.startswith(b"\xff\xd8\xff"):
        return ".jpg"
    if data[:4] == b"RIFF" and data[8:12] == b"WEBP":
        return ".webp"
    return None
