#!/usr/bin/env bash
# Install (or remove) the VoiceStudio and FreeLLMAPI tools in an OpenMontage checkout.
#
#   scripts/install-openmontage-plugin.sh /path/to/OpenMontage
#   scripts/install-openmontage-plugin.sh --uninstall /path/to/OpenMontage
#
# Safe to run more than once. It only touches the files listed below.
set -euo pipefail

here="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
plugin="$here/openmontage-plugin"
marker="# --- ai-studio-stack ---"

uninstall=0
if [[ "${1:-}" == "--uninstall" ]]; then
  uninstall=1
  shift
fi

target="${1:-}"
if [[ -z "$target" ]]; then
  echo "usage: $0 [--uninstall] /path/to/OpenMontage" >&2
  exit 2
fi
if [[ ! -f "$target/tools/base_tool.py" ]]; then
  echo "error: $target does not look like an OpenMontage checkout (no tools/base_tool.py)" >&2
  exit 1
fi

tool_files=(
  "tools/_freellmapi.py"
  "tools/audio/voicestudio_tts.py"
  "tools/graphics/freellmapi_image.py"
  "tools/video/freellmapi_video.py"
)
skill_dirs=(".agents/skills" ".claude/skills")

if [[ $uninstall -eq 1 ]]; then
  for f in "${tool_files[@]}"; do rm -f "$target/$f"; done
  for d in "${skill_dirs[@]}"; do rm -rf "$target/$d/voicestudio-freellmapi"; done
  echo "Removed the plugin files. Your .env was left alone; delete the '$marker' block by hand if you want it gone."
  exit 0
fi

for f in "${tool_files[@]}"; do
  mkdir -p "$(dirname "$target/$f")"
  cp "$plugin/$f" "$target/$f"
  echo "installed $f"
done

for d in "${skill_dirs[@]}"; do
  if [[ -d "$target/$d" ]]; then
    rm -rf "$target/$d/voicestudio-freellmapi"
    cp -R "$plugin/skills/voicestudio-freellmapi" "$target/$d/voicestudio-freellmapi"
    echo "installed skill into $d"
  fi
done

env_file="$target/.env"
touch "$env_file"
if grep -qF "$marker" "$env_file"; then
  echo ".env already has the ai-studio-stack block, leaving it alone"
else
  {
    echo ""
    echo "$marker"
    echo "# VoiceStudio local speech server"
    echo "VOICESTUDIO_URL=http://127.0.0.1:3900"
    echo "# OMNIVOICE_API_KEY=        # only for a remote or protected backend"
    echo "# VOICESTUDIO_VOICE=default"
    echo "# FreeLLMAPI gateway (free images and video). Paste the unified key from its Keys page."
    echo "FREELLMAPI_URL=http://127.0.0.1:3001"
    echo "FREELLMAPI_API_KEY="
  } >> "$env_file"
  echo "added the ai-studio-stack block to .env"
fi

echo "Done. Start VoiceStudio and FreeLLMAPI, then run: python3 scripts/stack-check.py --openmontage \"$target\""
