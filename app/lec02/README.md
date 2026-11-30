# 第2回：モデルをLoRAで追加学習する

[成長一覧へ](../README.md) · [第1回へ](../lec01/README.md) · [第3回へ](../lec03/README.md)

この回はColabでの学習実験です。第1回のGeminiアプリを直接書き換える回ではありません。
主な完成物は既存の [LoRAノートブック](../../notebooks/lora_format_tuning.ipynb)、
[学習前後の結果](../../lectures/02/reference/README.md)、[解答・考察](../../lectures/02/answer.md) にあります。
ノートブックは複製せず、ここから開けるようにしています。

ノートブックでは、データの準備 → 学習前評価 → LoRA学習 → 学習後評価の順に読みます。
出力形式が整うことと、内容が正しくなることは別々に評価します。
学習済みLoRAを後の回のGeminiエージェントが使う構成にはしていません。

[make_sft_dataset.py](make_sft_dataset.py) は発展課題用の学習データ生成コードです。
共通の用語集から、質問・答えのペアをJSONLにします。学習そのものは行いません。

```bash
# リポジトリ直下で実行。APIキー不要。必要な場合だけ生成する
uv run python -m app.lec02.make_sft_dataset > /tmp/glossary_sft.jsonl
```

基礎の宿題では学習エポック数を変更しました。このスクリプトの実行を、発展課題の学習・評価まで完了したという意味では扱いません。
