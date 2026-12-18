#!/usr/bin/env bash
# Clone MarkItDown and install all four packages from source.
# Run it from a folder where you want the clone to land. A virtualenv is recommended:
#   python -m venv .venv && source .venv/bin/activate
set -euo pipefail

# The upstream README clones over SSH. Switch to HTTPS if you have no SSH key on this machine:
#   git clone https://github.com/microsoft/markitdown.git
git clone git@github.com:microsoft/markitdown.git
cd markitdown

# Note: no trailing "." here. The repo root has no pyproject.toml, so "pip install ... ." fails.
pip install -e 'packages/markitdown[all]'

# Plugins and MCP server that live in the same repo, plus an OpenAI-compatible client for OCR and captions.
pip install -e packages/markitdown-ocr -e packages/markitdown-sample-plugin -e packages/markitdown-mcp
pip install openai

markitdown --version
markitdown --list-plugins
