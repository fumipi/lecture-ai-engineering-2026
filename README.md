# AIE2026 演習・宿題リポジトリ

## 松尾研の公式README

出典：[matsuolab/lecture-ai-engineering-2026 のREADME](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/5600938ffd222707dc597b50e45d1f439546bc79/README.md)

取得日：2026年11月30日／取得時の `main`：`5600938`

以下は取得時点の公式READMEです。見出しの階層と相対リンクの行き先だけを調整し、本文・コマンドは保持しています。
公式部分の教材リンクは松尾研のリポジトリへ進みます。このfork独自の変更・解答は下段の「このforkで追加した内容」にまとめています。

<!-- BEGIN UPSTREAM README: 5600938ffd222707dc597b50e45d1f439546bc79 -->
AIエンジニアリング実践講座（AIE2026）の演習と宿題で使うリポジトリです。
講座を通して、**AIエンジニアリングの学習を支援するエージェント**を少しずつ育てていきます。

### 想定する環境

演習は **ブラウザだけで** 進められるように作っています。自分の PC への導入は不要です。

| 使うもの | 用途 | 注意 |
|---|---|---|
| GitHub の **個人** アカウント | このリポジトリを fork し、作業ブランチと PR で提出する | 会社や学校が管理するアカウントでは Codespaces・Copilot が制限されることがあります |
| GitHub Codespaces | 第1・3・5回などの開発環境。`.devcontainer/` の設定で Python 3.12・uv・Node.js が入ったコンテナが自動で用意されます | 個人アカウントの無料枠は月 120 コア時間（2 コアで約 60 時間）。**使い終わったら停止**してください |
| GitHub Copilot（Free でよい） | コードの補完とチャット | Free は補完・チャットの回数に月の上限があります |
| Gemini API（Google AI Studio の無料枠） | LLM の呼び出し。**個人**の Google アカウントでキーを発行し、Codespaces secret `GEMINI_API_KEY` で渡します | 無料枠には 1 分あたり・1 日あたりの上限があります（下の「前提と制約」） |
| Google Colab（T4 GPU、無料枠） | 第2回の LoRA 学習だけに使います | GPU の利用時間に上限があります。終わったらランタイムを削除してください |
| AWS アカウント（運営が配布） | 第7回のデプロイに使います。`aws sso login` でログインします | 作ったリソースには料金がかかります。**演習・宿題が終わったら片付けてください**（Codespaces を止めても AWS の料金は止まりません） |

自分の PC で動かす場合は、Python 3.12 と [uv](https://docs.astral.sh/uv/) を入れて `uv sync --frozen` を実行し、環境変数 `GEMINI_API_KEY` を設定してください。

### はじめに（第1回）

1. このリポジトリを自分のアカウントに **fork** する
2. [Google AI Studio](https://aistudio.google.com/apikey) で Gemini API キーを作る
3. GitHub の **Settings → Codespaces → Secrets** に `GEMINI_API_KEY` を登録し、使う repository に自分の fork を選ぶ
4. 自分の fork で **Code → Codespaces → Create codespace on main**
5. ターミナルで動作確認

```bash
uv run pytest -q
uv run python -m app.ask "LoRAとは何ですか？"
```

詳しい手順は [lectures/01/problem.md](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/5600938ffd222707dc597b50e45d1f439546bc79/lectures/01/problem.md) を見てください。

### 第5回：講義資料を検索する

演習・宿題の手順は [lectures/05/problem.md](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/5600938ffd222707dc597b50e45d1f439546bc79/lectures/05/problem.md)、結果の記入先は [lectures/05/answer.md](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/5600938ffd222707dc597b50e45d1f439546bc79/lectures/05/answer.md) です。

第1〜3回の本講義214ページを埋め込んだ検索DB `data/rag_data/index.sqlite3` を同梱しています。`GEMINI_API_KEY` を設定し、リポジトリ直下で依存関係をそろえたら、検索や回答を試せます。検索時の質問の埋め込みと回答生成にはAPIを使います。

```bash
uv sync --frozen
uv run python -m app.retrieval "LoRA QLoRA 違い"
uv run python -m app.agent --trace "LoRAとQLoRAの違いは？"
uv run python -m app.agent --graph --trace "LoRAとQLoRAの違いは？"
```

教材本文や埋め込み設定を変更した場合は、実験用のDBを作ります。`AIE_RAG_DB` を設定したターミナルでは、作成と検索の両方がそのパスを使います。

```bash
export AIE_RAG_DB="$PWD/.cache/rag/custom.sqlite3"
uv run python -m scripts.build_rag_index
```

同じ実験用DBを再作成する場合は、作成コマンドに `--rebuild` を付けます。同梱DBに戻すときは `unset AIE_RAG_DB` を実行します。Treeモード（`--tree`）と全文投入（`--full-context`）には検索DBは不要です。

### 第7回：チャットアプリを AWS にデプロイする

演習・宿題の手順は [lectures/07/problem.md](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/5600938ffd222707dc597b50e45d1f439546bc79/lectures/07/problem.md)、結果の記入先は [lectures/07/answer.md](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/5600938ffd222707dc597b50e45d1f439546bc79/lectures/07/answer.md) です。

[simplechat/](https://github.com/matsuolab/lecture-ai-engineering-2026/tree/5600938ffd222707dc597b50e45d1f439546bc79/simplechat/) の、Amazon Bedrock を使うチャットアプリを、Terraform で自分の AWS アカウントにデプロイします。Terraform と AWS CLI は Codespaces に入っています（第7回の更新を取り込んだあと、Codespace の Rebuild Container が必要です）。

```bash
aws sts get-caller-identity                 # 実行先の確認
./simplechat/scripts/setup-state-bucket.sh  # state を保存する S3 バケットの作成
cd simplechat/terraform
terraform init -backend-config=backend.hcl
terraform plan -out=day7.tfplan
```

アプリの構成とコマンドの一覧は [simplechat/README.md](https://github.com/matsuolab/lecture-ai-engineering-2026/blob/5600938ffd222707dc597b50e45d1f439546bc79/simplechat/README.md) にあります。

### 構成

```
.devcontainer/   Codespaces の環境定義（Python 3.12、uv、Node.js、Terraform、AWS CLI。起動時に uv sync --frozen）
.github/workflows/test.yml  PR ごとにテストを実行（fork では Actions タブで有効化が必要）
app/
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
simplechat/      第7回：AWS にデプロイするチャットアプリ
  frontend/      画面（React）
  lambda/        API の処理（Bedrock を呼び出す。Python）
  terraform/     AWS のリソースの定義（Terraform）
  scripts/       Terraform の state を保存する S3 バケットの作成・削除
tests/           テスト（APIキー不要）
pyproject.toml / uv.lock  依存パッケージとその固定版
```

### 提出のしかた

1. 回ごとに作業ブランチを作る（例：`git switch -c lec01`）
2. 演習・宿題を行い、`lectures/NN/answer.md` に記入する
3. push して、**自分の fork の中で** 作業ブランチ → `main` の PR を作る

宿題は「基礎・実装・発展」の3レベルがあり、どれか1つに取り組めば完了です。ただし第7回は、「基礎・実装・発展1・発展2」の4つを順に進め、できたところまでを提出します。

### 前提と制約

- **依存パッケージの版は固定**しています（`uv.lock`。Python 3.12、pydantic-ai-slim 2.57.0、google-genai 2.31.0）。講座の期間中は上げません。`uv sync --frozen` でそのまま入れてください。
- **既定のモデルは `gemini-3.5-flash-lite`** です。環境変数 `AIE_MODEL` で切り替えられます（下の「モデルの切り替え」）。ほかのモデルや自前契約の API を使ってもかまいません
- **Gemini API の無料枠にはレート制限**があります。エージェント（第3回以降）は 1 つの質問で LLM を複数回呼ぶので、第1回より早く上限に達します。`レート制限に達しました` と出たら 1 分ほど待ってください。`モデルが混み合っています（503）` が続くときは `AIE_MODEL=gemini-3.1-flash-lite` を試してください
- **API キーは環境変数 `GEMINI_API_KEY` だけ**で渡します。コード・コミット・チャットに貼らないでください。漏れたら AI Studio で削除して作り直します
- Codespaces からインターネットへは出られますが、外から Codespaces の中へは接続できません（ポート転送は既定で非公開）。第6回で自分が起動する MCP サーバーは、Codespaces の中で動きます
- テスト（`uv run pytest -q`）は API キーなしで動きます（LLM を呼ばない TestModel を使用）

### 守ってほしいこと

- **APIキーをコードやコミットに書かない。** Codespaces secret で渡します
- **使い終わったら Codespaces を停止する。** 無料枠を使い切ると起動できなくなります
- AIツール（Copilot など）は使ってかまいません。提案されたコードは、読んで理解してから採用してください

### モデルの切り替え

既定モデルは `gemini-3.5-flash-lite` です。環境変数 `AIE_MODEL` で切り替えられます。

```bash
AIE_MODEL=gemini-3.5-flash uv run python -m app.ask "LoRAとは何ですか？"
```

無料枠には1分あたり・1日あたりのリクエスト上限があります。上限は [Gemini API のレート制限のページ](https://ai.google.dev/gemini-api/docs/rate-limits) で確認してください。

<!-- END UPSTREAM README -->

---

## このforkで追加した内容

ここからは、私たちが `fumipi/lecture-ai-engineering-2026` で追加・整理した学習用の案内です。
以下のリンクはこのfork内のコード・課題・解答へ進みます。
第7回の公式教材・アプリ・開発環境も取り込みました。`app/lec07/` から `simplechat/` へ進めます。AWSへの配置・演習の実施状況は第7回の解答に記録します。

### レッスンごとの完成版を見比べる

**[アプリの成長一覧と読み方（app/README.md）](app/README.md)** から始めてください。
`app/lec01/`〜`app/lec06/` と `app/lec08/` に、その回の機能を分けて読める学習用完成版を並べています。
各回のREADMEに、増えた機能・読む順番・起動コマンドをまとめました。

| 回 | 学ぶこと | コードと実行方法 | 演習・宿題 | 解答・結果 |
|---|---|---|---|---|
| 第1回 | LLMとの会話 | [第1回のアプリ](app/lec01/README.md) | [課題](lectures/01/problem.md) | [解答](lectures/01/answer.md) |
| 第2回 | LoRAによる追加学習 | [第2回の案内](app/lec02/README.md) | [課題](lectures/02/problem.md) | [解答](lectures/02/answer.md) |
| 第3回 | 用語集・ツールを使うエージェント | [第3回のアプリ](app/lec03/README.md) | [課題](lectures/03/problem.md) | [解答](lectures/03/answer.md) |
| 第4回 | 回答品質の評価 | [第4回のアプリ](app/lec04/README.md) | [課題](lectures/04/problem.md) | [解答](lectures/04/answer.md) |
| 第5回 | 講義資料の検索・RAG | [第5回のアプリ](app/lec05/README.md) | [課題](lectures/05/problem.md) | [解答](lectures/05/answer.md) |
| 第6回 | MCP・外部ツールへの接続 | [第6回のアプリ](app/lec06/README.md) | [課題](lectures/06/problem.md) | [解答](lectures/06/answer.md) |
| 第7回 | クラウドへの配置・運用 | [第7回の案内](app/lec07/README.md) | [課題](lectures/07/problem.md) | [解答](lectures/07/answer.md) |
| 第8回 | 品質ゲート・変更の記録 | [第8回の案内](app/lec08/README.md) | [課題](lectures/08/problem.md) | [解答](lectures/08/answer.md) |

### 私たちが加えたもの

- **各回の比較用アプリ**：第3回の用語集エージェントと第5回の資料検索エージェントなどを、別々に開いて実行できます。
- **第5回の前後ページ検索**：検索結果と同じ資料の前後ページも取得する機能と、通常検索との実測比較を追加しました。[解説と結果](lectures/05/answer.md)
- **第6回のMCPツール公開**：既存のクイズ・講義要約をMCPから呼び出し、fetch・AWSの演習とともに動作を記録しました。[解説と結果](lectures/06/answer.md)
- **各回の解答・考察**：`lectures/NN/answer.md` と `reference/` に記録しています。実施範囲や未実施の項目は各解答で確認できます。

### 回別版を使うとき

リポジトリ直下で、使いたい回を指定します。次の一覧表示はAPIキー不要です。

```bash
uv run python -m app.lec03.agent --list-tools
uv run python -m app.lec05.agent --list-tools
```

設定・教材データは共通ですが、学習用の回別コードと教材互換用の `app/` 直下のコードは自動同期されません。
回別版を編集した場合は `app.lecNN...` のコマンドで実行してください。
従来の教材コマンドも引き続き利用できます。

### 今後READMEを更新するとき

上段は公式READMEを取得元・取得日とともに更新し、私たちの説明や変更点は下段に追記します。
公式の説明に、fork独自の機能や実行結果を混ぜないようにします。
