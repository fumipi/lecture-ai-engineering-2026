# AIE2026 演習・宿題リポジトリ

AIエンジニアリング実践講座（AIE2026）の演習と宿題で使うリポジトリです。
講座を通して、**AIエンジニアリングの学習を支援するエージェント**を少しずつ育てていきます。

## レッスンごとの完成版を見比べる

**[アプリの成長一覧と読み方（app/README.md）](app/README.md)** から始めてください。
`app/lec01/`〜`app/lec06/` に、その回の機能を分けて読める学習用完成版を置いています。
各回の内容と入口は、次の一覧から選べます。教材に書かれた従来のコマンドも、そのまま利用できます。

| 回 | 学ぶこと | コードと実行方法 | 演習・宿題 | 解答・結果 |
|---|---|---|---|---|
| 第1回 | LLMとの会話 | [第1回のアプリ](app/lec01/README.md) | [課題](lectures/01/problem.md) | [解答](lectures/01/answer.md) |
| 第2回 | LoRAによる追加学習 | [第2回の案内](app/lec02/README.md) | [課題](lectures/02/problem.md) | [解答](lectures/02/answer.md) |
| 第3回 | 用語集・ツールを使うエージェント | [第3回のアプリ](app/lec03/README.md) | [課題](lectures/03/problem.md) | [解答](lectures/03/answer.md) |
| 第4回 | 回答品質の評価 | [第4回のアプリ](app/lec04/README.md) | [課題](lectures/04/problem.md) | [解答](lectures/04/answer.md) |
| 第5回 | 講義資料の検索・RAG | [第5回のアプリ](app/lec05/README.md) | [課題](lectures/05/problem.md) | [解答](lectures/05/answer.md) |
| 第6回 | MCP・外部ツールへの接続 | [第6回のアプリ](app/lec06/README.md) | [課題](lectures/06/problem.md) | [解答](lectures/06/answer.md) |

## 想定する環境

演習は **ブラウザだけで** 進められるように作っています。自分の PC への導入は不要です。

| 使うもの | 用途 | 注意 |
|---|---|---|
| GitHub の **個人** アカウント | このリポジトリを fork し、作業ブランチと PR で提出する | 会社や学校が管理するアカウントでは Codespaces・Copilot が制限されることがあります |
| GitHub Codespaces | 第1・3・5回などの開発環境。`.devcontainer/` の設定で Python 3.12・uv・Node.js が入ったコンテナが自動で用意されます | 個人アカウントの無料枠は月 120 コア時間（2 コアで約 60 時間）。**使い終わったら停止**してください |
| GitHub Copilot（Free でよい） | コードの補完とチャット | Free は補完・チャットの回数に月の上限があります |
| Gemini API（Google AI Studio の無料枠） | LLM の呼び出し。**個人**の Google アカウントでキーを発行し、Codespaces secret `GEMINI_API_KEY` で渡します | 無料枠には 1 分あたり・1 日あたりの上限があります（下の「前提と制約」） |
| Google Colab（T4 GPU、無料枠） | 第2回の LoRA 学習だけに使います | GPU の利用時間に上限があります。終わったらランタイムを削除してください |

自分の PC で動かす場合は、Python 3.12 と [uv](https://docs.astral.sh/uv/) を入れて `uv sync --frozen` を実行し、環境変数 `GEMINI_API_KEY` を設定してください。

## はじめに（第1回）

1. このリポジトリを自分のアカウントに **fork** する
2. [Google AI Studio](https://aistudio.google.com/apikey) で Gemini API キーを作る
3. GitHub の **Settings → Codespaces → Secrets** に `GEMINI_API_KEY` を登録し、使う repository に自分の fork を選ぶ
4. 自分の fork で **Code → Codespaces → Create codespace on main**
5. ターミナルで動作確認

```bash
uv run pytest -q
uv run python -m app.ask "LoRAとは何ですか？"
```

詳しい手順は [lectures/01/problem.md](lectures/01/problem.md) を見てください。

## 構成

```
.devcontainer/   Codespaces の環境定義（Python 3.12、uv、Node.js。起動時に uv sync --frozen）
.github/workflows/test.yml  PR ごとにテストを実行（fork では Actions タブで有効化が必要）
app/
  README.md      回別完成版の成長一覧・比較方法
  lec01/〜lec06/  各回の学習用完成版（読む順番・実行方法は各README）
  # 以下は教材の従来コマンド用の構成
  config.py      モデル名とAPIキーの読み込み
  ask.py         第1回：LLMに質問する
  tools.py       第3回：エージェントのツール（用語集の検索など）
  agent.py       第3回：Pydantic AI の学習支援エージェント（第5回：講義資料の検索を使う）
  judge.py       第4回：評価セットを LLM に採点させ、人のラベルとの一致率を出す
  retrieval.py   第5回：講義資料の検索・Tree探索・Graph探索・全文投入
  mcp_server.py  第6回：用語集を公開する MCP サーバー
  mcp_agent.py   第6回：MCP サーバーのツールを使うエージェント（MCP クライアント）
  mcp_servers.json 第6回：使う MCP サーバーの設定（mcpServers 形式）
data/
  glossary.json  講座の用語集
  lectures/      各回の要点
  eval/          第4回：評価セット（lec04_cases.jsonl）と採点の基準（rubric.md）
  rag_data/      第5回：講義資料本文（lectures.json）、目次（tree.json）、ページ・用語の関係（graph.json）、検索DB（index.sqlite3）
tools/
  annotate.py    第4回：評価セットにラベルを付ける画面（Streamlit。uv run --with で一時的に足して動かす）
.streamlit/      Streamlit の設定（Codespaces のポート転送で開けるようにする）
lectures/NN/
  problem.md     その回の演習と宿題
  answer.md      あなたが記入して提出するファイル
notebooks/       第2回：Google Colab で動かす LoRA のノートブック（lora_format_tuning.ipynb）
scripts/
  build_rag_index.py 第5回：教材を埋め込み、検索DBを作成する
  make_sft_dataset.py 第2回：学習データの準備
tests/           テスト（APIキー不要）
pyproject.toml / uv.lock  依存パッケージとその固定版
```

## 提出のしかた

1. 回ごとに作業ブランチを作る（例：`git switch -c lec01`）
2. 演習・宿題を行い、`lectures/NN/answer.md` に記入する
3. push して、**自分の fork の中で** 作業ブランチ → `main` の PR を作る

宿題は「基礎・実装・発展」の3レベルがあり、どれか1つに取り組めば完了です。

## 前提と制約

- **依存パッケージの版は固定**しています（`uv.lock`。Python 3.12、pydantic-ai-slim 2.57.0、google-genai 2.31.0）。講座の期間中は上げません。`uv sync --frozen` でそのまま入れてください。
- **既定のモデルは `gemini-3.5-flash-lite`** です。環境変数 `AIE_MODEL` で切り替えられます（下の「モデルの切り替え」）。ほかのモデルや自前契約の API を使ってもかまいません
- **Gemini API の無料枠にはレート制限**があります。エージェント（第3回以降）は 1 つの質問で LLM を複数回呼ぶので、第1回より早く上限に達します。`レート制限に達しました` と出たら 1 分ほど待ってください。`モデルが混み合っています（503）` が続くときは `AIE_MODEL=gemini-3.1-flash-lite` を試してください
- **API キーは環境変数 `GEMINI_API_KEY` だけ**で渡します。コード・コミット・チャットに貼らないでください。漏れたら AI Studio で削除して作り直します
- Codespaces からインターネットへは出られますが、外から Codespaces の中へは接続できません（ポート転送は既定で非公開）。第6回で自分が起動する MCP サーバーは、Codespaces の中で動きます
- テスト（`uv run pytest -q`）は API キーなしで動きます（LLM を呼ばない TestModel を使用）

## 守ってほしいこと

- **APIキーをコードやコミットに書かない。** Codespaces secret で渡します
- **使い終わったら Codespaces を停止する。** 無料枠を使い切ると起動できなくなります
- AIツール（Copilot など）は使ってかまいません。提案されたコードは、読んで理解してから採用してください

## モデルの切り替え

既定モデルは `gemini-3.5-flash-lite` です。環境変数 `AIE_MODEL` で切り替えられます。

```bash
AIE_MODEL=gemini-3.5-flash uv run python -m app.ask "LoRAとは何ですか？"
```

無料枠には1分あたり・1日あたりのリクエスト上限があります。上限は [Gemini API のレート制限のページ](https://ai.google.dev/gemini-api/docs/rate-limits) で確認してください。
