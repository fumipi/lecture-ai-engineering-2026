# 第1回から第8回へ、アプリの成長を読む

**最初に `lec01/` を開き、各回のREADME → 主要コードの順に読む**と、何が増えたかを追えます。
第3回と第5回には別々の `agent.py` があり、それぞれの機能で実行できます。

| 回 | できること・学ぶこと | 最初に開くコード | 前の段階から増えるもの |
|---|---|---|---|
| [第1回](lec01/README.md) | LLMに質問し、会話を続ける | [ask.py](lec01/ask.py) | モデルへの質問、会話履歴 |
| [第2回](lec02/README.md) | モデルを追加学習し、出力形式を整える | [Colabノートブック](../notebooks/lora_format_tuning.ipynb) | LoRAによる学習と学習前後の比較 |
| [第3回](lec03/README.md) | 用語集を調べて答え、確認問題を出す | [agent.py](lec03/agent.py) → [tools.py](lec03/tools.py) | モデルがツールを選び、結果を読んで回答 |
| [第4回](lec04/README.md) | 回答の品質を評価する | [judge.py](lec04/judge.py) | 評価基準、人の判定との比較 |
| [第5回](lec05/README.md) | 講義資料から根拠を探して答える | [agent.py](lec05/agent.py) → [tools.py](lec05/tools.py) → [retrieval.py](lec05/retrieval.py) | RAG、前後ページ、Tree・Graph・全文投入 |
| [第6回](lec06/README.md) | MCPを通して自作・外部ツールを使う | [mcp_agent.py](lec06/mcp_agent.py) → [mcp_server.py](lec06/mcp_server.py) | ツールの共通接続方式、Web取得、AWS文書検索 |
| [第7回](lec07/README.md) | ブラウザで使うチャットをAWSに配置する | [Simple Chat](../simplechat/README.md) | ログイン、API、クラウドへの配置と運用 |
| [第8回](lec08/README.md) | 変更後の品質を測り、退行を止める | [gate.py](lec08/gate.py) → [agent.py](lec08/agent.py) | 段階的な品質ゲート、出典ページ照合、MLflowでの記録 |

## 「成長」は、すべての機能を毎回足し込むという意味ではない

第1 → 第3 → 第5回では、質問に答えるアプリの能力が増えます。
第2回はモデルを学習する実験、第4回は回答を測る仕組みです。
第6回はツールの接続方法をMCPへ広げる回で、第5回の資料検索をすべて統合した上位版ではありません。
第2回で学習したLoRAも、後の回のGeminiに自動で組み込まれるわけではありません。

## 第3回と第5回を比べる

リポジトリの一番上のディレクトリで実行します。

```bash
# APIキーなしで、モデルに渡るツールの違いを見る
uv run python -m app.lec03.agent --list-tools
uv run python -m app.lec05.agent --list-tools
```

第3回は用語集・講義要約・クイズの3個。第5回は資料検索を加えた4個です。
コードでは、両方の `agent.py` の `INSTRUCTIONS` と `agent.tool_plain(...)` を並べて見てください。
VS Codeなら、片方のファイルを右クリックして「比較対象に選択」、もう片方を右クリックして「選択項目と比較」で表示できます。

```bash
# APIキー設定後、同じ質問への回答とツール呼び出しを比べる
uv run python -m app.lec03.agent --trace "LoRAとQLoRAの違いは？"
uv run python -m app.lec05.agent --trace "LoRAとQLoRAの違いは？"
```

## フォルダの見方

```text
app/
  lec01/   LLMとの会話
  lec02/   LoRA学習への案内・学習データ生成
  lec03/   用語集を使うエージェント
  lec04/   エージェントの回答を評価
  lec05/   講義資料を検索するエージェント
  lec06/   MCPでツールに接続するエージェント
  lec07/   AWS上で動くSimple Chatへの案内
  lec08/   品質ゲート・評価対象エージェント・検索・設定の保存版
  config.py   全体共通のモデル設定・教材パス
  ...         教材の従来コマンド用のファイル
```

第1〜6回と第8回の各フォルダは、**その回の機能を分けて読める学習用完成版**です。
第7回は `simplechat/` の公式アプリへの案内で、コードやインフラの定義を複製していません。
第8回は `app.lec08.gate` が同フォルダの `app.lec08.agent` を評価します。最新版の `app.gate` は引き続き `app.agent` を評価し、保存版とは自動同期しません。
履歴を丸ごとコピーしたものではなく、第3回当時の指示と現在までの完成コードから、各回に関係する機能を取り出しています。
第1〜6回のモデル設定、全回の依存パッケージ・`data/` の教材は共通なので、過去当時の環境やデータの厳密な再現ではありません。第8回は設定コードも `lec08/config.py` に保存しています。
第4回は第3回のエージェント、第6回は第3回の用語集ツールを再利用します。

教材の `python -m app.agent` などは、従来どおり使えます。
学習用の版を編集するときは **`lecNN/` 内のコード**を編集し、**`app.lecNN...` のコマンド**で実行してください。
従来版と回別版は自動同期されません。自分の変更をどちらで試しているかは、起動コマンドで区別できます。
各回の提出物と過去の実測結果は引き続き `lectures/NN/` にあります。
