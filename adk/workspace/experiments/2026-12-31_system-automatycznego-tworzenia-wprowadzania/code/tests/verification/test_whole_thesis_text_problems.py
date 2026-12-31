"""A problem of the text found over the whole thesis (a math command outside math mode, a doubled backslash) is the
chapter's that holds it, named with its section and passage (§LVI P3/P4): in 02 of 4.12 a bare `\\times` of
chapter 4 failed chapter 5 three times, whose writer could not remove it, and the run stopped."""

from __future__ import annotations

from pathlib import Path

from adk.hypergraph import save
from adk.orchestration.verification.thesis_checks import text_problem_findings
from tests.support.failed_vertex_project import _TASKS
from tests.support.orchestrator_sandbox import _orch
from tests.support.planned_projects import SPEC, with_plan

_THESIS = (
    "## Rozdział 1: Wstęp\nWprowadzenie.\n\n### 1.1 Problem\nZwykły tekst.\n\n### 1.2 Pomiary\n"
    "Łącznie daje to 5 \\times 3 pomiarów i $a \\times b$ w formule.\n\n"
    "## Rozdział 2: Wnioski\nTeza się potwierdza.\n"
)


def test_a_text_problem_is_placed_in_its_chapter_and_section():
    found = text_problem_findings(_THESIS)

    assert list(found) == [1]
    [finding] = found[1]
    assert finding.startswith("thesis.md, Chapter 1, section 1.2 -- Math command outside math mode (\\times)")
    assert "5 \\times 3 pomiarów" in finding  # the passage, so the writer finds it; `$a \times b$` is math


def test_letters_of_another_script_are_found_and_polish_or_greek_are_not():
    thesis = "## Rozdział 1: Wstęp\n### 1.1 Cel\nZażółć gęślą jaźń, współczynnik α oraz naïve café.\n\n### 1.2 Wyniki\nWyniki данных pokazują 结果.\n"

    [finding] = text_problem_findings(thesis)[1]

    assert finding.startswith("thesis.md, Chapter 1, section 1.2 -- Letters of another script")
    assert "данных, 结果" in finding


def test_another_chapters_text_problem_does_not_fail_this_chapter_and_sends_that_one_back(tmp_path: Path):
    orch = _orch(tmp_path)
    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel"}, {"index": 2, "title": "Wnioski", "focus": "teza"}]
    h = with_plan(orch, SPEC["interfaces"], SPEC["entrypoint"], _TASKS, chapters)
    h.vertices["thesis.md#ch1"].state = "verified"
    save(h, orch.hypergraph_path)
    (orch.workspace_dir / "thesis.md").write_text(_THESIS, encoding="utf-8")

    report = orch._run_verification_step(
        {"task_id": "T2", "target_node": "thesis.md#ch2", "assigned_agent": "seed_writer"}, include_docs=True, is_final_gate=False
    )

    issues = " ".join(report["supervisors"]["pointer_compiler"]["issues"])
    assert "Math command outside math mode" not in issues
    assert orch._project_h().vertices["thesis.md#ch1"].state == "stale"
    assert "section 1.2" in " ".join(orch._project_h().vertices["thesis.md#ch1"].history[-1]["issues"])


def test_a_sections_task_does_not_fail_on_a_word_of_another_section(tmp_path: Path):
    """Own thesis of 27.12: „z公共znego” of section 2.1 failed the tasks of 2.2 and 2.3."""
    orch = _orch(tmp_path)
    sections = [{"title": "Cel", "focus": "cel"}, {"title": "Zakres", "focus": "zakres"}]
    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel", "sections": sections}]
    with_plan(orch, SPEC["interfaces"], SPEC["entrypoint"], _TASKS, chapters)
    (orch.workspace_dir / "thesis.md").write_text(
        "## Rozdział 1: Wstęp\nTekst.\n\n### 1.1 Cel\nWiadomości z公共znego zbioru.\n\n### 1.2 Zakres\nZwykły tekst.\n", encoding="utf-8"
    )

    def issues(target: str) -> str:
        task = {"task_id": "T1", "target_node": target, "assigned_agent": "seed_writer"}
        report = orch._run_verification_step(task, include_docs=True, is_final_gate=False)
        return " ".join(report["supervisors"]["pointer_compiler"]["issues"])

    assert "Letters of another script" not in issues("thesis.md#ch1.2")
    assert "Letters of another script" in issues("thesis.md#ch1.1")
    assert "Letters of another script" in issues("thesis.md#ch1")


def test_the_chapter_holding_the_problem_fails_with_its_place(tmp_path: Path):
    orch = _orch(tmp_path)
    with_plan(orch, SPEC["interfaces"], SPEC["entrypoint"], _TASKS, [{"index": 1, "title": "Wstęp", "focus": "cel"}])
    (orch.workspace_dir / "thesis.md").write_text(_THESIS, encoding="utf-8")

    report = orch._run_verification_step(
        {"task_id": "T1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer"}, include_docs=True, is_final_gate=False
    )

    assert report["status"] == "FAIL"
    assert any("Chapter 1, section 1.2 -- Math command outside math mode" in i for i in report["supervisors"]["pointer_compiler"]["issues"])
