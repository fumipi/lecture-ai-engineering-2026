"""第5回宿題の比較実験。実際のGemini APIを使い、実測値と回答をJSONに保存する。

    uv run python -m scripts.compare_rag_neighbors --output .cache/rag/comparison.json

3問を通常検索・前後ページ追加で各1回実行する。生成・埋め込みのAPI利用が発生する。
"""

import argparse
import json
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from pydantic_ai.messages import ToolCallPart, ToolReturnPart

from app import retrieval, tools
from app.agent import agent, build_model, print_trace
from app.config import MODEL, RAG_DOCUMENT_IDS, RAG_TOP_K


QUESTIONS = {
    "memory": "第3回の例では、コンパクションとセッションをまたぐメモリはどう違いますか。日々のメモはすべて長期メモリに入りますか？",
    "lora": "第2回の説明では、LoRAは何を固定し何を学習しますか？ QLoRAは何を加えますか？",
    "missing": "今回作ったRAGの実測平均応答時間と正答率を教えてください。",
}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=Path(".cache/rag/comparison.json"))
    args = parser.parse_args()
    if args.output.exists():
        parser.error("出力ファイルが既にあります。別の名前を指定してください。")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report = {
        "started_at_utc": datetime.now(timezone.utc).isoformat(),
        "model": MODEL, "document_ids": RAG_DOCUMENT_IDS, "top_k": RAG_TOP_K,
        "repeats": 1, "runs": [],
    }
    model = build_model()
    original_setting = tools.RAG_INCLUDE_NEIGHBORS
    try:
        for case, question in QUESTIONS.items():
            for mode in ("baseline", "neighbors"):
                tools.RAG_INCLUDE_NEIGHBORS = mode == "neighbors"
                print(f"\n[{case}/{mode}] {question}", flush=True)
                started = perf_counter()
                result = agent.run_sync(question, model=model)
                elapsed = perf_counter() - started
                print(result.output)
                print_trace(result, elapsed)
                calls, returns = [], []
                for message in result.all_messages():
                    for part in message.parts:
                        if isinstance(part, ToolCallPart):
                            calls.append({"name": part.tool_name, "args": part.args})
                        elif isinstance(part, ToolReturnPart):
                            content = part.content
                            if isinstance(content, str):
                                try:
                                    content = json.loads(content)
                                except json.JSONDecodeError:
                                    pass
                            returns.append({"name": part.tool_name, "content": content})
                usage = result.usage
                report["runs"].append({
                    "case": case, "mode": mode, "question": question,
                    "answer": result.output, "elapsed_seconds": elapsed,
                    "input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens,
                    "requests": usage.requests,
                    "generation_cost_usd": float(usage.cost) if usage.cost is not None else None,
                    "tool_calls": calls, "tool_returns": returns,
                })
                args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    finally:
        tools.RAG_INCLUDE_NEIGHBORS = original_setting
    # 検索語をモデルに任せた比較だけでなく、入口を固定して取得処理自体も比べる。
    query = "コンパクション"
    baseline = retrieval.search(query)
    report["retrieval_probe"] = {
        "query": query,
        "baseline": baseline,
        "neighbors": retrieval.expand_neighbors(baseline, retrieval.load_pages()),
        "note": "同じ検索結果を入力として前後ページ追加だけを比較。回答生成は行わない。",
    }
    args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"\n比較結果: {args.output}")


if __name__ == "__main__":
    main()
