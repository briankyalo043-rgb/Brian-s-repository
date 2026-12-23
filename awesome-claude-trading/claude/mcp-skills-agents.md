<sub>[Claude for trading](README.md)</sub>

# 🧩 MCP servers, skills & agents for trading

Claude Code gets superpowers from **MCP servers** (live data and broker connections), **skills** (packaged know-how), **subagents** (specialist reviewers), **hooks** (code that runs on every action) and **slash commands**. This page is a short starter kit. The full, constantly updated catalogue (**100+ MCP servers, 59 skills, 55 agents**, each tagged by what it can do with your money) lives on **[quants.md](https://quants.md)**.

**Money tags:** 🟢 Read-only · 🟡 Paper first · 🔴 Can trade live

> [!IMPORTANT]
> Install [guardrails](guardrails.md) **before** anything tagged 🔴.

---

## 📡 Data (start here: all read-only)

| Tool | What you get | Tag |
|---|---|---|
| [Alpha Vantage MCP](https://quants.md/mcps/alpha-vantage-mcp/) | Stocks, options with Greeks, fundamentals, FX, crypto, indicators, macro; free key | 🟢 |
| [Financial Datasets MCP](https://quants.md/mcps/financial-datasets-mcp-server/) | Prices, statements and filings for 30k+ tickers | 🟢 |
| [Massive (ex-Polygon) MCP](https://quants.md/mcps/mcp-massive/) | Stocks, options, FX, crypto, futures, news | 🟢 |
| [yahoo-finance-mcp](https://quants.md/mcps/yahoo-finance-mcp/) | Free Yahoo data: prices, statements, options, news | 🟢 |
| [FRED MCP](https://quants.md/mcps/fred-mcp-server/) | 800k+ macro series for regime and rates research | 🟢 |
| [SEC EDGAR MCP](https://quants.md/mcps/sec-edgar-mcp/) | Filings, XBRL financials, insider transactions | 🟢 |
| [CoinGecko MCP](https://quants.md/mcps/coingecko-mcp/) | Keyless crypto prices and markets, the easiest crypto start | 🟢 |
| [DexPaprika MCP](https://quants.md/mcps/dexpaprika-mcp/) | DEX trades, pools, tokens across 30+ chains, no key | 🟢 |
| [Bitquery MCP](https://quants.md/mcps/bitquery-mcp/) | On-chain trading analytics incl. Hyperliquid & Polymarket flows | 🟢 |
| [0xArchive MCP](https://quants.md/mcps/0xarchive-mcp/) | Historical Hyperliquid/Lighter order books, trades and funding | 🟢 |
| [hedge-fund-tracker](https://quants.md/mcps/hedge-fund-tracker/) | 13F/13D filings with summaries | 🟢 |

## 🏦 Brokers & venues (paper first!)

| Venue | Page on quants.md | Notes |
|---|---|---|
| Alpaca (US) | [Alpaca tools](https://quants.md/brokers/alpaca/) | Free paper account: the best place to start |
| Interactive Brokers (global) | [IBKR tools](https://quants.md/brokers/interactive-brokers/) | Official connector + community servers |
| Zerodha (India) | [Zerodha tools](https://quants.md/brokers/zerodha/) | Kite MCP: holdings, orders, quotes |
| QuantConnect | [QuantConnect tools](https://quants.md/brokers/quantconnect/) | Run LEAN backtests from Claude |
| TradingView | [TradingView tools](https://quants.md/brokers/tradingview/) | Compile Pine Script, run indicators |
| CCXT (100+ crypto exchanges) | [CCXT tools](https://quants.md/brokers/ccxt/) | Keys stay local; live is opt-in with caps |
| Hyperliquid | [Hyperliquid tools](https://quants.md/brokers/hyperliquid/) | On-chain perps |
| Polymarket / Kalshi | [Polymarket](https://quants.md/brokers/polymarket/) · [Kalshi](https://quants.md/brokers/kalshi/) | Prediction markets |
| All brokers | [quants.md/brokers](https://quants.md/brokers/) | 24 venues |

## 🧠 Skills (packaged know-how)

| Skill | Use it to | Tag |
|---|---|---|
| [honest-backtest](https://quants.md/skills/honest-backtest/) | Enforce next-bar fills, costs, point-in-time universe, hold-out | 🟢 |
| [strategy-from-paper](https://quants.md/skills/strategy-from-paper/) | Turn a paper or thread into exact rules and a replication plan | 🟢 |
| [position-sizing](https://quants.md/skills/position-sizing/) | Fixed-fractional, ATR, Kelly, vol targeting with hard limits | 🟢 |
| [paper-trading-runbook](https://quants.md/skills/paper-trading-runbook/) | Backtest → paper account with kill switch and exit criteria | 🟢 |
| [ML4T skills](https://quants.md/skills/ml4t-skills/) | Leakage-safe ML validation from the ML for Trading book | 🟢 |
| [defillama-skills](https://quants.md/skills/defillama-skills/) | TVL, yields, fees and stablecoin data | 🟢 |
| [pine-script-v6-skill](https://quants.md/skills/pine-script-v6-skill/) | Pine Script with built-in lookup and a compile loop | 🟢 |
| [claude-trading-skills-india](https://quants.md/skills/claude-trading-skills-india/) | NSE/BSE analysis and F&O strategies | 🟢 |
| [All 59 skills →](https://quants.md/skills/) | | |

## 🕵️ Agents (specialist reviewers & desks)

| Agent | Role | Tag |
|---|---|---|
| [backtest-skeptic](https://quants.md/agents/backtest-skeptic/) | Reviews a backtest and says pass, fix or reject | 🟢 |
| [pre-trade-checker](https://quants.md/agents/pre-trade-checker/) | GO / NO-GO before an order leaves | 🟢 |
| [post-trade-reviewer](https://quants.md/agents/post-trade-reviewer/) | End-of-day review: plan vs reality, one lesson | 🟢 |
| [TradingAgents](https://quants.md/agents/tradingagents/) | Reference multi-agent desk (analysts, researchers, trader, risk) | 🟡 |
| [ai-hedge-fund](https://quants.md/agents/virattt-ai-hedge-fund/) | Investor-persona agents that vote. Education only | 🟡 |
| [All 55 agents →](https://quants.md/agents/) | | |

## ⌨️ Slash commands

[/strategy-spec](https://quants.md/commands/strategy-spec/) · [/backtest](https://quants.md/commands/backtest/) · [/walkforward](https://quants.md/commands/walkforward/) · [/position-size](https://quants.md/commands/position-size/) · [/risk-report](https://quants.md/commands/risk-report/) · [/premarket-brief](https://quants.md/commands/premarket-brief/) · [/trade-journal](https://quants.md/commands/trade-journal/) · [/pine-port](https://quants.md/commands/pine-port/)

## 📦 Starter stacks

Pre-assembled combos on [quants.md/collections](https://quants.md/collections/): **Safe start**, **Research → backtest**, **US paper desk**, Indian markets, crypto quant, Pine Script, research and prediction markets.

## More

- **Anthropic's own finance plugins**: [financial-services](https://quants.md/plugins/financial-services/) (equity research, banking, PE and wealth workflows)
- 315 trading bots for Grok, for comparison: [hft.md/grok-bots](https://hft.md/grok-bots/)
- 1,569 AI trading prompts & skills from GitHub: [hft.md/prompts](https://hft.md/prompts/)

[![Ask Claude](https://img.shields.io/badge/Ask_Claude-→-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/new?q=I%20want%20to%20set%20up%20Claude%20Code%20for%20trading%20research.%20My%20market%20is%20%5BUS%20stocks%20%2F%20Indian%20stocks%20%2F%20crypto%20%2F%20prediction%20markets%5D%20and%20I%20want%20%5Bresearch%20only%20%2F%20paper%20trading%5D.%20Using%20the%20catalogue%20at%20https%3A%2F%2Fquants.md%2Fllms.txt%2C%20recommend%20a%20minimal%20stack%20of%20at%20most%206%20components%20%28MCP%20servers%2C%20skills%2C%20agents%2C%20hooks%29%2C%20explain%20what%20each%20does%2C%20its%20money-risk%20tag%2C%20and%20give%20me%20the%20install%20order%20with%20the%20guardrails%20first.)

> [!TIP]
> **Enjoying this?** I post a new free quant / Claude trading resource almost every day on 𝕏.  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · maths in 3D at **[hft.md](https://hft.md)** · Claude Code tools at **[quants.md](https://quants.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 Claude for trading](../claude/README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>Made by <a href="https://x.com/RitOnchain">@RitOnchain</a> · learn the maths at <a href="https://hft.md">hft.md</a> · Claude Code trading tools at <a href="https://quants.md">quants.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/claude/mcp-skills-agents.md) · [日本語](../ja/claude/mcp-skills-agents.md)</sub>

</div>
