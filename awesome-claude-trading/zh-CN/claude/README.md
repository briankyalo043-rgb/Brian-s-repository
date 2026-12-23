<sub>🌐 [English](../../claude/README.md) · **简体中文** · [日本語](../../ja/claude/README.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../claude/README.md)为准。

# 🤖 用 Claude 做交易

如何把 Claude（对话）和 Claude Code（智能体编程）当作你的**导师**、**研究助手**、**量化开发者**和**挑剔的风险经理**，并且保证安全。

| 页面 | 内容 |
|---|---|
| [🚀 入门](getting-started.md) | Claude 与 Claude Code 的区别、安装、第一次会话、项目设置 |
| [💬 100 个可复制的提示词](prompts.md) | 学习、研究、编程、回测、风险、交易日志，每个一键直达 |
| [🔁 研究工作流](workflows.md) | 想法 → 规格 → 回测 → 滚动前推 → 审核 → 模拟盘 → 实盘 |
| [🧩 MCP 服务器、技能与智能体](mcp-skills-agents.md) | 最好的数据、券商和研究工具，精选自 [quants.md](https://quants.md) |
| [🛡️ 安全护栏](guardrails.md) | 在*你*允许之前，让 Claude 只做模拟交易 |
| [📄 CLAUDE.md 模板](templates/CLAUDE.md) | 交易研究仓库的即用型项目说明 |

## Claude 擅长什么（以及不擅长什么）

| ✅ 擅长 | ⚠️ 需谨慎 | ❌ 不要 |
|---|---|---|
| 按你的水平讲解概念、给你出题 | 它凭记忆给出的数字：用代码或数据核实 | 在没有护栏的情况下让它下实盘订单 |
| 把论文和想法变成精确的规则 | 市场「预测」：它没有水晶球 | 不经审查就把它的回测当作真理 |
| 编写、调试和审查回测代码 | 近期事件：使用网络搜索或数据工具 | 把 API 密钥粘贴到对话里 |
| 扮演挑剔的审核员审查你的结果 | 对策略过于自信的说法，所以请它从反方论证 | 因为代码「看起来没问题」就跳过模拟盘 |
| 构建仪表盘、日志、报告 | | |

## 本仓库已为 Claude 准备就绪

- **每一页**都有 **Ask Claude** 按钮，点击即可打开预填好提示词的 claude.ai。
- **在 Claude Code 中打开本仓库**，你会得到自定义斜杠命令：

| 命令 | 作用 |
|---|---|
| `/learn` | 私人导师：评估你的水平，陪你走完学习路线 |
| `/explain <strategy>` | 用数字例子和小测验简单讲解任何策略页面 |
| `/backtest <idea>` | 用 `code/qtlib.py` 把想法变成规格和诚实的回测 |
| `/quiz <topic>` | 任意主题的面试式测验，一次一题 |
| `/critique <file>` | 对回测或策略进行不留情面的量化审查 |

[![Open in Claude Code](https://img.shields.io/badge/Open_in_Claude_Code-→-191919?style=for-the-badge&logo=claude&logoColor=D97757)](https://claude.ai/code/new?q=%E9%98%85%E8%AF%BB%20CLAUDE.md%20%E5%92%8C%20zh-CN%2Fclaude%2FREADME.md%EF%BC%8C%E7%84%B6%E5%90%8E%E5%92%8C%E6%88%91%E4%B8%80%E8%B5%B7%E8%BF%90%E8%A1%8C%20%2Flearn%E3%80%82%E5%85%88%E4%B8%80%E6%AC%A1%E4%B8%80%E4%B8%AA%E5%9C%B0%E9%97%AE%E6%88%91%E5%9C%A8%E6%95%B0%E5%AD%A6%E3%80%81%E7%BC%96%E7%A8%8B%E5%92%8C%E5%B8%82%E5%9C%BA%E6%96%B9%E9%9D%A2%E7%9A%84%E5%BD%93%E5%89%8D%E6%B0%B4%E5%B9%B3%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82&repo=RitOnchain%2Fawesome-claude-trading)

## 更进一步

- **[The Claude Quant Playbook](https://hft.md/claude-quant/)**：电子书：118 页、经过测试的 Python 项目、150 个提示词、3 个 Claude 技能和一份交易日志
- hft.md 收集的 **[1,569 个 AI 交易提示词](https://hft.md/prompts/)**，附许可证和资金风险标签
- **[quants.md](https://quants.md)**：面向交易者的所有 Claude Code 组件，标注为只读 / 先模拟 / 可实盘交易

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / Claude 交易资源。  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · 3D 数学讲解见 **[hft.md](https://hft.md)** · Claude Code 工具见 **[quants.md](https://quants.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 Claude 做交易](README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>🌐 [English](../../claude/README.md) · **简体中文** · [日本語](../../ja/claude/README.md)</sub>

<sub>作者 <a href="https://x.com/RitOnchain">@RitOnchain</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · Claude Code 交易工具见 <a href="https://quants.md">quants.md</a> · 仅供学习，不构成投资建议</sub>

</div>
