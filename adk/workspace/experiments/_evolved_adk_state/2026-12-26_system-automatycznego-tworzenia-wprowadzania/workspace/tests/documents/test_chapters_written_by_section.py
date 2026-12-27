"""A chapter is planned as sections and written one section per answer (§LV): one answer of a whole chapter was
400-1200 words, and the theses of 1.12 had about 4000 words in 23 pages. Structure only: no word is counted."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from adk.hypergraph import build_from_plan
from adk.mocks.staged import outline_from_plan
from adk.orchestration.planning.outline import outline_violations
from tests.support.sample_research_project import _ENTRY, _GOOD
from tests.support.staged_planning import _base_plan

_SECTIONS = [{"title": "Problem", "focus": "co badamy"}, {"title": "Cel i teza", "focus": "teza pracy"}, {"title": "Układ", "focus": ""}]


def test_a_chapter_without_two_sections_keeps_the_outline_from_becoming_a_plan():
    outline = outline_from_plan(_base_plan())
    chapters = outline["academic_blueprint"]["planned_chapters"]
    chapters[0]["sections"] = _SECTIONS
    chapters[1]["sections"] = [{"title": "Jedyny", "focus": "x"}, {"title": "", "focus": "bez tytułu"}]

    problems = [p for p in outline_violations(outline, {}, True) if "section" in p]

    assert len(problems) == 1 and "chapter 2 declares 1 section(s)" in problems[0]
    assert not [p for p in outline_violations(outline, {}, False) if "section" in p]  # no thesis, no chapters to check


def test_the_planned_sections_reach_the_chapter_in_the_hypergraph():
    h, found = build_from_plan(_GOOD, _ENTRY, [], [{"index": 1, "title": "Wstęp", "role": "introduction", "sections": _SECTIONS}], ["f1"])

    assert h.edges["N:thesis.md#ch1"].spec["sections"] == _SECTIONS
    # §LVIII.4: each section its own vertex, an S member of the chapter's bag; H stays valid
    assert h.sections_of("thesis.md#ch1") == ["thesis.md#ch1.1", "thesis.md#ch1.2", "thesis.md#ch1.3"]
    assert h.vertices["thesis.md#ch1.2"].kind == "section" and h.vertices["thesis.md#ch1.2"].description == "Cel i teza — teza pracy"
    assert not [v for v in found if v.vertex and "#ch1." in v.vertex]


def test_a_finding_reopens_the_section_it_names_and_the_chapters_verdict_is_its_sections(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """§LVIII.4: the sections are written one by one, verified with their chapter; a finding on 1.2 opens 1.2 only."""
    orch, _calls = _writer_orch(tmp_path, monkeypatch)
    task = {"task_id": "T1", "target_node": "thesis.md#ch1", "description": "Chapter 1 (Wstęp) in thesis.md", "assigned_agent": "seed_writer"}
    orch._execute_builder_step(task, "SML")
    h = orch._project_h()
    sections = h.sections_of("thesis.md#ch1")
    assert [h.vertices[s].state for s in sections] == ["drafted"] * 3 and h.vertices[sections[0]].last_writer["task_id"] == "T1"

    orch._on_task_result(task, True)
    assert [h.vertices[s].state for s in sections] == ["verified"] * 3

    orch._remember_verdict("thesis.md#ch1", "T1", ["thesis.md, Chapter 1, section 1.2 -- Math command outside math mode (\\times)"])
    assert [h.vertices[s].state for s in sections] == ["verified", "drafted", "verified"]
    assert "\\times" in h.vertices["thesis.md#ch1.2"].history[-1]["issues"][0] and not h.vertices["thesis.md#ch1.1"].history


def _writer_orch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Any, list[dict[str, Any]]]:
    from tests.support.orchestrator_sandbox import _orch

    orch = _orch(tmp_path)
    orch.include_docs = True
    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction", "sections": _SECTIONS}]
    orch._build_project_hypergraph(_GOOD, {"entrypoint": _ENTRY, "planned_chapters": chapters, "metrics": ["f1"]}, [])
    calls: list[dict[str, Any]] = []

    def fake_call(_agent_md: Path, payload: dict[str, Any], **_: Any) -> dict[str, Any]:
        calls.append(payload)
        k = len(calls)
        section = {"section_title": f"1.{k} {_SECTIONS[k - 1]['title']}", "section_content": f"Treść podrozdziału {'jeden dwa trzy'.split()[k - 1]}."}
        if k == 1:
            return {"output": {"sections": [{"section_title": "Rozdział 1: Wstęp", "section_content": "Wprowadzenie."}, section]}}
        return {"output": section}

    monkeypatch.setattr(orch, "_call_agent", fake_call)
    return orch, calls


def test_a_chapter_with_planned_sections_is_written_one_section_per_answer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    orch, calls = _writer_orch(tmp_path, monkeypatch)

    orch._execute_builder_step({"task_id": "T1", "target_node": "thesis.md#ch1", "description": "Chapter 1 (Wstęp) in thesis.md", "assigned_agent": "seed_writer"}, "SML")

    assert len(calls) == 3
    descriptions = [c["task"]["description"] for c in calls]
    assert "ONLY section 1.1 (Problem)" in descriptions[0] and "chapter heading" in descriptions[0]
    assert "ONLY section 1.3 (Układ)" in descriptions[2] and "last section" in descriptions[2]
    assert "Treść podrozdziału jeden" in calls[2]["existing_content"]  # each answer sees the sections before it
    thesis = (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    assert thesis.index("## Rozdział 1: Wstęp") < thesis.index("### 1.1 Problem") < thesis.index("### 1.2 Cel i teza") < thesis.index("### 1.3 Układ")


def test_a_repair_of_the_chapter_is_one_answer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    orch, calls = _writer_orch(tmp_path, monkeypatch)

    orch._execute_builder_step({"task_id": "T1_FIX1", "target_node": "thesis.md#ch1", "description": "Fix chapter 1", "assigned_agent": "seed_writer", "repair_of": "T1"}, "SML")

    assert len(calls) == 1
