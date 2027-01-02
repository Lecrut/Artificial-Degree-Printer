"""A chapter is judged by the pointers of the thesis, its own chapter's: in the own thesis of 2026-12-20 the workspace
held the author's project, whose notes on the pointer syntax (`\\ref_ast{file:symbol}`) failed every chapter, and a
placeholder of one chapter („Placeholder in symbolic pointer …”, a message that does not start with the pointer)
failed all the others. 93 chapter tasks failed, none passed."""

from __future__ import annotations

from pathlib import Path

from adk.orchestration.verification.document_audit import _chapter_number
from tests.support.failed_vertex_project import _TASKS
from tests.support.orchestrator_sandbox import _orch
from tests.support.planned_projects import SPEC, with_plan

_THESIS = (
    "## Rozdział 1: Wstęp\nWprowadzenie.\n\n### 1.1 Problem\nZwykły tekst.\n\n"
    "## Rozdział 2: Wnioski\n### 2.1 Wynik\nWartość \\ref_csv{results.csv:<kolumna>} potwierdza tezę.\n"
)


def _issues(tmp_path: Path, target_node: str, project_notes: bool = False) -> list[str]:
    orch = _orch(tmp_path)
    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel"}, {"index": 2, "title": "Wnioski", "focus": "teza"}]
    with_plan(orch, SPEC["interfaces"], SPEC["entrypoint"], _TASKS, chapters)
    (orch.workspace_dir / "thesis.md").write_text(_THESIS, encoding="utf-8")
    if project_notes:  # the author's project, copied into the workspace of an own thesis
        (orch.workspace_dir / "CODEBASE_MAP.md").write_text(
            "Wskaźniki: \\ref_ast{file:symbol}, \\ref_csv{results.csv:<metoda>}, \\ref_csv{file}, rysunek ![p](figures/x.png).\n",
            encoding="utf-8",
        )
    report = orch._run_verification_step(
        {"task_id": "T", "target_node": target_node, "assigned_agent": "seed_writer"}, include_docs=True, is_final_gate=False
    )
    return report["supervisors"]["pointer_compiler"]["issues"]


def test_the_authors_project_notes_are_not_the_thesis(tmp_path: Path):
    for node in ("thesis.md#ch1", "thesis.md"):  # `thesis.md` (no chapter) got every finding of the workspace
        issues = " ".join(_issues(tmp_path / node.replace("#", "_"), node, project_notes=True))

        assert not any(n in issues for n in ("file:symbol", "<metoda>", "\\ref_csv{file}", "figures/x.png"))


def test_a_placeholder_of_another_chapter_does_not_fail_this_one(tmp_path: Path):
    assert not any("<kolumna>" in i for i in _issues(tmp_path, "thesis.md#ch1"))


def test_the_chapter_holding_the_placeholder_fails_on_it_and_so_does_its_section(tmp_path: Path):
    assert any("Placeholder in symbolic pointer \\ref_csv{results.csv:<kolumna>}" in i for i in _issues(tmp_path, "thesis.md#ch2"))
    assert any("<kolumna>" in i for i in _issues(tmp_path / "section", "thesis.md#ch2.1"))


def test_a_section_node_is_its_chapter():
    assert [_chapter_number(n) for n in ("thesis.md#ch3", "thesis.md#ch3.2", "thesis.md", "adk/workspace/thesis.md")] == [3, 3, None, None]
