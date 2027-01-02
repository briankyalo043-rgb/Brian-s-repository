#!/usr/bin/env bash
# Installs the tools that passed, into ./lab. Needs git, python3 (with venv), node 22+.
# Gitleaks: sudo apt install gitleaks
set -euo pipefail
mkdir -p lab && cd lab
python3 -m venv semgrep && semgrep/bin/pip install semgrep==1.190.0
python3 -m venv ytdlp && ytdlp/bin/pip install yt-dlp==2026.12.12
fetch() { # repo commit
  local d=${1##*/}
  [ -d "$d" ] && return
  git init -q "$d"
  git -C "$d" fetch -q --depth 1 "https://github.com/$1" "$2"
  git -C "$d" checkout -q FETCH_HEAD
}
fetch calesthio/OpenMontage cdf36a075870201b164c1d865c00dbf7243c9ac0
fetch blader/humanizer 4440bf266fc1958ed52729e830c0c9139f6dbfc3
echo "Done. Heavier ones (Obscura, Craft Anything, OpenSEO, Ruflo) need Rust or lots of disk; see README.md."
