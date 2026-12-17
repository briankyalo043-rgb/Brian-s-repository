#!/usr/bin/env python3
"""Check that VoiceStudio, FreeLLMAPI and the OpenMontage plugin are wired up.

    python3 scripts/stack-check.py
    python3 scripts/stack-check.py --openmontage /path/to/OpenMontage

Uses only the standard library. Exit code is 0 when everything checked is fine,
1 when something is down or missing.
"""

from __future__ import annotations

import argparse
import json
import os
import sys
import urllib.error
import urllib.request
from pathlib import Path

PLUGIN_FILES = [
    "tools/_freellmapi.py",
    "tools/audio/voicestudio_tts.py",
    "tools/graphics/freellmapi_image.py",
    "tools/video/freellmapi_video.py",
]


def read_env_file(path: Path) -> dict[str, str]:
    values: dict[str, str] = {}
    if not path.is_file():
        return values
    for line in path.read_text(encoding="utf-8", errors="ignore").splitlines():
        line = line.strip()
        if not line or line.startswith("#") or "=" not in line:
            continue
        key, _, value = line.partition("=")
        value = value.split(" #", 1)[0].strip().strip("'\"")
        values[key.strip()] = value
    return values


def get(url: str, headers: dict[str, str] | None = None, timeout: float = 4.0) -> tuple[int, bytes]:
    request = urllib.request.Request(url, headers=headers or {})
    try:
        with urllib.request.urlopen(request, timeout=timeout) as response:
            return response.status, response.read()
    except urllib.error.HTTPError as err:
        return err.code, err.read()
    except Exception as err:  # connection refused, timeout, DNS
        return 0, str(err).encode()


def check_voicestudio(env: dict[str, str]) -> tuple[bool, str]:
    base = (env.get("VOICESTUDIO_URL") or "http://127.0.0.1:3900").rstrip("/")
    key = env.get("OMNIVOICE_API_KEY") or env.get("VOICESTUDIO_API_KEY")
    headers = {"Authorization": f"Bearer {key}"} if key else {}
    status, body = get(f"{base}/health", headers)
    if status == 0:
        return False, f"not reachable at {base} ({body.decode(errors='ignore')[:80]})"
    if status == 503:
        return False, f"reachable at {base} but still starting up"
    if status != 200:
        return False, f"{base}/health answered HTTP {status}"
    detail = ""
    try:
        info = json.loads(body)
        detail = f", device {info.get('device')}" if info.get("device") else ""
    except Exception:
        pass
    return True, f"up at {base}{detail}"


def check_freellmapi(env: dict[str, str]) -> tuple[bool, str]:
    base = (env.get("FREELLMAPI_URL") or "http://127.0.0.1:3001").rstrip("/")
    key = env.get("FREELLMAPI_API_KEY") or env.get("FREELLMAPI_KEY")
    if not key:
        return False, "FREELLMAPI_API_KEY is not set (copy the unified key from the Keys page)"
    status, body = get(f"{base}/v1/models?available=true", {"Authorization": f"Bearer {key}"})
    if status == 0:
        return False, f"not reachable at {base} ({body.decode(errors='ignore')[:80]})"
    if status == 401:
        return False, f"reachable at {base} but the key was refused"
    if status != 200:
        return False, f"{base}/v1/models answered HTTP {status}"
    try:
        count = len(json.loads(body).get("data", []))
    except Exception:
        count = -1
    return True, f"up at {base}, {count if count >= 0 else '?'} models ready"


def check_plugin(root: Path) -> tuple[bool, str]:
    if not (root / "tools" / "base_tool.py").is_file():
        return False, f"{root} does not look like an OpenMontage checkout"
    missing = [name for name in PLUGIN_FILES if not (root / name).is_file()]
    if missing:
        return False, "plugin files missing: " + ", ".join(missing) + " (run scripts/install-openmontage-plugin.sh)"
    return True, f"plugin installed in {root}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--openmontage", help="path to an OpenMontage checkout (also reads OPENMONTAGE_DIR)")
    args = parser.parse_args()

    root_arg = args.openmontage or os.environ.get("OPENMONTAGE_DIR")
    root = Path(root_arg).expanduser() if root_arg else None

    env = dict(read_env_file(root / ".env")) if root else {}
    env.update({k: v for k, v in os.environ.items() if v})  # real environment wins

    results = [
        ("VoiceStudio", *check_voicestudio(env)),
        ("FreeLLMAPI", *check_freellmapi(env)),
    ]
    if root:
        results.append(("OpenMontage plugin", *check_plugin(root)))
    else:
        results.append(("OpenMontage plugin", True, "skipped (pass --openmontage PATH to check it)"))

    for name, ok, message in results:
        print(f"[{'OK' if ok else 'FAIL'}] {name}: {message}")
    return 0 if all(ok for _, ok, _ in results) else 1


if __name__ == "__main__":
    sys.exit(main())
