"""A repair or a review round of a chapter changes the sections its findings name, one answer each (§LVI P1/P7):
one answer of a whole revised chapter (five sections, ~27k characters) ran into the output limit, and a review round
that rewrote every section anew brought new faults each round (02 of 4.12)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

import pytest

from adk.orchestration import agent_texts as texts
from adk.orchestration.building.builder import sections_named
from tests.documents.test_chapters_written_by_section import _writer_orch


def _written(orch: Any) -> None:
    (orch.workspace_dir / "thesis.md").write_text(
        "## Rozdział 1: Wstęp\nWprowadzenie.\n\n### 1.1 Problem\nStary problem.\n\n### 1.2 Cel i teza\nStary cel.\n\n"
        "### 1.3 Układ\nStary układ.\n",
        encoding="utf-8",
    )


def test_the_sections_a_finding_names_are_read_from_its_text():
    assert sections_named("thesis.md, Chapter 4, section 4.2 -- Math command outside math mode", "4", 5) == [2]
    assert sections_named("W podsekcji 4.4 tekst twierdzi … (4.3, 5.1, 5.2)", "4", 5) == [3, 4]
    assert sections_named("F1 = 0.521 i 4.25 oraz 4.9 i 14.2", "4", 5) == []  # values, an unplanned section, another chapter


def test_a_repair_naming_a_section_revises_only_that_section(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    orch, calls = _writer_orch(tmp_path, monkeypatch)
    _written(orch)
    monkeypatch.setattr(orch, "_call_agent", lambda _md, payload, **_k: calls.append(payload) or {
        "output": {"section_title": "1.2 Cel i teza", "section_content": "Nowy cel."}
    })

    orch._execute_builder_step({
        "task_id": "T1_FIX1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "repair_of": "T1",
        "description": "Fix thesis.md#ch1: thesis.md, Chapter 1, section 1.2 -- Math command outside math mode (\\times)",
    }, "SML")

    assert len(calls) == 1 and "revises ONLY section 1.2 (Cel i teza)" in calls[0]["task"]["description"]
    thesis = (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    assert "Nowy cel." in thesis and "Stary cel." not in thesis
    assert "Stary problem." in thesis and "Stary układ." in thesis  # the other sections are as they were


def test_a_review_round_revises_the_named_sections_one_answer_each(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    orch, calls = _writer_orch(tmp_path, monkeypatch)
    _written(orch)
    monkeypatch.setattr(orch, "_call_agent", lambda _md, payload, **_k: calls.append(payload) or {"output": {}})
    description = texts.review_section_task("thesis.md#ch1", ["W podrozdziale 1.1 brak definicji — dodać", "Sekcja 1.3 powtarza 1.1 — skrócić"])

    try:
        orch._execute_builder_step({"task_id": "V1_1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer",
                                    "description": description, "review_round": 1}, "SML")
    except Exception:  # noqa: BLE001 - the empty answers are rejected; the calls are what is checked
        pass

    asked = [c["task"]["description"] for c in calls if "rejected_answer" not in c]
    assert [d.split("revises ONLY section ")[1][:3] for d in asked] == ["1.1", "1.3"]


def test_a_repair_naming_no_section_asks_for_the_changed_sections_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    orch, calls = _writer_orch(tmp_path, monkeypatch)
    _written(orch)

    orch._execute_builder_step({"task_id": "T1_FIX1", "target_node": "thesis.md#ch1", "description": "Fix chapter 1",
                                "assigned_agent": "seed_writer", "repair_of": "T1"}, "SML")

    assert len(calls) == 1 and texts.REVISE_CHANGED_SECTIONS_ONLY.strip() in calls[0]["task"]["description"]


def test_a_repair_may_answer_with_edits_of_the_named_passages(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """F2 (§LVII.6): the edited passage changes and nothing else of the text is touched."""
    orch, calls = _writer_orch(tmp_path, monkeypatch)
    _written(orch)
    before = (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    monkeypatch.setattr(orch, "_call_agent", lambda _md, payload, **_k: calls.append(payload) or {
        "output": {"edits": [{"find": "Stary cel.", "replace": "Nowy cel."}], "summary": "s"}
    })

    orch._execute_builder_step({
        "task_id": "T1_FIX1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "repair_of": "T1",
        "description": "Fix thesis.md#ch1: thesis.md, Chapter 1, section 1.2 -- the aim overstates the result",
    }, "SML")

    assert (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8") == before.replace("Stary cel.", "Nowy cel.")


def test_edits_that_do_not_apply_leave_the_text_as_it_was_and_say_why(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    from adk.orchestration.common import MaterializationError

    orch, _calls = _writer_orch(tmp_path, monkeypatch)
    _written(orch)
    before = (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    cases = {
        "occurs 2 times": [{"find": "Stary", "replace": "Nowy"}],
        "is not in thesis.md": [{"find": "Brak takiego zdania.", "replace": "x"}],
        "drops the heading": [{"find": "### 1.3 Układ\nStary układ.", "replace": "Nowy układ."}],
        "needs 'find'": [{"replace": "x"}],
    }
    for reason, edits in cases.items():
        # the first edit applies, the second does not: nothing of the answer is saved
        with pytest.raises(MaterializationError, match=reason):
            orch._materialize_workspace_artifact("thesis.md", {"edits": [{"find": "Stary cel.", "replace": "Nowy cel."}, *edits]})
        assert (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8") == before


def test_the_edits_of_a_section_call_apply_in_that_section_only(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """01 of 13.12: a pointer quoted alone occurred twice in thesis.md, once in the section the call revised; 76
    answers were rejected for it."""
    from adk.orchestration.common import MaterializationError

    orch, _calls = _writer_orch(tmp_path, monkeypatch)
    _written(orch)
    orch._materialize_workspace_artifact("thesis.md", {"edits": [{"find": "Stary", "replace": "Nowy"}]}, part="1.3")
    text = (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    assert "### 1.3 Układ\nNowy układ." in text and "Stary problem." in text and "Stary cel." in text
    with pytest.raises(MaterializationError, match="is not in section 1.1"):
        orch._materialize_workspace_artifact("thesis.md", {"edits": [{"find": "Stary cel.", "replace": "x"}]}, part="1.1")


def test_an_authors_request_that_failed_is_rewritten_whole_the_second_time():
    retry = texts.author_task_retry(["edit 1: 'find' 'x' is not in section 3.1"])
    assert "send no 'edits'" in retry and "whole" in retry
