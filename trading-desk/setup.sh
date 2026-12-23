#!/usr/bin/env bash
# Research-only trading desk for Claude Code (Mac, Linux or WSL).
# Needs: claude, git, node, uv, python 3.10+. Run once, from an empty spot.
set -euo pipefail
HERE="$(cd "$(dirname "$0")" && pwd)"

git clone https://github.com/blsssdsavip/ai-trading-desk
cd ai-trading-desk
git checkout -q 0ee20b373f198ad45b290a19ec5a5b1e9feaa673

mkdir -p .claude/skills
cp -r skills/trading-desk .claude/skills/
git clone https://github.com/komako-workshop/digital-oracle .claude/skills/digital-oracle
git -C .claude/skills/digital-oracle checkout -q 8179524b0dda6020b1c3e2e9c925163de15e2e9e

cp "$HERE/DESK_RULES.md" DESK_RULES.md
cp "$HERE/STRATEGY_NOTES.md" STRATEGY_NOTES.md
cp "$HERE/WALLET_CHECKLIST.md" WALLET_CHECKLIST.md

claude mcp add dexpaprika -- npx -y dexpaprika-mcp@2.10.0
claude mcp add web3-research -- npx -y web3-research-mcp@1.0.5
claude mcp add tradingmcp -- uvx --python 3.13 --from git+https://github.com/atilaahmettaner/tradingmcp@898ccd33fcefedd9df80b4bc111e35a81adc8938 tradingmcp
claude mcp list

echo "Done. cd ai-trading-desk && claude"
