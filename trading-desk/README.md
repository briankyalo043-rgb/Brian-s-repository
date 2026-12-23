# Trading desk (research only)

A starter setup for Claude Code covering memecoins, perps and prediction markets. No trading tool is connected and auto mode is off.

| Piece | What it is |
|---|---|
| MCP servers | dexpaprika-mcp, web3-research-mcp, tradingmcp |
| Skills | trading-desk, digital-oracle |
| Context file | CLAUDE.md from ai-trading-desk |
| Rules | [DESK_RULES.md](DESK_RULES.md) |
| Tool list | [TOOLS.md](TOOLS.md) |
| Wallet checklist | [WALLET_CHECKLIST.md](WALLET_CHECKLIST.md) |
| Strategy notes | [STRATEGY_NOTES.md](STRATEGY_NOTES.md) |
| Backtest | [backtest](backtest/): no edge shown after costs |

Run `bash setup.sh`, then `cd ai-trading-desk && claude`.

Status on 2026-12-14: dexpaprika-mcp and web3-research-mcp were started and listed their tools. No tool was called. tradingmcp, both skills and setup.sh itself have not been run.
