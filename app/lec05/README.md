# 第5回：講義資料を検索して答える

[成長一覧へ](../README.md) · [第4回へ](../lec04/README.md) · [第6回へ](../lec06/README.md)

第3回の用語集・講義要約・クイズに、**講義資料の本文検索**を加えた版です。
資料から根拠を取得し、回答に「第N回・PDF p.N」を付けます。

1. [agent.py](agent.py)：第3回と変わった指示、追加した `search_materials` の登録。
2. [tools.py](tools.py)：モデルから呼ばれる検索の窓口。
3. [retrieval.py](retrieval.py)：検索、前後ページ追加、Tree・Graphの探索。

```bash
# リポジトリ直下で実行。一覧はAPIキー不要
uv run python -m app.lec05.agent --list-tools
# 以下はGEMINI_API_KEYが必要
uv run python -m app.lec05.agent --trace "LoRAとQLoRAの違いは？"
# 第5回宿題：検索したページの前後も取得する
AIE_RAG_NEIGHBORS=1 uv run python -m app.lec05.agent --trace "LoRAとQLoRAの違いは？"
```

`--tree` で目次、`--graph` で関連ページ、`--full-context` で全文を使う方式も試せます。
検索だけを確認するには `uv run python -m app.lec05.retrieval --neighbors "LoRA QLoRA 違い"` を使います。
この版にはMCPモードを含めていません。MCPは第6回のフォルダを開いてください。

設定・同梱の検索DBは共通なので、索引の再作成は不要です。
[第3回版](../lec03/agent.py) と、この版の `INSTRUCTIONS`・`agent.tool_plain(...)` を比較してください。

[第5回解答・実測比較](../../lectures/05/answer.md)
