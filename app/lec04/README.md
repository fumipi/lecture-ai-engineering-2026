# 第4回：回答の品質を評価する

[成長一覧へ](../README.md) · [第3回へ](../lec03/README.md) · [第5回へ](../lec05/README.md)

第3回で答えられるようにしたアプリを、評価セットと基準で確かめる回です。
[judge.py](judge.py) の `JudgeResult` → `judge_prompt()` → `judge_cases()` → `summarize()` の順に読むと、評価と集計の流れを追えます。

通常は、保存済みの回答を採点します。`--generate` で回答を作り直す場合は、[第3回版のエージェント](../lec03/agent.py) を使います。
これにより、後から加わった第5回の資料検索が第4回の評価に混ざりません。

```bash
# リポジトリ直下で実行。APIキーなしの動作確認（実モデルの評価ではない）
uv run python -m app.lec04.judge --model test
# Geminiで評価する場合はGEMINI_API_KEYが必要
uv run python -m app.lec04.judge
```

評価セット・基準・人のラベルは共通です。
この版の既定の出力先は `.cache/lesson_versions/lec04_judge_result.json` で、Gitの対象外です。
過去の提出結果を残したまま試せます。別の保存先には `--out /tmp/my_judge_result.json` を指定します。
`--generate` は指定した `--cases` ファイルを書き換える既存機能なので、試す場合は評価セットのコピーを指定してください。

[第4回解答](../../lectures/04/answer.md) · [評価基準](../../data/eval/rubric.md)
