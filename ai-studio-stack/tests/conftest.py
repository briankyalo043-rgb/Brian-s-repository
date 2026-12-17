"""Test setup.

The plugin tools import OpenMontage's `tools` package, so the tests need an
OpenMontage checkout with the plugin installed:

    scripts/install-openmontage-plugin.sh /path/to/OpenMontage
    OPENMONTAGE_DIR=/path/to/OpenMontage python3 -m pytest tests
"""

from __future__ import annotations

import os
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))

_root = os.environ.get("OPENMONTAGE_DIR")
_ready = bool(_root) and (Path(_root) / "tools" / "audio" / "voicestudio_tts.py").is_file()
if _ready:
    sys.path.insert(0, str(Path(_root).resolve()))
else:
    # Without a checkout there is nothing to import, so collect no tests and say why.
    collect_ignore_glob = ["test_*.py"]

    def pytest_report_header():
        return "ai-studio-stack: OPENMONTAGE_DIR is not set to a checkout with the plugin installed, no tests collected"

from mock_services import MockServer  # noqa: E402


@pytest.fixture
def server():
    mock = MockServer().start()
    yield mock
    mock.stop()


@pytest.fixture(autouse=True)
def clean_env(monkeypatch, tmp_path):
    for name in (
        "VOICESTUDIO_URL", "OMNIVOICE_API_KEY", "VOICESTUDIO_API_KEY", "VOICESTUDIO_VOICE",
        "VOICESTUDIO_MODEL", "VOICESTUDIO_TIMEOUT", "FREELLMAPI_URL", "FREELLMAPI_API_KEY", "FREELLMAPI_KEY",
    ):
        monkeypatch.delenv(name, raising=False)
    # the tools cache readiness probes for a few seconds; tests must not share that cache
    import tools._freellmapi as gateway
    import tools.audio.voicestudio_tts as voicestudio

    gateway.reset_probe_cache()
    voicestudio._probe_cache.clear()
    monkeypatch.chdir(tmp_path)
    yield


@pytest.fixture
def voicestudio_env(server, monkeypatch):
    monkeypatch.setenv("VOICESTUDIO_URL", server.url)
    return server


@pytest.fixture
def freellmapi_env(server, monkeypatch):
    monkeypatch.setenv("FREELLMAPI_URL", server.url)
    monkeypatch.setenv("FREELLMAPI_API_KEY", server.state.freellm_key)
    return server
