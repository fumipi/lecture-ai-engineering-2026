"""第6回の実コマンドと出力を記録する。6問の生成API利用が発生する。

uv run python -m scripts.run_lec06_checks --output lectures/06/reference/checks.json
"""

import argparse
import json
import os
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from time import perf_counter

from app.config import MODEL, ROOT


CASES = [
    ("direct_tools", "app.agent", ["--list-tools"]),
    ("mcp_tools", "app.mcp_agent", ["--list-tools"]),
    ("glossary", "app.mcp_agent", ["--trace", "AIE2026の講座の宿題にある「3レベル」とは何ですか？"]),
    ("fetch", "app.mcp_agent", ["--trace", "https://modelcontextprotocol.io/ の冒頭を日本語で3行に要約して"]),
    ("aws", "app.mcp_agent", ["--trace", "AWSのドキュメントを検索して、Amazon S3 のバージョニングを2行で説明して"]),
    ("summary", "app.mcp_agent", ["--trace", "第2回では何を学びますか？"]),
    ("quiz_valid", "app.mcp_agent", ["--trace", "第2回のクイズを作って"]),
    ("quiz_invalid", "app.mcp_agent", ["--trace", "第99回のクイズを作って"]),
]


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, required=True)
    args = parser.parse_args()
    if args.output.exists():
        parser.error("出力先が既にあります。別の名前を指定してください。")
    args.output.parent.mkdir(parents=True, exist_ok=True)
    report = {"started_at_utc": datetime.now(timezone.utc).isoformat(), "model": MODEL, "runs": []}
    env = {**os.environ, "PYDANTIC_AI_NO_BANNER": "1"}
    for name, module, arguments in CASES:
        command = [sys.executable, "-m", module, *arguments]
        print(f"[{name}] 実行中", flush=True)
        started = perf_counter()
        try:
            completed = subprocess.run(command, cwd=ROOT, env=env, capture_output=True, text=True, timeout=180)
            output, status = completed.stdout + completed.stderr, completed.returncode
        except subprocess.TimeoutExpired as error:
            parts = [part.decode() if isinstance(part, bytes) else part or "" for part in (error.stdout, error.stderr)]
            output, status = "".join(parts) + "\n180秒でタイムアウトしました。", 124
        for key in (env.get("GEMINI_API_KEY"), env.get("GOOGLE_API_KEY")):
            if key:
                output = output.replace(key, "[REDACTED]")
        report["runs"].append({
            "case": name, "command": ["python", "-m", module, *arguments],
            "exit_code": status, "elapsed_seconds": perf_counter() - started, "output": output,
        })
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        print(f"[{name}] exit={status}", flush=True)
    print(f"記録: {args.output}")
    if any(run["exit_code"] for run in report["runs"]):
        raise SystemExit(1)


if __name__ == "__main__":
    main()
