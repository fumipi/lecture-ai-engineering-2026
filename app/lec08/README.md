# 第8回：変更を記録し、品質ゲートで止める

第8回の宿題を実装した時点のコードを、このフォルダに保存しています。
本体は [gate.py](gate.py) です。同じフォルダの [agent.py](agent.py) を評価し、最新版の `app/gate.py` や `app/agent.py` は呼び出しません。

## 保存したものと共通で使うもの

| ファイル | 役割 |
|---|---|
| [gate.py](gate.py) | 品質ゲート・出典ページ検査・MLflow記録 |
| [agent.py](agent.py) | 第8回時点の指示文・ツール登録・回答生成 |
| [tools.py](tools.py)、[retrieval.py](retrieval.py) | 用語集・資料検索・Tree・Graph |
| [config.py](config.py) | 第8回時点のモデル・検索設定とAPIキーの読み込み |
| [mcp_server.py](mcp_server.py)、[mcp_servers.json](mcp_servers.json) | エージェントのMCPモードで使うサーバーと接続設定 |

取得元と保存時のSHA-256は [snapshot.json](snapshot.json) に記録しています。
最新版と保存版のコードは自動同期しません。最新版を編集しても、このフォルダの指示文・判定・検索ロジック・設定は変わりません。
`data/` の教材・検索DB・評価データと、依存パッケージは共通です。環境変数による上書きや外部API・MCPサービスの変化もあるので、過去の実行環境全体を固定したものではありません。

## 読む順番

1. [課題](../../lectures/08/problem.md) の「実装の進め方」
2. [gate.py](gate.py) の `check_answer` と `CITATION_PAGES`
3. `run_case`：検索結果から `(回, ページ)` を集め、全ルールの合否をまとめる
4. [保存版のテスト](../../tests/test_lec08_snapshot.py)：最新版を読み込めない状態での検索と出典判定
5. [解答・実測と解説](../../lectures/08/answer.md)

## 実行する

リポジトリ直下で実行します。

```bash
# API不要の判定テスト
uv run pytest tests/test_lec08_snapshot.py -q

# 段階0：全テストとベースラインとの差分
uv run python -m app.lec08.gate --stage 0 --no-record

# 段階0＋段階1：登録済み GEMINI_API_KEY を使い、3問を実際に評価する
uv run --with mlflow==3.18.0 python -m app.lec08.gate --name 第8回保存版

# 保存版のエージェントだけを動かす
uv run python -m app.lec08.agent --trace "LoRAは何を固定し、何を学習しますか？"
```

MLflow の記録を開く場合：

```bash
uv run --with mlflow==3.18.0 mlflow server --backend-store-uri sqlite:///.cache/mlflow/mlflow.db --port 5000
```

記録は `.cache/mlflow/` に保存され、Git の対象外です。保存版のexperimentは `lec08-snapshot-gate`、最新版は `lec08-gate` です。使い終わったサーバーは Ctrl+C で止めます。
先の実モデル3件の実測は最新版で行ったものです。保存版はAPI不要の専用7テストと、全86テストを実行する段階0で検証済みです。
段階0はリポジトリ全体のテストを実行するため、将来ほかの回や最新版のテストが失敗した場合も停止します。保存版のコードだけを確認するときは上の専用テストを使ってください。

## 追加したルール

`cited_pages_retrieved`（表示名「出典のページ」）は、回答に書いたすべての出典ページが、その質問の検索結果にあるかを調べます。
`第2回・PDF p.51, p.52` は `{(2, 51), (2, 52)}` として扱います。
検索結果に余分なページがあってもかまいませんが、引用したページが1つでもなければ不合格です。出典がない回答も不合格にします。

ページが存在することの検査なので、本文が主張を本当に裏付けるかまでは保証しません。
今回の対象表記は `p.51, p.52` のような明示的なページ列挙です。`pp.51–53` などの範囲表記・省略記法は対象外です。
