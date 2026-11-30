# 第3回：ツールを使うエージェント

[成長一覧へ](../README.md) · [第2回へ](../lec02/README.md) · [第4回へ](../lec04/README.md)

第1回はモデルに質問するだけでした。この版では、モデルが必要なツールを選び、その結果を受け取って回答します。

1. [agent.py](agent.py) の `INSTRUCTIONS`：回答のルール。
2. 同じファイルの `agent.tool_plain(...)`：使える3つのツール。
3. [tools.py](tools.py)：用語集検索・講義要約・クイズの実際の処理。

第3回完了コミット `6f2d0fe` の指示と3ツールを基にしています。
当時の教材に先行同梱されていたMCP部分は、第6回との違いを読みやすくするため除いています。

```bash
# リポジトリ直下で実行。ツール一覧はAPIキー不要
uv run python -m app.lec03.agent --list-tools
# 以下はGEMINI_API_KEYが必要
uv run python -m app.lec03.agent --trace "AIE2026の宿題の3レベルとは？"
uv run python -m app.lec03.agent --trace "第2回の確認問題を出して"
```

この版は講義PDFの検索を行いません。[第5回のagent.py](../lec05/agent.py) と並べると、指示とツールの増分が分かります。
用語集データは共通の [data/glossary.json](../../data/glossary.json)、提出物は [第3回解答](../../lectures/03/answer.md) です。
