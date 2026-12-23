<sub>[Strategies](../README.md) › [🌍 Multi-asset](README.md)</sub>

# Trend-filter asset allocation (10-month SMA)

> **Own each asset class only while it's above its 10-month average.**

[![Ask Claude](https://img.shields.io/badge/Ask_Claude-→-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/new?q=Read%20https%3A%2F%2Fgithub.com%2FRitOnchain%2Fawesome-claude-trading%2Fblob%2Fmain%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20and%20teach%20me%20the%20%22Trend-filter%20asset%20allocation%20%2810-month%20SMA%29%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.)

| Level | Holding period | Markets | Runnable code |
|---|---|---|---|
| 🟢 Beginner | Monthly | Asset-class ETFs | [`code/strategies/gtaa_trend_filter.py`](../../code/strategies/gtaa_trend_filter.py) |

## 💡 The idea in plain English

Split money equally across stocks, foreign stocks, bonds, real estate and commodities. Once a month, check each one: above its 10-month moving average, keep it; below, move that slice to cash. It's one of the simplest rules that historically cut the worst drawdowns roughly in half.

## 🤔 Why might it work?

- Same as trend following: big bear markets usually unfold over months, so a slow filter can step aside.

## 📐 The rules

1. Assets: e.g. SPY, EFA, IEF, VNQ, DBC, 20% each.
2. At month-end: invested if price > 10-month simple moving average, else cash.
3. Check only once a month, which keeps costs and whipsaws low.

## 🗂️ Data you need

- Monthly or daily ETF prices

## ⚠️ How it fails (read this twice)

- Whipsaws in sideways markets; you will sometimes sell the low and buy back higher.
- It is not designed to beat buy-and-hold in raw return; it aims for a smoother ride.

## 🧪 Run it yourself

```bash
git clone https://github.com/RitOnchain/awesome-claude-trading && cd awesome-claude-trading
pip install -r code/requirements.txt
python code/strategies/gtaa_trend_filter.py            # real data from Yahoo Finance
python code/strategies/gtaa_trend_filter.py --synthetic # offline, random data (a good strategy should NOT shine here)
python code/strategies/gtaa_trend_filter.py --plot      # save an equity curve PNG
```

[![Open in Claude Code](https://img.shields.io/badge/Open_in_Claude_Code-→-191919?style=for-the-badge&logo=claude&logoColor=D97757)](https://claude.ai/code/new?q=Run%20python%20code%2Fstrategies%2Fgtaa_trend_filter.py%20--synthetic%2C%20then%20read%20strategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20and%20explain%20the%20output%20table%20to%20me.%20Then%20suggest%20one%20honest%20robustness%20test%2C%20implement%20it%2C%20and%20run%20it.&repo=RitOnchain%2Fawesome-claude-trading)

<sub>Opens this repo in Claude Code with the prompt ready. Review it, then press enter.</sub>

## 🤖 Learn it with Claude: one click each

| What you want | Click |
|---|---|
| Explain it simply + quiz me | [▶ Ask Claude](https://claude.ai/new?q=Read%20https%3A%2F%2Fgithub.com%2FRitOnchain%2Fawesome-claude-trading%2Fblob%2Fmain%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20and%20teach%20me%20the%20%22Trend-filter%20asset%20allocation%20%2810-month%20SMA%29%22%20trading%20strategy%20like%20I%27m%20a%20smart%2015-year-old.%20Use%20one%20concrete%20numeric%20example%2C%20explain%20why%20it%20might%20work%20and%20how%20it%20fails%2C%20then%20quiz%20me%20with%203%20questions%20one%20at%20a%20time%20and%20wait%20for%20my%20answers.) |
| Write the full Python backtest | [▶ Ask Claude](https://claude.ai/new?q=Using%20https%3A%2F%2Fgithub.com%2FRitOnchain%2Fawesome-claude-trading%2Fblob%2Fmain%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%20as%20the%20spec%2C%20write%20a%20complete%2C%20runnable%20Python%20backtest%20of%20%22Trend-filter%20asset%20allocation%20%2810-month%20SMA%29%22%20with%20pandas%20and%20yfinance.%20Rules%3A%20signals%20use%20only%20past%20data%2C%20trades%20execute%20next%20bar%2C%20include%2010%20bps%20costs%2C%20report%20CAGR%2C%20Sharpe%2C%20max%20drawdown%20and%20turnover%20for%20the%20full%20sample%20and%20an%20untouched%20last-30%25%20hold-out.%20Explain%20each%20block%20of%20code.) |
| Tear it apart like a skeptical PM | [▶ Ask Claude](https://claude.ai/new?q=Act%20as%20a%20skeptical%20quant%20reviewer.%20For%20the%20%22Trend-filter%20asset%20allocation%20%2810-month%20SMA%29%22%20strategy%20described%20at%20https%3A%2F%2Fgithub.com%2FRitOnchain%2Fawesome-claude-trading%2Fblob%2Fmain%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%3A%20list%20the%207%20most%20likely%20reasons%20a%20backtest%20of%20it%20would%20look%20better%20than%20reality%20%28look-ahead%2C%20survivorship%2C%20costs%2C%20capacity%2C%20data-mining%2C%20regime%20change%2C%20crowding%29%20and%20give%20me%20a%20concrete%20test%20for%20each.) |
| Research variations worth testing | [▶ Ask Claude](https://claude.ai/new?q=Give%20me%205%20sensible%20research%20variations%20of%20the%20%22Trend-filter%20asset%20allocation%20%2810-month%20SMA%29%22%20strategy%20%28https%3A%2F%2Fgithub.com%2FRitOnchain%2Fawesome-claude-trading%2Fblob%2Fmain%2Fstrategies%2Fmulti-asset%2Ftrend-filter-asset-allocation.md%29%20that%20I%20could%20test%2C%20ranked%20by%20how%20likely%20they%20are%20to%20be%20robust%20rather%20than%20overfit%2C%20and%20say%20what%20result%20would%20make%20me%20reject%20each%20one.) |

## 📘 Learn the maths behind it (free, interactive 3D on hft.md)

- [Max drawdown](https://hft.md/formulas/risk/max-drawdown/)
- [Loss recovery](https://hft.md/formulas/mental-math/loss-recovery/)
- [How elite funds survive a crash](https://hft.md/crash/)
- [All 94 quant formulas](https://hft.md/formulas/) · [The full 21-lesson course](https://hft.md/learn/)

## 🧰 Claude Code tools for this (quants.md)

- [/backtest command](https://quants.md/commands/backtest/)
- [Alpaca tools](https://quants.md/brokers/alpaca/)
- Browse every trading MCP server, skill and agent at **[quants.md](https://quants.md)**

## 📄 Original research

Faber, M. T. (2007). *A Quantitative Approach to Tactical Asset Allocation.* Journal of Wealth Management, 9(4).

<sub>Search the title on Google Scholar or SSRN for a free version. Ask Claude to summarise it with the [strategy-from-paper workflow](../../claude/workflows.md#2-paper--rules).</sub>

## 🔗 Related strategies

[Time-series momentum (trend following)](time-series-momentum.md) · [Dual momentum](dual-momentum.md) · [Value + momentum everywhere](value-and-momentum-everywhere.md) · [Risk parity](risk-parity.md) · [Volatility-managed portfolios](volatility-targeting.md) · [Halloween effect (“Sell in May”)](halloween-sell-in-may.md)

> [!TIP]
> **Enjoying this?** I post a new free quant / Claude trading resource almost every day on 𝕏.  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · maths in 3D at **[hft.md](https://hft.md)** · Claude Code tools at **[quants.md](https://quants.md)**

> [!CAUTION]
> Educational content, not financial advice. Past performance in papers and backtests does not guarantee future results. Paper-trade first.

---

<div align="center">

**[🗺️ Learning map](../../learning-map/README.md)** · **[🏠 Home](../../README.md)** · **[📈 Strategies](../../strategies/README.md)** · **[🤖 Claude for trading](../../claude/README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>Made by <a href="https://x.com/RitOnchain">@RitOnchain</a> · learn the maths at <a href="https://hft.md">hft.md</a> · Claude Code trading tools at <a href="https://quants.md">quants.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../../zh-CN/strategies/multi-asset/trend-filter-asset-allocation.md) · [日本語](../../ja/strategies/multi-asset/trend-filter-asset-allocation.md)</sub>

</div>
