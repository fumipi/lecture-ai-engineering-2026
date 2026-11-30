# 第6回 解答

## 実施条件

- 取り組んだレベル：**実装**（基礎の講義要約公開も実施）。
- 実施日：2026年11月30日。指定のCodespaces `fuzzy spork` 内の独立した作業コピーで実行。
- モデル：`gemini-3.5-flash-lite`。依存関係は `uv sync --frozen` で固定。
- Codexの支援で実装・テスト・実モデル実行・解説作成を行った記録です。本人が手動で実行したという意味ではありません。
- コマンド、回答全文、CLIのtrace、終了コード、実行時間は [reference/checks.json](reference/checks.json) に保存。
  CLI仕様により各ツールの戻り値は先頭120文字までの表示です。戻り値全文のログではありません。

## 演習

### STEP 1：モデルに見えるツール

`uv run python -m app.agent --list-tools` では次の4個でした。

```text
search_glossary
get_lecture_summary
make_quiz
search_materials
```

`uv run python -m app.mcp_agent --list-tools` では、演習の外部サーバー追加と宿題の公開後、次の9個でした。

```text
glossary_search_glossary
glossary_get_lecture_summary
glossary_make_quiz
fetch_fetch
aws_aws___read_documentation
aws_aws___search_documentation
aws_aws___list_regions
aws_aws___get_regional_availability
aws_aws___retrieve_skill
```

教材取り込み直後のMCP側は `glossary_search_glossary` の1個でした。
サーバー名の接頭辞で、同名のツールを区別できます。AWSの名前は表示どおりで、独自に短縮していません。
直接呼び出す方式もMCP方式も、モデルには名前・説明文・引数の形が渡ります。
ただし、今回MCP側に公開した用語集ツールは3個で、`search_materials` は従来のエージェント側にあります。

### STEP 2：用語集サーバー

質問：`AIE2026の講座の宿題にある「3レベル」とは何ですか？`

```text
[tool call]   glossary_search_glossary({'query': '3レベル'})
```

用語集の戻り値に基づき、基礎・実装・発展の3段階と、どれか1つで完了することを回答しました。
モデル応答は2回でした。最初にツールを呼び、次の応答で結果を読み取っています。

### STEP 3：fetchサーバー

質問：`https://modelcontextprotocol.io/ の冒頭を日本語で3行に要約して`

```text
[tool call]   fetch_fetch({'url': 'https://modelcontextprotocol.io/'})
[tool call]   glossary_search_glossary({'query': 'MCP'})
```

fetchでWeb本文を取得した後、MCPの用語も確認し、日本語の3項目に要約しました。
モデル応答は3回です。外部ツールを呼んだ後に別のツールを使う場合もあり、必ず2回で終わるわけではありません。
HTTPログでは `robots.txt` を確認し、リダイレクト先の本文を取得したことも確認できます。

設定は教材指定の `uvx mcp-server-fetch==2026.11.11 --no-readability-js`。
公開パッケージを取得しますが、サーバーの実行場所は自分のCodespaces内です。

### STEP 4：AWS Knowledgeサーバー

質問：`AWSのドキュメントを検索して、Amazon S3 のバージョニングを2行で説明して`

```text
[tool call]   aws_aws___search_documentation({'search_phrase': 'Amazon S3 バージョニング'})
[tool call]   aws_aws___search_documentation({'topics': ['general'], 'search_phrase': 'Using versioning in S3 buckets'})
```

日本語の検索後、英語の検索語で再検索しました。検索結果を受けて、S3が同じオブジェクトの複数世代を保持し、誤操作などから復元できることを2行で回答しました。
モデル応答は3回でした。

設定の `url` は `https://knowledge-mcp.global.api.aws`。
自分の環境でプロセスを起動するfetchと異なり、AWSが動かしているサーバーへ接続します。

### 気づき・疑問

ツールの機能と、エージェントへの接続方法を分けられる点がMCPの利点だと理解しました。
外部サーバーは設定追加で使えますが、今回もAWS検索が2回走ったように、呼び出し回数や検索語はモデル次第です。
すべて1回ずつの観察であり、毎回同じ回答・ツール順になる保証はありません。

追加前に [fetchの公式README](https://github.com/modelcontextprotocol/servers/tree/main/src/fetch) と
[AWS Knowledgeの公式ページ](https://awslabs.github.io/mcp/servers/aws-knowledge-mcp-server) を確認しました（2026年11月30日）。
fetchの非公開IP・robots.txtの保護を解除するオプションは使っていません。
AWSには検索語が送られるため、今回のような公開情報の質問を使用しました。

## 宿題：実装レベル

### やったこと

[app/mcp_server.py](../../app/mcp_server.py) に次の2行を追加しました。

```python
server.tool()(tools.get_lecture_summary)
server.tool()(tools.make_quiz)
```

第3回で作成した `make_quiz` の処理を再利用しています。
[app/tools.py](../../app/tools.py) には、指定した回の用語がなければ、利用可能な回を文字列で `return` する処理が既にありました。
この処理を重複して作らず、MCP経由でも案内がモデルへ届くことを検証しました。

教材から取り込んだ `app/mcp_agent.py` に、宿題用の関数登録や特別な分岐は加えていません。
起動時にサーバーへツール一覧を問い合わせるので、サーバー側の2行だけでクライアントにツールが増えました。
`app/mcp_servers.json` の変更は演習のfetch・AWS追加です。

### 正常な回：第2回のクイズ

```text
[tool call]   glossary_make_quiz({'lecture': 2})
[tool return] glossary_make_quiz -> {"question": "「LoRA」の意味は？", "answer": "事前学習済みの重みは固定したまま、重みの更新分を2つの小さな行列の積（低ランク行列）で表し、その小さな行列だけを学習するPEFT手法。学習するパラメータが少なく、…
[usage] 入力 5,684 tokens / 出力 68 tokens / モデル応答 2 回
```

今回はLoRAの問題が選ばれました。ツールのJSONには問題と答えが入り、モデルの最終回答には学習用の問題が表示されました。
問題の選択は既存関数のランダム選択なので、次回は別の用語になる可能性があります。

### 存在しない回：第99回のクイズ

```text
[tool call]   glossary_make_quiz({'lecture': 99})
[tool return] glossary_make_quiz -> 第99回の用語は用語集にありません。用語がある回: 1, 2, 3, 4, 6…
[usage] 入力 5,623 tokens / 出力 93 tokens / モデル応答 2 回
```

`lecture: 99` のまま実際に呼ばれ、別の回へ勝手に置き換わっていません。
戻り値を受けて、モデルはクイズを作れないと伝え、利用可能な第1・2・3・4・6回を案内しました。

ただし、最終回答の「第99回は講座の予定に含まれていない」は、ツールが返した「用語集にない」より強い言い方です。
今回ツールが確認したのは用語の登録状況であり、講座の予定全体ではありません。
MCPで正しく結果が届いても、モデルの言い換えまで完全に保証するわけではないと分かりました。

### returnと例外の違い

今回は通常の戻り値なので `[tool return]` に表示され、次のモデル入力では `ToolReturnPart` になります。
存在しない回でも通信失敗として扱わず、モデルが利用者へ説明する材料として返しています。

教材のクライアントは、ツール失敗が `RetryPromptPart` として伝わる場合、`[tool error]` を表示します。
これは正常なツール結果とは別の扱いで、モデルが再試行を判断する材料になります。
本実装では意図的に例外を発生させる変更は行っておらず、例外時の実モデル比較は未実施です。

### 講義要約の確認

```text
[tool call]   glossary_get_lecture_summary({'lecture': 2})
```

「第2回では何を学びますか？」に対して、ファインチューニング・SFT・LoRAなどの要点を回答しました。
モデル応答は2回で、クライアントを変えずに追加した要約ツールも使えました。

### テストと再実行方法

`uv run --frozen pytest -q`：**39 passed**。
追加テストは実際のMCPサーバーを標準入出力で起動し、LLMだけをテスト用モデルに置き換えています。

- 一覧に `make_quiz` と `get_lecture_summary` が現れること。
- 第2回の結果が、用語集に登録された問題と答えに一致すること。
- 第0・-1・5・99回の案内が、次のモデル入力へ届くこと。
- 範囲外も通常の戻り値となり、`RetryPromptPart` にならないこと。

第5回は講義自体が存在していても、現在の用語集には用語がないため追加しました。
「1〜6の数値なら有効」という判定ではなく、実データの有無で案内することを確かめています。
テストではfetch・AWSを切り離し、外部サービスの稼働状況やAPIキーに依存させていません。

実モデルでは一覧2コマンドと6質問、計8コマンドすべて終了コード0で、各質問の期待するツール呼び出しもtraceで確認しました。
再実行はAPIキーを設定済みの環境で、次のコマンドを使います（6質問分の生成API利用が発生します）。

```bash
uv sync --frozen
uv run --frozen pytest -q
uv run --frozen python -m scripts.run_lec06_checks --output /tmp/lec06-checks-new.json
```

出力先は未作成のファイルを指定します。既存の実測記録は上書きしません。

## 教材の取り込み

自分のforkのマージ済みmainを基点に `lec06` を作成し、公式リポジトリをfetchしました。
第6回に対応する `c8fcd69`・`4155b64`・`b15dcf5` を別コミットとして取り込んでいます。
第1〜5回の解答、クイズ関数、前後ページ検索を保持しています。
