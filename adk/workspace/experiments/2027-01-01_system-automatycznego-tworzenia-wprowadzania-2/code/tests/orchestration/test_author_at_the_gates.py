"""The promotor gates with the author in the run (9.12): the author sees what they approve, and a note never stops the
run — it goes back into the stage it is about (outline, interfaces, thesis) and the gate asks again."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

from adk.orchestration import agent_texts as texts
from adk.orchestration.common import _RunState
from adk.orchestration.verification.thesis_review import MAX_REVIEW_ROUNDS
from tests.support.staged_planning import _base_plan, _make_orch, _module_calls, _run


def _author(answers: list[str]):
    """An author answering in order; records (gate, question, options, details)."""
    asked: list[tuple[str, str, list[str], str]] = []
    queue = iter(answers)

    def ask(question: str, options: list[str], asked_by: str, _context: dict, details: str = "", free_text: bool = False) -> str:
        assert free_text
        asked.append((asked_by, question, options, details))
        return next(queue)

    return ask, asked


def test_notes_on_the_outline_revise_it_and_the_gate_asks_again(tmp_path: Path) -> None:
    orch = _make_orch(tmp_path)
    orch.ask_author, asked = _author([texts.GATE_NOTES, "Dodaj rozdział o ograniczeniach.", texts.GATE_APPROVE, texts.GATE_APPROVE])
    (plan_out, _interfaces, blockers), calls = _run(orch, _base_plan())
    assert not blockers and plan_out["tasks"]
    assert [a[0] for a in asked] == ["GATE_1_OUTLINE_APPROVAL"] * 3 + ["GATE_2_METHODOLOGY_APPROVAL"]
    assert asked[0][2] == [texts.GATE_APPROVE, texts.GATE_NOTES] and asked[1][2] == []  # "Mam uwagi" -> what to change
    assert "**Teza:** A+B=3" in asked[0][3] and "`src/mod_a.py`" in asked[0][3]  # the author sees the plan
    assert "```python" in asked[3][3] and "def helper_a" in asked[3][3]  # and then the interfaces
    outlines = [p for a, p in calls if a == "plan_outline"]
    assert len(outlines) == 2 and any("Dodaj rozdział o ograniczeniach." in f for f in outlines[1]["feedback"])


def test_a_note_naming_a_module_reopens_only_that_module(tmp_path: Path) -> None:
    orch = _make_orch(tmp_path)
    orch.ask_author, asked = _author([texts.GATE_APPROVE, "W src/mod_b.py helper_b ma mieć docstring po polsku.", texts.GATE_APPROVE])
    (_plan_out, _interfaces, blockers), calls = _run(orch, _base_plan())
    assert not blockers and [a[0] for a in asked] == ["GATE_1_OUTLINE_APPROVAL"] + ["GATE_2_METHODOLOGY_APPROVAL"] * 2
    modules = _module_calls(calls)
    assert modules[4:] == ["src/mod_b.py"]  # four modules first; then only the one the note names
    reopened = [p for a, p in calls if a == "plan_module"][4]
    assert "docstring po polsku" in json.dumps(reopened, ensure_ascii=False)
    assert len([a for a, _ in calls if a == "plan_outline"]) == 1


def test_without_an_author_the_plan_asks_nobody(tmp_path: Path) -> None:
    orch = _make_orch(tmp_path)
    (plan_out, _interfaces, blockers), _calls = _run(orch, _base_plan())
    assert not blockers and plan_out["tasks"] and orch.ask_author is None


def _reviewing(tmp_path: Path, reviewer_output: dict[str, Any]):
    from adk.orchestrator import NeuroSymbolicOrchestrator

    src_adk = Path(__file__).resolve().parent.parent.parent / "adk"
    dst_adk = tmp_path / "adk"
    for part in ("state", "agents", "tools"):
        shutil.copytree(src_adk / part, dst_adk / part)
    (dst_adk / "workspace").mkdir(parents=True, exist_ok=True)
    (dst_adk / "workspace" / "thesis.md").write_text("## Rozdział 1: Wstęp\nTekst.\n", encoding="utf-8")
    orch = NeuroSymbolicOrchestrator(adk_root=dst_adk, enable_layer4=False, include_docs=True, provider="mock")
    sent: dict[str, dict] = {}

    def agent(md: Any, payload: dict, **_kw: Any) -> dict:
        sent.setdefault(Path(md).stem, payload)
        return {"status": "ok", "output": reviewer_output if Path(md).stem == "thesis_reviewer" else {"findings": []}}

    orch._call_agent = agent
    orch._review_rounds = MAX_REVIEW_ROUNDS  # the review's own budget is spent: the author's notes are read anyway
    orch._author_notes = ["Rozdział 1 ma mówić o celu pracy."]
    return orch, sent


def test_notes_on_the_thesis_go_to_the_reviewer_past_its_budget_and_send_the_chapter_back(tmp_path: Path) -> None:
    finding = {
        "type": "edit_section", "where": "thesis.md#ch1", "problem": "Brak celu pracy (autor).", "fix": "Dopisz cel.",
        "severity": "blocking", "blocking_kind": "author_request",
    }
    orch, sent = _reviewing(tmp_path, {"verdict": "REVISE", "findings": [finding]})
    state = _RunState(user_prompt="", max_retries=1, multi_cycle_waves=False)
    assert orch._review_thesis(state) is True
    assert sent["thesis_reviewer"]["author_notes"] == ["Rozdział 1 ma mówić o celu pracy."]
    assert [t["target_node"] for t in state.tasks] == ["thesis.md#ch1"]
    assert orch._author_notes == [] and orch._author_notes_unused is False


def test_notes_the_reviewer_turned_into_nothing_are_reported_at_the_next_gate(tmp_path: Path) -> None:
    orch, _sent = _reviewing(tmp_path, {"verdict": "ACCEPT", "findings": []})
    orch.blueprint_path.write_text(json.dumps({"planned_chapters": [{"index": 1, "title": "Wstęp"}]}), encoding="utf-8")
    assert orch._review_thesis(_RunState(user_prompt="", max_retries=1, multi_cycle_waves=False)) is False
    assert orch._author_notes_unused is True
    assert "nie przełożyły się na zmiany" in texts.gate_question("GATE_3_DEFENSE_APPROVAL", unused_notes=True)
    assert "Wstęp — 1 słów" in orch._thesis_gate_summary()
