#!/usr/bin/env bash
# Tests and checks used for the MarkItDown write-up.
# Run from the root of the cloned microsoft/markitdown repo, with everything installed (see install.sh).
set -uo pipefail

pip install -q pytest pytest-timeout pyyaml pre-commit black mypy bandit pip-audit

echo "=== core tests ==="
(cd packages/markitdown && python -m pytest tests -q -p no:cacheprovider --timeout=60)

echo "=== OCR plugin tests ==="
(cd packages/markitdown-ocr && python -m pytest tests -q -p no:cacheprovider --timeout=60)

echo "=== sample plugin tests ==="
(cd packages/markitdown-sample-plugin && python -m pytest tests -q -p no:cacheprovider --timeout=60)

echo "=== MCP tests ==="
(cd packages/markitdown-mcp && python -m pytest tests -q -p no:cacheprovider --timeout=60)

echo "=== pre-commit (black) ==="
pre-commit run --all-files

echo "=== mypy (same command as the repo's hatch config) ==="
(cd packages/markitdown && python -m mypy --install-types --non-interactive --ignore-missing-imports src/markitdown tests)

echo "=== bandit ==="
(cd packages && bandit -r markitdown/src markitdown-ocr/src markitdown-mcp/src markitdown-sample-plugin/src)

echo "=== pip-audit (use a clean venv for an accurate result) ==="
python -m venv /tmp/audit-venv
P="$(pwd)/packages"
/tmp/audit-venv/bin/pip install -q -e "$P/markitdown[all]" -e "$P/markitdown-ocr" -e "$P/markitdown-mcp" -e "$P/markitdown-sample-plugin" openai pip-audit
/tmp/audit-venv/bin/pip-audit --progress-spinner off

# Two core tests need open internet access (arxiv.org and Google's speech service).
# They fail on a network that blocks those hosts, which is an environment issue, not a code bug.
