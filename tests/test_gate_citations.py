"""第8回 宿題: 出典の全ページを検索結果と照合する（API不要）。"""

import pytest
from pydantic_ai.messages import ModelResponse, TextPart, ToolCallPart, ToolReturnPart
from pydantic_ai.models.function import FunctionModel

from app import agent as agent_module
from app import gate


@pytest.mark.parametrize(
    ("answer", "retrieved", "expected"),
    [
        ("固定します（第2回・PDF p.52）", {(2, 52)}, True),
        ("固定します（第2回・PDF p.99）", {(2, 52)}, False),
        ("第2回・PDF p.51, p.52", {(2, 51), (2, 52)}, True),
        ("第2回・PDF p.51, p.99", {(2, 51)}, False),
        ("第2回・PDF p.99, p.52", {(2, 52)}, False),
        ("第2回・PDF p.51, p.52, p.99", {(2, 51), (2, 52)}, False),
        ("第2回・PDF p.52", {(3, 52)}, False),
        ("第2回・PDF p.52。第3回・PDF p.12", {(2, 52), (3, 12)}, True),
        ("第2回・PDF p.52。第3回・PDF p.99", {(2, 52), (3, 12)}, False),
        ("第 2 回 ･ PDF p. 51、p. 52", {(2, 51), (2, 52)}, True),
        ("第2回 PDF p52", {(2, 52), (2, 53)}, True),
        ("第2回・PDF p.52, p.52", {(2, 52)}, True),
        ("第2回・PDF p.52", set(), False),
        ("固定します。", {(2, 52)}, False),
        ("", set(), False),
    ],
)
def test_cited_pages_must_all_have_been_retrieved(answer, retrieved, expected):
    checks = gate.check_answer(answer, ["search_materials"], [], 2, retrieved)
    assert "cited_pages_retrieved" in checks
    assert checks["cited_pages_retrieved"] is expected


def test_unretrieved_page_fails_entire_case_and_is_printed(monkeypatch, capsys):
    hit = {"page_id": "lec02-main-p052", "lecture": 2, "page": 52, "content": "元の重みを固定する"}
    monkeypatch.setattr("app.retrieval.search", lambda *args, **kwargs: [hit])

    def respond(messages, info):
        if any(isinstance(p, ToolReturnPart) for m in messages for p in m.parts):
            return ModelResponse(parts=[TextPart("固定します（第2回・PDF p.52, p.99）")])
        return ModelResponse(parts=[ToolCallPart("search_materials", {"query": "LoRA"})])

    result = gate.run_case(
        agent_module.agent,
        {"id": "unretrieved-page", "question": "LoRAは何を固定しますか？", "expect_lecture": 2},
        FunctionModel(respond),
    )
    assert not result["passed"]
    assert result["checks"] == {
        "citation": True,
        "searched": True,
        "no_search_error": True,
        "expected_lecture": True,
        "cited_pages_retrieved": False,
    }
    assert gate.summarize([[result]])["pass_rate"] == 0
    gate.print_case(result)
    assert "出典のページ ✗" in capsys.readouterr().out


def test_matching_page_does_not_override_search_error():
    checks = gate.check_answer("第2回・PDF p.52", ["search_materials"], ["検索失敗"], 2, {(2, 52)})
    assert "cited_pages_retrieved" in checks
    assert checks["cited_pages_retrieved"]
    assert not checks["no_search_error"]
    assert not all(checks.values())
