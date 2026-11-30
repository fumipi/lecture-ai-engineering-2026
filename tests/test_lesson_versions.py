"""回別の完成版が後の回の機能に置き換わらず、独立した入口で動くこと。"""

import importlib
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel
from pydantic_ai.models.test import TestModel

ROOT = Path(__file__).resolve().parents[1]


def module(name):
    return importlib.import_module(f"app.{name}")


@pytest.mark.parametrize("name", [
    "lec01.ask", "lec03.agent", "lec04.judge", "lec05.agent",
    "lec05.retrieval", "lec06.mcp_agent", "lec06.mcp_server",
])
def test_lesson_entrypoints_accept_help_without_api_key(name):
    env = {k: v for k, v in os.environ.items() if k != "GEMINI_API_KEY"}
    result = subprocess.run([sys.executable, "-m", f"app.{name}", "--help"],
                            cwd=ROOT, env=env, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    assert "usage:" in result.stdout


@pytest.mark.parametrize(("lesson", "expected"), [
    ("lec03", {"search_glossary", "get_lecture_summary", "make_quiz"}),
    ("lec05", {"search_glossary", "get_lecture_summary", "make_quiz", "search_materials"}),
])
def test_lesson_agent_offers_its_own_tools(lesson, expected):
    model = TestModel(call_tools=[])
    module(f"{lesson}.agent").agent.run_sync("一覧", model=model)
    assert {tool.name for tool in model.last_model_request_parameters.function_tools} == expected


@pytest.mark.parametrize("lesson", ["lec03", "lec05"])
def test_lesson_tools_read_shared_data(lesson):
    tools = module(f"{lesson}.tools")
    result = json.loads(tools.search_glossary("LoRA"))
    assert result[0]["lecture"] == 2
    assert "LoRA" in tools.get_lecture_summary(2)
    assert "第99回の用語は用語集にありません" in tools.make_quiz(99)


def test_lesson2_dataset_can_be_generated_from_its_entrypoint():
    result = subprocess.run([sys.executable, "-m", "app.lec02.make_sft_dataset"],
                            cwd=ROOT, capture_output=True, text=True, timeout=30)
    assert result.returncode == 0, result.stderr
    rows = [json.loads(line) for line in result.stdout.splitlines()]
    assert rows
    assert all([m["role"] for m in row["messages"]] == ["user", "assistant"] for row in rows)
    assert any("LoRA" in row["messages"][0]["content"] for row in rows)


def test_lesson1_preserves_chat_history(monkeypatch, capsys):
    from types import SimpleNamespace
    ask = module("lec01.ask")
    history = []
    def send(question):
        history.append(question)
        return SimpleNamespace(text="|".join(history), usage_metadata=None)
    chat = SimpleNamespace(send_message=send)
    client = SimpleNamespace(chats=SimpleNamespace(create=lambda **kwargs: chat))
    monkeypatch.setattr(ask.genai, "Client", lambda **kwargs: client)
    monkeypatch.setattr(ask, "get_api_key", lambda: "test")
    answers = iter(["続き", "exit"])
    monkeypatch.setattr("builtins.input", lambda _: next(answers))
    monkeypatch.setattr(sys, "argv", ["app.lec01.ask", "最初"])
    ask.main()
    assert "最初|続き" in capsys.readouterr().out


def test_lesson4_generates_answers_with_lesson3_agent(monkeypatch):
    stage3 = module("lec03.agent")
    judge = module("lec04.judge")
    received = []
    def respond(messages, info):
        assert {t.name for t in info.function_tools} == {
            "search_glossary", "get_lecture_summary", "make_quiz"}
        returns = [p for m in messages for p in m.parts if isinstance(p, ToolReturnPart)]
        if not returns:
            return ModelResponse(parts=[ToolCallPart("get_lecture_summary", {"lecture": 2})])
        received.extend(returns)
        return ModelResponse(parts=[TextPart(str(returns[-1].content))])
    monkeypatch.setattr(stage3, "build_model", lambda: FunctionModel(respond))
    cases = judge.generate_answers([{"question": "第2回の内容は？"}], wait=0)
    assert received
    assert "LoRA" in cases[0]["answer"]
    assert judge.DEFAULT_CASES.is_file() and judge.DEFAULT_RUBRIC.is_file()


def test_lesson5_neighbor_results_flow_through_its_tool(monkeypatch):
    retrieval = module("lec05.retrieval")
    tools = module("lec05.tools")
    pages = [{"page_id": f"a-p{n}", "document_id": "a", "page": n, "content": str(n)}
             for n in [1, 2, 3]]
    monkeypatch.setattr(retrieval, "search", lambda _: [pages[1]])
    monkeypatch.setattr(retrieval, "load_pages", lambda source: pages)
    monkeypatch.setattr(tools, "RAG_INCLUDE_NEIGHBORS", True)
    expanded = json.loads(tools.search_materials("例"))["results"]
    assert [p["page_id"] for p in expanded] == ["a-p2", "a-p1", "a-p3"]
    monkeypatch.setattr(tools, "RAG_INCLUDE_NEIGHBORS", False)
    assert json.loads(tools.search_materials("例"))["results"] == [pages[1]]


def test_lesson6_quiz_returns_through_its_own_mcp_server(tmp_path):
    mcp = module("lec06.mcp_agent")
    config = mcp.read_config()
    assert config["glossary"]["args"][-1] == "app.lec06.mcp_server"
    path = tmp_path / "mcp.json"
    path.write_text(json.dumps({"mcpServers": {"glossary": config["glossary"]}}))
    received = []
    def respond(messages, info):
        returns = [p for m in messages for p in m.parts if isinstance(p, ToolReturnPart)]
        if not returns:
            return ModelResponse(parts=[ToolCallPart("glossary_make_quiz", {"lecture": 99})])
        received.extend(returns)
        return ModelResponse(parts=[TextPart(str(returns[-1].content))])
    result = mcp.build_mcp_agent(path).run_sync("第99回のクイズ", model=FunctionModel(respond))
    assert received
    assert "第99回の用語は用語集にありません" in result.output
    assert "1, 2, 3, 4, 6" in result.output
