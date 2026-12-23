<sub>🌐 [English](../../claude/getting-started.md) · [简体中文](../../zh-CN/claude/getting-started.md) · **日本語**</sub>

> [!NOTE]
> このページは英語の原文を翻訳したものです。内容に相違がある場合は[英語版](../../claude/getting-started.md)が優先されます。

<sub>[トレードのための Claude](README.md)</sub>

# 🚀 トレードのための Claude 入門

## Claude と Claude Code

| | **Claude**（claude.ai、デスクトップ、モバイル） | **Claude Code**（ターミナル、デスクトップ、Web） |
|---|---|---|
| 向いていること | 学習、解説、計画、手早い分析 | プロジェクトの中でコードを書いて実行 |
| ファイルの読み込み | 添付したアップロード | リポジトリ全体 |
| コードの実行 | 分析用のサンドボックスで | あなたのマシンやクラウド環境で、許可を得て |
| ツールとの接続 | コネクター | MCP サーバー、スキル、フック、サブエージェント、スラッシュコマンド |
| このリポジトリでは | **Ask Claude** ボタン | **Open in Claude Code** ボタン＋ `/learn` `/explain` `/backtest` `/quiz` `/critique` |

## ステップ 1：Claude と学ぶ（2 分）

このリポジトリのどれかの **Ask Claude** ボタンを押します。プロンプト入力済みの新しいチャットが開きます。読んで、自分の状況に合わせて書き換え、送信します。

[![Ask Claude](https://img.shields.io/badge/Ask_Claude-→-D97757?style=for-the-badge&logo=claude&logoColor=white)](https://claude.ai/new?q=%E3%81%82%E3%81%AA%E3%81%9F%E3%81%AF%E7%A7%81%E3%81%AE%E3%82%AF%E3%82%AA%E3%83%B3%E3%83%84%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%AE%E5%AE%B6%E5%BA%AD%E6%95%99%E5%B8%AB%E3%81%A7%E3%81%99%E3%80%82%E4%BD%95%E3%81%8B%E3%82%92%E6%95%99%E3%81%88%E3%82%8B%E5%89%8D%E3%81%AB%E3%80%81%E7%A7%81%E3%81%AE%E7%B5%8C%E6%AD%B4%E3%81%AB%E3%81%A4%E3%81%84%E3%81%A6%203%20%E3%81%A4%E3%81%AE%E8%B3%AA%E5%95%8F%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E3%81%9D%E3%81%AE%E3%81%82%E3%81%A8%E3%80%81%E7%A7%81%E3%81%8C%E4%B8%80%E7%95%AA%E9%96%A2%E5%BF%83%E3%81%AE%E3%81%82%E3%82%8B%E5%B8%82%E5%A0%B4%E3%81%AE%E4%BE%8B%E3%81%A7%E3%82%B7%E3%82%B9%E3%83%86%E3%83%9E%E3%83%86%E3%82%A3%E3%83%83%E3%82%AF%E3%83%88%E3%83%AC%E3%83%BC%E3%83%89%E3%81%A8%E3%81%AF%E4%BD%95%E3%81%8B%E3%82%92%E8%AA%AC%E6%98%8E%E3%81%97%E3%80%81%E6%9C%80%E5%BE%8C%E3%81%AB%205%20%E5%95%8F%E3%81%AE%E3%82%AF%E3%82%A4%E3%82%BA%E3%82%92%E5%87%BA%E3%81%97%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82)

## ステップ 2：Claude Code をインストール

**[Claude Code の公式ドキュメント](https://code.claude.com/docs)**に従ってください（インストール方法、要件、認証は変わることがあるので、必ず公式ページを使ってください）。Claude Code は Web 版や Claude デスクトップアプリでも使えます。

## ステップ 3：このリポジトリを開く

```bash
git clone https://github.com/RitOnchain/awesome-claude-trading
cd awesome-claude-trading
pip install -r code/requirements.txt
claude
```

次に `/learn` と入力します。Claude は [CLAUDE.md](../../CLAUDE.md) を読みます。そこには、あなたの家庭教師として振る舞い、正直なバックテストのルールに従うよう書かれています。

セットアップを飛ばしてクラウドを使うこともできます：

[![Open in Claude Code](https://img.shields.io/badge/Open_in_Claude_Code-→-191919?style=for-the-badge&logo=claude&logoColor=D97757)](https://claude.ai/code/new?q=CLAUDE.md%E3%80%81README.ja.md%E3%80%81ja%2Flearning-map%2FREADME.md%20%E3%82%92%E8%AA%AD%E3%82%93%E3%81%A7%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E7%A7%81%E3%81%AE%E5%AE%B6%E5%BA%AD%E6%95%99%E5%B8%AB%E3%81%A8%E3%81%97%E3%81%A6%20%2Flearn%20%E3%81%AE%E6%B5%81%E3%82%8C%E3%82%92%E5%AE%9F%E8%A1%8C%E3%81%97%E3%80%81%E3%83%AC%E3%83%99%E3%83%AB%E3%82%92%201%20%E3%81%A4%E3%81%9A%E3%81%A4%E8%B3%AA%E5%95%8F%E3%81%97%E3%81%A6%E3%81%8B%E3%82%89%E3%80%81%E4%B8%80%E7%B7%92%E3%81%AB%E3%82%B9%E3%83%86%E3%83%BC%E3%82%B8%201%20%E3%82%92%E5%A7%8B%E3%82%81%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82%E6%97%A5%E6%9C%AC%E8%AA%9E%E3%81%A7%E7%AD%94%E3%81%88%E3%81%A6%E3%81%8F%E3%81%A0%E3%81%95%E3%81%84%E3%80%82&repo=RitOnchain%2Fawesome-claude-trading)

## ステップ 4：自分のリサーチプロジェクトを始める

1. 戦略リサーチ用の新しいフォルダを作る。
2. **[CLAUDE.md テンプレート](templates/CLAUDE.md)**をそこにコピーする。Claude が従うリサーチのルール（先読みなし、コスト、ホールドアウト、ペーパーのみ）が設定されています。
3. `code/qtlib.py` をコピーするか、Claude に自分用のエンジンを作ってもらう。
4. 証券会社に接続する**前に**ガードレールを追加：[ガードレール](guardrails.md)。
5. データツールを追加：[MCP サーバー、スキル、エージェント](mcp-skills-agents.md)。

## ステップ 5：ワークフローを使う

[リサーチワークフロー](workflows.md)に従いましょう：アイデア → 仕様 → バックテスト → ウォークフォワード → 懐疑レビュー → ペーパー。

## 大きな差が出るコツ

- **まず計画を求める。**「コードを書く前に計画を書いて、私の OK を待って」
- **自分で検証させる。**「スクリプトを書いて」ではなく「スクリプトを実行して出力を見せて」
- **反対意見を求める。**「この戦略が機能しない最も強い理由は？」
- **仕様ファイルを残す。**ルールが Claude の読み返せるファイルにあると、出来が良くなります。
- **秘密情報は絶対に貼らない。**環境変数や `.env` ファイル、そして [api-key-leak-guard hook](https://quants.md/hooks/api-key-leak-guard/) を使いましょう。

> [!TIP]
> **気に入りましたか？** 𝕏 でほぼ毎日、無料のクオンツ / Claude トレード関連リソースを紹介しています。  
> [![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) · 3D の数学解説は **[hft.md](https://hft.md)** · Claude Code ツールは **[quants.md](https://quants.md)**

---

<div align="center">

**[🗺️ 学習マップ](../learning-map/README.md)** · **[🏠 ホーム](../../README.ja.md)** · **[📈 戦略](../strategies/README.md)** · **[🤖 トレードのための Claude](README.md)**

[![Follow @RitOnchain](https://img.shields.io/badge/Follow-@RitOnchain-000000?style=flat-square&logo=x&logoColor=white)](https://x.com/intent/follow?screen_name=RitOnchain) [![Star](https://img.shields.io/github/stars/RitOnchain/awesome-claude-trading?style=flat-square&label=Star&logo=github)](https://github.com/RitOnchain/awesome-claude-trading)

<sub>🌐 [English](../../claude/getting-started.md) · [简体中文](../../zh-CN/claude/getting-started.md) · **日本語**</sub>

<sub>制作 <a href="https://x.com/RitOnchain">@RitOnchain</a> · 数学は <a href="https://hft.md">hft.md</a> · Claude Code のトレードツールは <a href="https://quants.md">quants.md</a> · 学習目的のみ、投資助言ではありません</sub>

</div>
