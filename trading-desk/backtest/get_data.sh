#!/usr/bin/env bash
# Sample EURUSD 15m candles (third party, unverified). Not stored in this repo.
set -euo pipefail
cd "$(dirname "$0")"
git clone -q --depth 1 --filter=blob:none --sparse https://github.com/ejtraderLabs/historical-data data
git -C data sparse-checkout set EURUSD
echo "Run: python run_backtest.py data/EURUSD/EURUSDm15.csv"
