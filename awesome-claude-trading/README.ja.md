<div align="center">

🌐 [English](README.md) · [简体中文](README.zh-CN.md) · **日本語**

<a href="https://github.com/RitOnchain/awesome-claude-trading">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/banner-dark.png">
    <img alt="Awesome Claude Trading：Claude を家庭教師・プログラマー・リスク管理者にして、ゼロからクオンツトレーディングを学ぶ" src="assets/banner-light.png" width="100%">
  </picture>
</a>

<br/>

[![Awesome](https://awesome.re/badge-flat2.svg)](https://github.com/RitOnchain/awesome-claude-trading)
[![Stars](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&logo=github&color=D97757)](https://github.com/RitOnchain/awesome-claude-trading/stargazers)
[![Strategies](https://img.shields.io/badge/strategies-44-D97757?style=flat-square)](ja/strategies/README.md)
[![Backtests](https://img.shields.io/badge/runnable_backtests-13-D97757?style=flat-square&logo=python&logoColor=white)](ja/code/README.md)
[![Prompts](https://img.shields.io/badge/Claude_prompts-100-D97757?style=flat-square&logo=claude&logoColor=white)](ja/claude/prompts.md)

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=for-the-badge&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain)
[![Learn the maths](https://img.shields.io/badge/Learn_the_maths-hft.md-1f7a5a?style=for-the-badge)](https://hft.md)
[![Claude Code tools](https://img.shields.io/badge/Claude_Code_tools-quants.md-2b4c7e?style=for-the-badge)](https://quants.md)

**[🗺️ 学習マップ](ja/learning-map/README.md)** &nbsp;·&nbsp;
**[📈 戦略](ja/strategies/README.md)** &nbsp;·&nbsp;
**[🧪 コード](ja/code/README.md)** &nbsp;·&nbsp;
**[🤖 Claude](ja/claude/README.md)** &nbsp;·&nbsp;
**[🧯 バックテスト](ja/backtesting/README.md)** &nbsp;·&nbsp;
**[🪙 オンチェーン](ja/onchain/README.md)** &nbsp;·&nbsp;
**[🎯 面接対策](ja/interview-prep/README.md)**

<sub>⭐ 役に立ったらスターをお願いします（他の人が見つけやすくなります）。X で <a href="https://x.com/RitOnchain">@RitOnchain</a> をフォローすると、ほぼ毎日新しい無料リソースが届きます。</sub>

</div>

> [!NOTE]
> このリポジトリのすべてのページに完全な日本語版があります。各ページの「Ask Claude」ボタンを押すと、Claude が日本語で答えます。

---

## ⚡ これは何？

「シャープレシオって何？」というレベルから、システマティックトレード戦略の設計・検証・安全な運用までを学べる、無料・オープンソースの**コース＋ツールキット**です。すべて **GitHub 上**で完結し、どのページからも **Claude** にワンクリックで相談できます。

- 🗺️ **学習マップ**：7 つのステージ、30 日プラン、チェックポイントで、次に何を学ぶべきかが常にわかる
- 📈 **44 の戦略**：公開研究をもとに平易な言葉で書き直し。アイデア → 理由 → ルール → 失敗パターン → 原論文
- 🧪 **実行できる Python バックテスト 13 本**：未来情報なし、現実的な取引コスト、ホールドアウト検証付き（オフラインでも動作）
- 🤖 **Claude でトレード研究**：プロンプト、ワークフロー、Claude Code の設定、MCP サーバー、スキル、エージェント、安全ガードレール
- 🧯 **正直なバックテストとリスク管理**：自分を騙さないため、破産しないための知識
- 🪙 **オンチェーン＆暗号資産クオンツ**：資金調達率、ベーシス、AMM、MEV、予測市場
- 📘 **インタラクティブな 3D 数学解説**：**[hft.md](https://hft.md)** へのリンクを必要な場所に配置

> [!TIP]
> **Ask Claude** ボタンを押すと、プロンプト入力済みの [claude.ai](https://claude.ai) が開きます。読んで、必要なら書き換えて、Enter を押すだけです。**Open in Claude Code** ボタンは、タスク入力済みの状態でこのリポジトリを Claude Code で開きます。

[![Ask Claude](https://img.shields.io/badge/Ask_Claude-→-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/new?q=GitHub%20%E3%83%AA%E3%83%9D%E3%82%B8%E3%83%88%E3%83%AA%20https%3A%2F%2Fgithub.com%2FRitOnchain%2Fawesome-claude-trading%20%E3%82%92%E8%A6%8B%E3%81%A4%E3%81%91%E3%81%BE%E3%81%97%E3%81%9F%E3%80%82README%20%E3%81%A8%E5%AD%A6%E7%BF%92%E3%83%9E%E3%83%83%E3%83%97%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%80%81%E7%A7%81%E3%81%AB%204%20%E3%81%A4%E3%81%AE%E8%B3%AA%E5%95%8F%EF%BC%88%E6%95%B0%E5%AD%A6%E3%81%AE%E3%83%AC%E3%83%99%E3%83%AB%E3%80%81%E3%83%97%E3%83%AD%E3%82%B0%E3%83%A9%E3%83%9F%E3%83%B3%E3%82%B0%E3%81%AE%E3%83%AC%E3%83%99%E3%83%AB%E3%80%81%E9%96%A2%E5%BF%83%E3%81%AE%E3%81%82%E3%82%8B%E5%B8%82%E5%A0%B4%E3%80%811%20%E9%80%B1%E9%96%93%E3%81%AB%E4%BD%BF%E3%81%88%E3%82%8B%E6%99%82%E9%96%93%EF%BC%89%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E5%9B%9E%E7%AD%94%E3%81%AB%E5%9F%BA%E3%81%A5%E3%81%84%E3%81%A6%E3%80%81%E3%83%AA%E3%83%9D%E3%82%B8%E3%83%88%E3%83%AA%E5%86%85%E3%81%AE%E5%85%B7%E4%BD%93%E7%9A%84%E3%81%AA%E3%83%9A%E3%83%BC%E3%82%B8%E3%81%A8%20hft.md%20%E3%81%AE%E3%83%AC%E3%83%83%E3%82%B9%E3%83%B3%E3%81%B8%E3%81%AE%E3%83%AA%E3%83%B3%E3%82%AF%E4%BB%98%E3%81%8D%E3%81%A7%E3%80%81%E9%80%B1%E3%81%94%E3%81%A8%E3%81%AE%E5%80%8B%E5%88%A5%E5%AD%A6%E7%BF%92%E3%83%97%E3%83%A9%E3%83%B3%E3%82%92%E4%BD%9C%E3%81%A3%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

---

## 🧭 ここから始めよう：あなたに合ったルート

| 私は… | まずはここ | 次に |
|---|---|---|
| 🌱 **まったくの初心者** | [学習マップ → ステージ 0](ja/learning-map/README.md#ステージ-0--オリエンテーション1-日目) | [30 日プラン](ja/learning-map/30-day-plan.md) |
| 🧑‍💻 **プログラマーだが市場は初めて** | [基礎](ja/foundations/README.md) | [最初のバックテストを実行](ja/code/README.md) |
| 📊 **トレーダーだがクオンツは初めて** | [戦略ライブラリ](ja/strategies/README.md) | [バックテストの落とし穴](ja/backtesting/pitfalls.md) |
| 🤖 **Claude × トレードに興味がある** | [トレードのための Claude](ja/claude/README.md) | [Claude Code のセットアップ](ja/claude/getting-started.md) |
| 🎯 **クオンツ面接の準備中** | [面接対策](ja/interview-prep/README.md) | [hft.md 問題集](https://hft.md/questions/) |
| 🪙 **暗号資産 / オンチェーン派** | [オンチェーン・クオンツ](ja/onchain/README.md) | [暗号資産の戦略](ja/strategies/crypto/README.md) |

[![Open in Claude Code](https://img.shields.io/badge/Open_in_Claude_Code-→-191919?style=for-the-badge&logo=claude&logoColor=D97757)](https://claude.ai/code/new?q=README.ja.md%20%E3%81%A8%20ja%2Flearning-map%2FREADME.md%20%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%AC%A1%E3%81%AB%20python%20code%2Fstrategies%2Ftime_series_momentum.py%20--synthetic%20%E3%82%92%E5%AE%9F%E8%A1%8C%E3%81%97%E3%80%81%E7%A7%81%E3%81%AE%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E8%AC%9B%E5%B8%AB%E3%81%A8%E3%81%97%E3%81%A6%E3%80%81%E3%82%B3%E3%83%BC%E3%83%89%E3%81%8C%E4%BD%95%E3%82%92%E3%81%97%E3%81%A6%E3%81%84%E3%82%8B%E3%81%8B%E3%82%92%201%20%E8%A1%8C%E3%81%9A%E3%81%A4%E8%AA%AC%E6%98%8E%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E8%AA%AC%E6%98%8E%E3%81%AF%E7%9F%AD%E3%81%8F%E3%81%97%E3%80%81%E5%90%84%E3%82%B9%E3%83%86%E3%83%83%E3%83%97%E3%81%AE%E5%BE%8C%E3%81%AB%201%20%E3%81%A4%E8%B3%AA%E5%95%8F%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82&repo=RitOnchain%2Fawesome-claude-trading)

<sub>☝️ 講師用プロンプト付きで、このリポジトリ全体を Claude Code で開きます。Claude はすべてのページを読み、すべてのスクリプトを実行できます。</sub>

---

## 🗺️ 全体マップ

```mermaid
flowchart LR
    A[0 · オリエンテーション] --> B[1 · 数学<br/>確率と統計]
    B --> C[2 · 市場<br/>とデータ]
    C --> D[3 · 戦略<br/>44 のアイデア]
    D --> E[4 · 自分を騙さない<br/>バックテスト]
    E --> F[5 · リスクと<br/>ポジションサイズ]
    F --> G[6 · Claude Code<br/>リサーチデスク]
    G --> H[7 · ペーパー → 本番<br/>ガードレール付き]
    B -.-> I[🎯 面接対策]
    D -.-> J[🪙 オンチェーン・クオンツ]
```

詳細・チェックポイント・リンク：**[🗺️ learning-map/README.md](ja/learning-map/README.md)**

---

## 📚 このリポジトリの中身

### 🗺️ 学ぶ
- [学習マップ](ja/learning-map/README.md)：7 つのステージ。何を、どこで学び、どうなれば完了か
- [30 日プラン](ja/learning-map/30-day-plan.md)：1 日 1 時間の集中学習
- [基礎](ja/foundations/README.md)：[確率](ja/foundations/probability.md) · [統計](ja/foundations/statistics.md) · [時系列](ja/foundations/time-series.md) · [機械学習](ja/foundations/machine-learning.md) · [オプションの数学](ja/foundations/options-math.md)
- [用語集](ja/glossary.md)：90 以上の用語をやさしく解説。各用語は hft.md の数式にリンク

### 📈 戦略（[戦略ライブラリ全体](ja/strategies/README.md)）
| | | |
|---|---|---|
| [📊 株式](ja/strategies/equities/README.md) (20) | [🌍 マルチアセット](ja/strategies/multi-asset/README.md) (7) | [🛢️ コモディティ](ja/strategies/commodities/README.md) (3) |
| [💱 為替](ja/strategies/currencies/README.md) (4) | [🎢 オプションとボラティリティ](ja/strategies/options-volatility/README.md) (3) | [🪙 暗号資産](ja/strategies/crypto/README.md) (3) |
| [⚡ マーケットマイクロストラクチャーと HFT](ja/strategies/market-microstructure/README.md) (4) | [🧪 実行できるコード](ja/code/README.md) (13) | |

### 🧯 自分を騙さないために
- [バックテスト](ja/backtesting/README.md)：[12 の落とし穴](ja/backtesting/pitfalls.md) · [本当に重要な指標](ja/backtesting/metrics.md) · [事前チェックリスト](ja/backtesting/checklist.md)
- [リスク](ja/risk/README.md)：[ポジションサイズ](ja/risk/position-sizing.md) · [ケリー基準](ja/risk/kelly.md) · [ドローダウンと暴落](ja/risk/drawdowns-and-crashes.md)

### 🤖 トレードのための Claude
- [概要](ja/claude/README.md) · [Claude Code 入門](ja/claude/getting-started.md) · [コピペで使えるプロンプト 100 選](ja/claude/prompts.md)
- [リサーチワークフロー](ja/claude/workflows.md)：アイデア → 仕様 → バックテスト → ウォークフォワード → ペーパー → 本番
- [MCP サーバー、スキル、エージェント](ja/claude/mcp-skills-agents.md) · [安全ガードレール](ja/claude/guardrails.md) · [CLAUDE.md テンプレート](ja/claude/templates/CLAUDE.md)
- このリポジトリを Claude Code で開くと使えるスラッシュコマンド：`/learn` `/explain` `/backtest` `/quiz` `/critique`

### 🪙 オンチェーンと暗号資産
- [オンチェーン・クオンツ概要](ja/onchain/README.md) · [DeFi と AMM](ja/onchain/defi-and-amms.md) · [オンチェーンデータ](ja/onchain/onchain-data.md) · [予測市場](ja/onchain/prediction-markets.md)

### 🧰 ツールとリソース
- [オープンソースライブラリ](ja/tools/README.md) · [データソース](ja/tools/data-sources.md) · [証券会社と API](ja/tools/brokers-and-apis.md) · [有料ターミナルの無料代替](ja/tools/free-alternatives.md)
- [書籍](ja/learn/books.md) · [講座と動画](ja/learn/courses-and-videos.md) · [ブログ・ニュースレター・ポッドキャスト](ja/learn/blogs-and-podcasts.md)
- [🎯 クオンツ面接対策](ja/interview-prep/README.md)

---

## 🌐 関連サイト

| | 内容 | おすすめページ |
|---|---|---|
| **[hft.md](https://hft.md)** | インタラクティブな 3D で学ぶクオンツ金融：確率から HFT まで、21 レッスン、94 の数式、面接問題集 | [コース](https://hft.md/learn/) · [数式](https://hft.md/formulas/) · [問題集](https://hft.md/questions/) · [クオンツ本棚（216 冊）](https://hft.md/quant-books/) · [Quant Tube](https://hft.md/quant-tube/) · [AI トレード用プロンプト 1,569 件](https://hft.md/prompts/) |
| **[quants.md](https://quants.md)** | トレーダー向け Claude Code コンポーネント集：MCP サーバー、スキル、エージェント、フック、コマンド。実際のお金を動かせるかどうかのタグ付き | [MCP サーバー](https://quants.md/mcps/) · [スキル](https://quants.md/skills/) · [エージェント](https://quants.md/agents/) · [フック](https://quants.md/hooks/) · [スターターセット](https://quants.md/collections/) · [証券会社](https://quants.md/brokers/) |
| **[The Claude Quant Playbook](https://hft.md/claude-quant/)** | 電子書籍＋コード：Claude でトレードシステムを構築・検証・運用。118 ページ、テスト済み Python プロジェクト、プロンプト 150 個、Claude スキル 3 つ、トレード日誌 | [入手する](https://hft.md/claude-quant/) |

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / Claude トレード関連リソースを紹介しています。
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · 3D の数学解説は **[hft.md](https://hft.md)** · Claude Code ツールは **[quants.md](https://quants.md)**

---

## 🙌 コントリビュート

良い論文やツール、間違いを見つけたら [CONTRIBUTING.md](ja/CONTRIBUTING.md) をご覧ください。戦略ページの追加、事実の修正、実行できるサンプルの追加、そして日本語訳の改善も大歓迎です。

## ⭐ 応援

役に立ったら**スターを付けて**（他の人が見つけやすくなります）、**[𝕏 で @RitOnchain をフォロー](https://x.com/intent/follow?screen_name=RitOnchain)**してください。

## ⚖️ ライセンスと免責事項

コード：MIT。文章コンテンツ：CC BY 4.0。共有・改変は自由です。**@RitOnchain** のクレジットとリンクを記載してください。詳しくは [LICENSE](LICENSE) と [DISCLAIMER.md](ja/DISCLAIMER.md) をご覧ください。**本リポジトリの内容は投資助言ではありません。** トレードには損失のリスクがあります。まずはペーパートレードから始めましょう。

<sub>非公式のコミュニティプロジェクトであり、Anthropic とは提携しておらず、承認も受けていません。Claude および Claude のロゴは Anthropic, PBC の商標です。</sub>

---

<div align="center">

**[🗺️ 学習マップ](ja/learning-map/README.md)** · **[🏠 ホーム](README.ja.md)** · **[📈 戦略](ja/strategies/README.md)** · **[🤖 トレードのための Claude](ja/claude/README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>🌐 [English](README.md) · [简体中文](README.zh-CN.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/RitOnchain">@RitOnchain</a> · 数学は <a href="https://hft.md">hft.md</a> · Claude Code のトレードツールは <a href="https://quants.md">quants.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
