<sub>[Risk](README.md)</sub>

# 📉 Drawdowns & crashes

## The asymmetry of losses

| Loss | Gain needed to recover |
|---|---|
| −10% | +11% |
| −20% | +25% |
| −30% | +43% |
| −50% | +100% |
| −75% | +300% |
| −90% | +900% |

> Gain needed = 1 / (1 − loss) − 1. 📘 [Loss recovery (3D)](https://hft.md/formulas/mental-math/loss-recovery/)

This is why avoiding big losses matters more than catching big gains.

## Crashes every systematic trader should know

| Year | Event | Lesson |
|---|---|---|
| 1987 | Black Monday, S&P −20% in a day | Fat tails are real; “portfolio insurance” amplified selling |
| 1998 | LTCM collapse | Leverage + crowded convergence trades + correlation spikes |
| 2007 | Quant quake (August) | Crowded stat-arb books de-leveraged at the same time |
| 2008 | Global financial crisis | Carry trades and short-volatility blew up; correlations → 1 |
| 2009 | Momentum crash | Beaten-down stocks rebounded violently and hurt the short leg |
| 2010 | Flash crash | Liquidity can vanish in minutes |
| 2018 | Volmageddon (February) | Short-VIX products lost most of their value in a day |
| 2020 | COVID crash | Fastest bear market on record; liquidity crunch even in bonds |
| 2022 | Stocks and bonds fall together; crypto collapses (Terra, FTX) | 60/40 and risk parity hurt; counterparty risk in crypto |

## How the pros protect themselves

hft.md's guide **[How elite funds survive a crash](https://hft.md/crash/)** breaks it into five levels: survival sizing, risk-balanced portfolios, trend following and volatility targeting, tail hedges with options, and combining them all, with live models and every crash since 1987.

In this repo:
- **Balance:** [risk parity](../strategies/multi-asset/risk-parity.md)
- **Adapt:** [time-series momentum](../strategies/multi-asset/time-series-momentum.md), [trend filter](../strategies/multi-asset/trend-filter-asset-allocation.md), [volatility targeting](../strategies/multi-asset/volatility-targeting.md)
- **Size:** [position sizing](position-sizing.md), [Kelly](kelly.md)

## Your crash drill

[![Ask Claude](https://img.shields.io/badge/Ask_Claude-→-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/new?q=Stress-test%20my%20portfolio.%20I%27ll%20paste%20my%20positions%20%28ticker%2C%20weight%2C%20long%2Fshort%29.%20For%20each%20of%20these%20historical%20scenarios%20estimate%20the%20P%26L%20using%20reasonable%20proxy%20moves%3A%20Oct%201987%2C%20Aug%202007%20quant%20quake%2C%20Sep-Oct%202008%2C%20Feb%202018%20Volmageddon%2C%20Mar%202020%20COVID%2C%202022%20rates%20shock.%20Show%20a%20table%2C%20the%20worst%20scenario%2C%20and%203%20concrete%20changes%20that%20would%20reduce%20the%20worst%20loss.%20Wait%20for%20me%20to%20paste.)

🧰 Claude Code: [/risk-report](https://quants.md/commands/risk-report/) runs exposure, concentration, VaR, drawdown and stress tests on positions or a backtest.

> [!TIP]
> **Enjoying this?** I post a new free quant / Claude trading resource almost every day on 𝕏.  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · maths in 3D at **[hft.md](https://hft.md)** · Claude Code tools at **[quants.md](https://quants.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 Claude for trading](../claude/README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>Made by <a href="https://x.com/RitOnchain">@RitOnchain</a> · learn the maths at <a href="https://hft.md">hft.md</a> · Claude Code trading tools at <a href="https://quants.md">quants.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/risk/drawdowns-and-crashes.md) · [日本語](../ja/risk/drawdowns-and-crashes.md)</sub>

</div>
