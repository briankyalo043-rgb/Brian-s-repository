<sub>🌐 [English](../../claude/guardrails.md) · **简体中文** · [日本語](../../ja/claude/guardrails.md)</sub>

> [!NOTE]
> 本页由英文原文翻译而来。如有出入，以[英文原文](../../claude/guardrails.md)为准。

<sub>[用 Claude 做交易](README.md)</sub>

# 🛡️ 安全护栏：在你允许之前，让 Claude 只做模拟交易

连接到券商的 AI 智能体很强大，也可能迅速犯下代价高昂的错误。在连接任何能下单的工具**之前**，先装好护栏。

## 原则

1. **先只读。**从只提供数据的 MCP 服务器开始。之后再添加交易工具。
2. **默认模拟。**实盘交易应该需要一个刻意、明确的开关。
3. **硬性限制写在代码里，而不是提示词里。**提示词可能被忽视或误解；拦截订单的钩子不会。
4. **每次调用券商前先询问。**至少在你信任这套配置之前。
5. **记录一切。**Claude 发出的每笔订单和券商的每次回复，只追加不修改。
6. **代码和对话里不放密钥。**使用环境变量。
7. **独立账户。**如果进入实盘，使用一个余额很小、API 密钥没有提现权限的专用子账户。

## 现成的护栏（quants.md 原创）

| 组件 | 作用 |
|---|---|
| [paper-only-guard](https://quants.md/hooks/paper-only-guard/) | 拦截所有下单类 MCP 工具，除非你用明确的实盘标志启动 Claude Code |
| [max-order-size](https://quants.md/hooks/max-order-size/) | 阻止任何超过你设定名义金额上限的单笔订单 |
| [market-hours-guard](https://quants.md/hooks/market-hours-guard/) | 在你所在交易所的常规交易时段之外不下单 |
| [api-key-leak-guard](https://quants.md/hooks/api-key-leak-guard/) | 阻止券商/交易所/钱包密钥被写入代码或命令 |
| [trade-audit-log](https://quants.md/hooks/trade-audit-log/) | 把每笔订单和券商回复追加到日志文件 |
| [lookahead-bias-check](https://quants.md/hooks/lookahead-bias-check/) | 标记可能把未来信息泄露到回测中的代码行 |
| [broker-ask-first](https://quants.md/settings/broker-ask-first/) | Claude 每次调用券商/交易所 MCP 之前必须询问 |
| [quant-sandbox](https://quants.md/settings/quant-sandbox/) | 研究默认设置：允许安全命令，禁止访问密钥和破坏性命令 |
| [trading-guardrails](https://quants.md/settings/trading-guardrails/) | 把上面所有钩子整合到一个设置文件中 |
| [pre-trade-checker agent](https://quants.md/agents/pre-trade-checker/) | 对规格、仓位、止损、每日亏损和模拟/实盘做最后的「通过 / 不通过」检查 |

一站式配置：quants.md 上的 **[Safe start 组合](https://quants.md/collections/#safe-start)**。

## 了解一个工具能对你的钱做什么

quants.md 把每个资源标注为**只读**、**先模拟**或**可实盘交易**。安装任何东西之前先看标签，并阅读它的源码。

[![Ask Claude](https://img.shields.io/badge/Ask_Claude-→-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/new?q=%E6%88%91%E5%87%86%E5%A4%87%E9%80%9A%E8%BF%87%E4%B8%80%E4%B8%AA%20MCP%20%E6%9C%8D%E5%8A%A1%E5%99%A8%E6%8A%8A%20Claude%20Code%20%E8%BF%9E%E6%8E%A5%E5%88%B0%E5%88%B8%E5%95%86%E3%80%82%E7%BB%99%E6%88%91%E4%B8%80%E4%BB%BD%E5%AE%89%E5%85%A8%E6%A3%80%E6%9F%A5%E6%B8%85%E5%8D%95%EF%BC%9AAPI%20%E5%AF%86%E9%92%A5%E6%9D%83%E9%99%90%E8%8C%83%E5%9B%B4%E3%80%81%E6%8F%90%E7%8E%B0%E6%9D%83%E9%99%90%E3%80%81IP%20%E7%99%BD%E5%90%8D%E5%8D%95%E3%80%81%E5%AD%90%E8%B4%A6%E6%88%B7%E3%80%81%E6%A8%A1%E6%8B%9F%E4%B8%8E%E5%AE%9E%E7%9B%98%E7%AB%AF%E7%82%B9%E3%80%81%E6%8B%A6%E6%88%AA%E8%AE%A2%E5%8D%95%E7%9A%84%E9%92%A9%E5%AD%90%E3%80%81%E6%97%A5%E5%BF%97%EF%BC%8C%E4%BB%A5%E5%8F%8A%E5%BC%80%E5%90%AF%E5%AE%9E%E7%9B%98%E5%89%8D%E8%A6%81%E6%B5%8B%E8%AF%95%E4%BB%80%E4%B9%88%E3%80%82%E7%84%B6%E5%90%8E%E5%88%97%E5%87%BA%20AI%20%E6%99%BA%E8%83%BD%E4%BD%93%E6%9C%80%E5%8F%AF%E8%83%BD%E8%AE%A9%E6%88%91%E4%BA%8F%E9%92%B1%E7%9A%84%205%20%E7%A7%8D%E6%96%B9%E5%BC%8F%EF%BC%8C%E4%BB%A5%E5%8F%8A%E5%90%84%E8%87%AA%E5%AF%B9%E5%BA%94%E7%9A%84%E6%8A%A4%E6%A0%8F%E3%80%82%E8%AF%B7%E7%94%A8%E7%AE%80%E4%BD%93%E4%B8%AD%E6%96%87%E5%9B%9E%E7%AD%94%E3%80%82)

> [!WARNING]
> 没有完美的护栏。永远不要把存有你输不起的钱的账户连接到自主智能体上。

> [!TIP]
> **喜欢吗？** 我几乎每天都在 𝕏 上分享新的免费量化 / Claude 交易资源。  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · 3D 数学讲解见 **[hft.md](https://hft.md)** · Claude Code 工具见 **[quants.md](https://quants.md)**

---

<div align="center">

**[🗺️ 学习路线](../learning-map/README.md)** · **[🏠 首页](../../README.zh-CN.md)** · **[📈 策略](../strategies/README.md)** · **[🤖 用 Claude 做交易](README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>🌐 [English](../../claude/guardrails.md) · **简体中文** · [日本語](../../ja/claude/guardrails.md)</sub>

<sub>作者 <a href="https://x.com/RitOnchain">@RitOnchain</a> · 数学讲解见 <a href="https://hft.md">hft.md</a> · Claude Code 交易工具见 <a href="https://quants.md">quants.md</a> · 仅供学习，不构成投资建议</sub>

</div>
