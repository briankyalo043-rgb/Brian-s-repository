# 🤖 Claude for trading

How to use Claude (chat) and Claude Code (agentic coding) as your **tutor**, **research assistant**, **quant developer** and **skeptical risk manager**, safely.

| Page | What's inside |
|---|---|
| [🚀 Getting started](getting-started.md) | Claude vs Claude Code, install, first session, project setup |
| [💬 100 copy-paste prompts](prompts.md) | Learning, research, coding, backtesting, risk, journaling, one click each |
| [🔁 Research workflows](workflows.md) | Idea → spec → backtest → walk-forward → skeptic → paper → live |
| [🧩 MCP servers, skills & agents](mcp-skills-agents.md) | The best data, broker and research tools, curated from [quants.md](https://quants.md) |
| [🛡️ Guardrails](guardrails.md) | Keep Claude on paper until *you* say otherwise |
| [📄 CLAUDE.md template](templates/CLAUDE.md) | Drop-in project instructions for a trading research repo |

## What Claude is great at (and what it isn't)

| ✅ Great at | ⚠️ Be careful | ❌ Don't |
|---|---|---|
| Explaining concepts at your level, quizzing you | Numbers it states from memory: verify with code or data | Let it place live orders without guardrails |
| Turning papers and ideas into precise rules | Market “predictions”: it has no crystal ball | Treat its backtest as truth without review |
| Writing, debugging and reviewing backtest code | Recent events: use web search or data tools | Paste API secrets into chat |
| Playing hostile reviewer on your results | Over-confident strategy claims, so ask it to argue the other side | Skip paper trading because the code “looks right” |
| Building dashboards, journals, reports | | |

## This repo is Claude-ready

- **Every page** has **Ask Claude** buttons that open claude.ai with a ready prompt.
- **Open this repo in Claude Code** and you get custom slash commands:

| Command | What it does |
|---|---|
| `/learn` | Personal tutor: assesses your level and walks the learning map with you |
| `/explain <strategy>` | Explains any strategy page simply, with a numeric example and a quiz |
| `/backtest <idea>` | Turns an idea into a spec and an honest backtest using `code/qtlib.py` |
| `/quiz <topic>` | Interview-style quiz on any topic, one question at a time |
| `/critique <file>` | Hostile quant review of a backtest or strategy |

[![Open in Claude Code](https://img.shields.io/badge/Open_in_Claude_Code-→-191919?style=for-the-badge&logo=claude&logoColor=D97757)](https://claude.ai/code/new?q=Read%20CLAUDE.md%20and%20claude%2FREADME.md%2C%20then%20run%20%2Flearn%20with%20me.%20Start%20by%20asking%20my%20current%20level%20in%20maths%2C%20coding%20and%20markets%2C%20one%20question%20at%20a%20time.&repo=RitOnchain%2Fawesome-claude-trading)

## Go further

- **[The Claude Quant Playbook](https://hft.md/claude-quant/)**: the ebook: 118 pages, a tested Python project, 150 prompts, 3 Claude Skills and a trade journal
- **[1,569 AI trading prompts](https://hft.md/prompts/)** collected on hft.md, with licence and money-risk tags
- **[quants.md](https://quants.md)**: every Claude Code component for traders, tagged read-only / paper-first / can-trade-live

> [!TIP]
> **Enjoying this?** I post a new free quant / Claude trading resource almost every day on 𝕏.  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · maths in 3D at **[hft.md](https://hft.md)** · Claude Code tools at **[quants.md](https://quants.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 Claude for trading](../claude/README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>Made by <a href="https://x.com/RitOnchain">@RitOnchain</a> · learn the maths at <a href="https://hft.md">hft.md</a> · Claude Code trading tools at <a href="https://quants.md">quants.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/claude/README.md) · [日本語](../ja/claude/README.md)</sub>

</div>
