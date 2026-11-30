"""前後ページの追加を、APIを使わず実際のページ情報とSQLiteで確認する。"""

import json

import pytest

from app import retrieval, tools
from scripts.build_rag_index import build_index


@pytest.fixture
def pages():
    return [
        {"page_id": f"{doc}-p{number:03d}", "document_id": doc,
         "lecture": int(doc[3:5]), "document_title": doc, "section": "章",
         "title": f"ページ{number}", "page": number, "content": f"{doc} 本文{number}"}
        for doc, numbers in [("lec01-main", [1, 2, 3, 4, 6]), ("lec02-main", [1, 2])]
        for number in numbers
    ]


def test_neighbors_keep_ranked_hits_and_deduplicate_overlapping_windows(pages):
    hits = [{**pages[2], "distance": 0.1}, {**pages[1], "distance": 0.2}]
    expanded = retrieval.expand_neighbors(hits, pages)
    assert [p["page_id"] for p in expanded] == [
        "lec01-main-p003", "lec01-main-p002", "lec01-main-p004", "lec01-main-p001",
    ]
    assert expanded[:2] == hits
    assert expanded[2]["content"] == "lec01-main 本文4"
    assert expanded[2]["lecture"] == 1
    assert expanded[2]["page"] == 4
    assert "distance" not in expanded[2]
    assert len(hits) == 2  # 入力を変更しない


@pytest.mark.parametrize(("hit_index", "expected"), [
    (0, ["lec01-main-p001", "lec01-main-p002"]),
    (4, ["lec01-main-p006"]),  # 欠番p.5を飛び越えてp.4を追加しない
    (5, ["lec02-main-p001", "lec02-main-p002"]),
    (6, ["lec02-main-p002", "lec02-main-p001"]),
])
def test_neighbors_stay_in_document_and_use_pdf_page_numbers(pages, hit_index, expected):
    result = retrieval.expand_neighbors([pages[hit_index]], list(reversed(pages)))
    assert [p["page_id"] for p in result] == expected


def test_empty_hits_do_not_add_unrelated_pages(pages):
    assert retrieval.expand_neighbors([], pages) == []


def test_repeated_seed_is_returned_once(pages):
    result = retrieval.expand_neighbors([pages[0], pages[0]], pages)
    assert [p["page_id"] for p in result] == ["lec01-main-p001", "lec01-main-p002"]


def test_search_tool_switches_between_baseline_and_neighbors(tmp_path, monkeypatch):
    source = tmp_path / "lectures.json"
    source.write_text(json.dumps([{
        "id": "lec02-main", "title": "第2回", "content": [{"section": "LoRA", "content": [
            {"id": f"lec02-main-p{n:03d}", "title": f"ページ{n}", "page": n,
             "content": text} for n, text in [(51, "PEFT"), (52, "LoRA"), (53, "形式の調整")]
        ]}],
    }]), encoding="utf-8")
    database = tmp_path / "index.sqlite3"
    build_index(source, database, embedder=lambda text, _: [1, 0] if "ページ52" in text else [0, 1])
    monkeypatch.setattr(retrieval, "RAG_SOURCE", source)
    monkeypatch.setattr(retrieval, "RAG_DB", database)
    monkeypatch.setattr(retrieval, "RAG_TOP_K", 1)
    monkeypatch.setattr(retrieval, "embed_text", lambda *_: [1, 0])

    monkeypatch.setattr(tools, "RAG_INCLUDE_NEIGHBORS", False, raising=False)
    baseline = json.loads(tools.search_materials("LoRA"))["results"]
    assert [p["page"] for p in baseline] == [52]
    monkeypatch.setattr(tools, "RAG_INCLUDE_NEIGHBORS", True, raising=False)
    expanded = json.loads(tools.search_materials("LoRA"))["results"]
    assert [p["page"] for p in expanded] == [52, 51, 53]
    assert expanded[0] == baseline[0]
    assert expanded[1]["content"] == "PEFT"
    assert [p["page"] for p in retrieval.search("LoRA")] == [52]


def test_neighbor_search_reports_invalid_query_without_api(monkeypatch):
    monkeypatch.setattr(tools, "RAG_INCLUDE_NEIGHBORS", True, raising=False)
    result = json.loads(tools.search_materials("  "))
    assert result["results"] == []
    assert "空" in result["error"]
