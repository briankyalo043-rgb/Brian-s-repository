<sub>[Claude for trading](README.md)</sub>

# 🚀 Getting started with Claude for trading

## Claude vs Claude Code

| | **Claude** (claude.ai, desktop, mobile) | **Claude Code** (terminal, desktop, web) |
|---|---|---|
| Best for | Learning, explaining, planning, quick analysis | Building and running code in a project |
| Reads your files | Uploads you attach | Your whole repo |
| Runs code | In its sandbox for analysis | On your machine / cloud environment, with your permission |
| Connects to tools | Connectors | MCP servers, skills, hooks, subagents, slash commands |
| In this repo | **Ask Claude** buttons | **Open in Claude Code** buttons + `/learn` `/explain` `/backtest` `/quiz` `/critique` |

## Step 1: Learn with Claude (2 minutes)

Click any **Ask Claude** button in this repo. It opens a new chat with the prompt filled in. Read it, edit it to your situation, send.

[![Ask Claude](https://img.shields.io/badge/Ask_Claude-→-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/new?q=You%20are%20my%20quant%20trading%20tutor.%20Before%20teaching%20anything%2C%20ask%20me%203%20questions%20one%20at%20a%20time%20about%20my%20background.%20Then%20explain%20what%20systematic%20trading%20is%20using%20an%20example%20from%20the%20market%20I%20care%20most%20about%2C%20and%20end%20with%20a%205-question%20quiz.)

## Step 2: Install Claude Code

Follow the official guide at **[the Claude Code docs](https://code.claude.com/docs)** (installation, requirements and authentication change over time, so always use the official page). You can also use Claude Code on the web and in the Claude desktop app.

## Step 3: Open this repo

```bash
git clone https://github.com/RitOnchain/awesome-claude-trading
cd awesome-claude-trading
pip install -r code/requirements.txt
claude
```

Then type `/learn`. Claude reads [CLAUDE.md](../CLAUDE.md), which tells it to act as your tutor and follow the honest-backtesting rules.

Or skip the setup and use the cloud:

[![Open in Claude Code](https://img.shields.io/badge/Open_in_Claude_Code-→-191919?style=for-the-badge&logo=claude&logoColor=D97757)](https://claude.ai/code/new?q=Read%20CLAUDE.md%2C%20README.md%20and%20learning-map%2FREADME.md.%20Act%20as%20my%20tutor%20and%20run%20the%20%2Flearn%20flow%3A%20ask%20my%20level%20one%20question%20at%20a%20time%2C%20then%20start%20Stage%201%20with%20me.&repo=RitOnchain%2Fawesome-claude-trading)

## Step 4: Start your own research project

1. Create a new folder for your strategy research.
2. Copy the **[CLAUDE.md template](templates/CLAUDE.md)** into it. It sets research rules Claude will follow (no look-ahead, costs, hold-out, paper-only).
3. Copy `code/qtlib.py` in, or let Claude build your own engine.
4. Add guardrails **before** any broker connection: [guardrails](guardrails.md).
5. Add data tools: [MCP servers, skills & agents](mcp-skills-agents.md).

## Step 5: Use the workflows

Follow the [research workflows](workflows.md): idea → spec → backtest → walk-forward → skeptic review → paper.

## Tips that make a big difference

- **Ask for the plan first.** “Before coding, write the plan and wait for my OK.”
- **Make it test itself.** “Run the script and show me the output”, not “write a script”.
- **Ask it to disagree.** “What's the strongest argument this strategy doesn't work?”
- **Keep a spec file.** Claude does better when the rules live in a file it can re-read.
- **Never paste secrets.** Use environment variables / `.env` files, and the [api-key-leak-guard hook](https://quants.md/hooks/api-key-leak-guard/).

> [!TIP]
> **Enjoying this?** I post a new free quant / Claude trading resource almost every day on 𝕏.  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · maths in 3D at **[hft.md](https://hft.md)** · Claude Code tools at **[quants.md](https://quants.md)**

---

<div align="center">

**[🗺️ Learning map](../learning-map/README.md)** · **[🏠 Home](../README.md)** · **[📈 Strategies](../strategies/README.md)** · **[🤖 Claude for trading](../claude/README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>Made by <a href="https://x.com/RitOnchain">@RitOnchain</a> · learn the maths at <a href="https://hft.md">hft.md</a> · Claude Code trading tools at <a href="https://quants.md">quants.md</a> · educational only, not financial advice</sub>

<sub>🌐 English · [简体中文](../zh-CN/claude/getting-started.md) · [日本語](../ja/claude/getting-started.md)</sub>

</div>
