"""第8回保存版の入口と、最新版の実装からの独立性を検証する。"""

import importlib.util
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]


def snapshot():
    assert importlib.util.find_spec("app.lec08.gate") is not None, "第8回のゲート本体が保存されていない"
    from app.lec08 import gate
    return gate


@pytest.mark.parametrize("name", ["gate", "agent", "retrieval", "mcp_server"])
def test_snapshot_cli_works_without_api_key(name):
    env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}
    result = subprocess.run(
        [sys.executable, "-m", f"app.lec08.{name}", "--help"],
        cwd=ROOT, env=env, capture_output=True, text=True, timeout=30,
    )
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout


def test_snapshot_can_search_and_reject_citations_without_latest_modules():
    snapshot()
    # 別プロセスで最新版へのimportを禁止。既にimportされたモジュールによる見逃しを防ぐ。
    code = r'''
import sys
for name in ("config", "agent", "gate", "tools", "retrieval", "mcp_server"):
    sys.modules["app." + name] = None
from app.lec08 import agent, gate, retrieval, tools, config, mcp_server
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart

def search(query):
    assert query == "LoRA"
    return [{"lecture": 2, "page": 52, "content": "元の重みを固定する"}]
retrieval.search = search
tools.RAG_INCLUDE_NEIGHBORS = False
def respond(messages, info):
    if any(isinstance(p, ToolReturnPart) for m in messages for p in m.parts):
        return ModelResponse(parts=[TextPart("第2回・PDF p.52, p.99")])
    return ModelResponse(parts=[ToolCallPart("search_materials", {"query": "LoRA"})])
result = gate.run_case(agent.agent, {"id": "snapshot", "question": "LoRA?", "expect_lecture": 2}, FunctionModel(respond))
assert result["retrieved"] == [(2, 52)]
assert result["checks"]["searched"]
assert not result["checks"]["cited_pages_retrieved"]
assert not result["passed"]
assert gate.check_answer("第2回・PDF p.52", ["search_materials"], [], 2, {(2, 52)})["cited_pages_retrieved"]
assert "LoRA" in tools.search_glossary("LoRA")
assert retrieval.load_pages()
config.MODEL = "snapshot-only-model"
assert gate.fingerprint(agent, gate.load_gate_config())["model"] == "snapshot-only-model"
print("snapshot independent")
'''
    result = subprocess.run([sys.executable, "-c", code], cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    assert "snapshot independent" in result.stdout


def test_snapshot_main_evaluates_its_own_agent(monkeypatch):
    gate = snapshot()
    from app import agent as latest
    from app.lec08 import agent, retrieval, tools
    from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
    from pydantic_ai.models.function import FunctionModel

    def wrong_agent():
        pytest.fail("保存版から最新版のモデルを呼んでいる")

    def respond(messages, info):
        if any(isinstance(p, ToolReturnPart) for m in messages for p in m.parts):
            return ModelResponse(parts=[TextPart("第2回・PDF p.52")])
        return ModelResponse(parts=[ToolCallPart("search_materials", {"query": "LoRA"})])

    monkeypatch.setattr(latest, "build_model", wrong_agent)
    monkeypatch.setattr(agent, "build_model", lambda: FunctionModel(respond))
    monkeypatch.setattr(retrieval, "search", lambda query: [{"lecture": 2, "page": 52, "content": "固定"}])
    monkeypatch.setattr(tools, "RAG_INCLUDE_NEIGHBORS", False)
    monkeypatch.setattr(gate, "load_cases", lambda config: [{"id": "snapshot", "question": "LoRA?", "expect_lecture": 2}])
    # stage0の全pytest再帰だけを止め、main→自前agent→ツール→判定は実処理を通す。
    monkeypatch.setattr(gate, "stage0", lambda current, baseline: True)
    assert gate.main(["--no-record"]) == 0


def test_snapshot_paths_resolve_shared_data_and_local_mcp():
    gate = snapshot()
    from app.lec08 import agent, config, tools
    assert gate.ROOT == config.ROOT == ROOT
    assert gate.load_baseline()
    assert len(gate.load_cases(gate.load_gate_config())) == 3
    assert tools.DATA_DIR == ROOT / "data"
    servers = json.loads(agent.MCP_CONFIG.read_text())["mcpServers"]
    assert servers["glossary"]["args"][-1] == "app.lec08.mcp_server"
