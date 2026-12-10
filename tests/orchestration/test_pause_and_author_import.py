"""„Eksportuj i wstrzymaj” (§LXIII): the author pauses the run, takes the thesis as LaTeX, edits it and gives it back
with notes; every edited section becomes a writer task on that section only, the notes are placed by the triage. And
the prerequisite (§LXIII.0): a chapter sent back for a stale pointer or a LaTeX error is revised in the sections at
fault, not written anew (03 of 8.12 wrote 3.1-3.2 seven times for one TikZ error)."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from adk.core.human import set_human_handler
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import _RunState
from adk.orchestration.run.author_import import BACK_MATTER, PREAMBLE, changed_parts, read_import, split_marked
from adk.orchestration.run.gate_summary import directions_summary
from adk.orchestration.run.pause import EXPORT_DIR, EXPORT_ZIP, IMPORT_DIR, PAUSE_FILE
from adk.orchestration.run.send_back_scope import sections_at_fault
from adk.orchestration.verification.factual_audit import pdf_error_section
from adk.tools.building.thesis_layout import THESIS_LEVELS, _body_headings, _escape_latex_prose, _section_marks
from tests.support.sample_research_project import _ENTRY, _GOOD

_TEX = (
    "\\documentclass{report}\n\\begin{document}\n"
    "%% adk:3\n\\chapter{Metoda}\nWstęp rozdziału.\n"
    "%% adk:3.1\n\\section{Cel}\nCelem jest 50\\% więcej.\n"
    "%% adk:3.2\n\\section{Algorytm}\nAlgorytm działa w czasie 0.91 s.\n"
    "\\bibliography{references}\n\\end{document}\n"
)
_F1 = "\\ref_csv{results.csv:proposed+f1:value}"
_THESIS = (
    "## Rozdział 1: Wstęp\nCel.\n\n"
    "## Rozdział 3: Metoda\nWstęp rozdziału.\n\n### 3.1 Cel\nCelem jest więcej.\n\n"
    f"### 3.2 Algorytm\nAlgorytm daje F1 {_F1}.\n"
)
_CHAPTERS = [
    {"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction"},
    {"index": 3, "title": "Metoda", "focus": "metoda", "role": "method",
     "sections": [{"title": "Cel", "focus": "cel"}, {"title": "Algorytm", "focus": "algorytm"}]},
]


def _orch(tmp_path: Path):
    from tests.support.orchestrator_sandbox import _orch as sandbox

    orch = sandbox(tmp_path)
    orch.include_docs = True
    orch._build_project_hypergraph(_GOOD, {"entrypoint": _ENTRY, "planned_chapters": _CHAPTERS, "metrics": ["f1"]}, [])
    (orch.workspace_dir / "thesis.md").write_text(_THESIS, encoding="utf-8")
    orch.blueprint_path.write_text(json.dumps({"planned_chapters": _CHAPTERS}), encoding="utf-8")
    return orch


def test_the_rendered_latex_marks_every_numbered_section_and_escaping_leaves_the_marks_alone():
    body = "Wstęp 50% x\n### 3.1 Cel pracy\nTekst_a\n#### Szczegół\n### 3.2. Metoda\nb"
    tex = _section_marks(_escape_latex_prose(_body_headings(body, THESIS_LEVELS)))
    assert "%% adk:3.1\n\\section{Cel pracy}" in tex and "%% adk:3.2\n\\section{Metoda}" in tex
    assert "50\\%" in tex and "adk:3.1.1" not in tex  # a deeper heading is no section of the plan


def test_the_parts_of_a_marked_latex_and_what_the_author_changed():
    parts = split_marked(_TEX)
    assert set(parts) == {PREAMBLE, "3", "3.1", "3.2", BACK_MATTER}
    assert "Algorytm działa" in parts["3.2"] and "bibliography" in parts[BACK_MATTER]

    edited = _TEX.replace("w czasie 0.91 s.", "w czasie liniowym, 0.91 s.").replace("\\documentclass{report}", "\\documentclass[12pt]{report}")
    edits, notes = changed_parts(_TEX, edited)
    assert list(edits) == ["3.2"] and "+Algorytm działa w czasie liniowym" in edits["3.2"]
    assert len(notes) == 1 and "preambułę" in notes[0]

    # A whitespace change is no change; a mark the author removed is a note, never a guess.
    edits, notes = changed_parts(_TEX, _TEX.replace("%% adk:3.1\n", "").replace("Wstęp rozdziału.", "Wstęp   rozdziału."))
    assert list(edits) == ["3"]  # section 3.1 joined the chapter's opening
    assert any("adk:3.1" in n for n in notes)


def test_an_imported_zip_gives_its_thesis_tex_and_bibliography(tmp_path: Path):
    path = tmp_path / "praca.zip"
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("praca/thesis.tex", _TEX)
        z.writestr("praca/references.bib", "@article{a, title={A}}")
        z.writestr("praca/ThesisPLodz.cls", "%")
    assert read_import(path) == (_TEX, "@article{a, title={A}}")
    (tmp_path / "x.tex").write_text(_TEX, encoding="utf-8")
    assert read_import(tmp_path / "x.tex") == (_TEX, None)


def test_a_latex_error_names_its_section_from_the_marks(tmp_path: Path):
    (tmp_path / "thesis.tex").write_text(_TEX, encoding="utf-8")
    line = _TEX.splitlines().index("Algorytm działa w czasie 0.91 s.") + 1
    assert pdf_error_section(f"error: thesis.tex:{line}: No shape named heap", tmp_path) == "3.2"
    assert pdf_error_section("error: thesis.tex:5: Undefined", tmp_path) == ""  # the chapter's opening: no section
    assert pdf_error_section("no line", tmp_path) == ""


def test_the_sections_at_fault_hold_the_pointer_or_carry_the_section():
    from adk.tools.verification.findings import PDF, Finding

    assert sections_at_fault(_THESIS, "3", 2, [f"{_F1}: 0.8 -> 0.95"]) == [2]
    assert sections_at_fault(_THESIS, "3", 2, [Finding("LaTeX", kind=PDF, section="3.1")]) == [1]
    assert sections_at_fault(_THESIS, "3", 2, ["something without a place"]) == []


def test_a_chapter_sent_back_for_a_changed_value_revises_only_the_section_citing_it(tmp_path: Path):
    orch = _orch(tmp_path)
    task = {"task_id": "T9", "target_node": "thesis.md", "description": "Chapter 3: the method.", "status": "DONE"}
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[task])
    orch._send_chapter_back("thesis.md#ch3", "CITED_VALUES_CHANGED", [f"{_F1}: 0.8 -> 0.95"])
    assert orch._requeue_stale_chapters(state) == ["T9"]
    assert task["status"] == "TODO" and task["revise_sections"] == [2]



def test_a_chapter_sent_back_is_requeued_from_h_after_a_resume(tmp_path: Path):
    """§LXVI H3: why a chapter went back lived only in the orchestrator's memory; a resumed run had it `stale` and no
    task. Now it is in the chapter's history in H, taken once; a verification of the chapter settles a broken pointer."""
    orch = _orch(tmp_path)
    orch._send_chapter_back("thesis.md#ch3", "CITED_VALUES_CHANGED", [f"{_F1}: 0.8 -> 0.95"])
    orch.hypergraph = None  # a new process: H read from disk, nothing in memory
    assert orch._chapters_to_send_back()
    task = {"task_id": "T9", "target_node": "thesis.md", "description": "Chapter 3: the method.", "status": "DONE"}
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[task])
    assert orch._requeue_stale_chapters(state) == ["T9"] and task["revise_sections"] == [2]
    assert "0.8 -> 0.95" in task["description"] and not orch._chapters_to_send_back()
    task["status"] = "DONE"
    assert orch._requeue_stale_chapters(state) == []  # taken once

    orch._send_chapter_back("thesis.md#ch1", "POINTER_BROKEN", ["\\ref_ast{src/x.py:Y}: not found"])
    orch._set_vertex_state("thesis.md#ch1", "verified")
    assert not orch._chapters_to_send_back()

def test_the_builder_revises_only_the_sections_a_requeued_task_names(tmp_path: Path):
    orch = _orch(tmp_path)
    calls: list[str] = []
    orch._answer_and_write = lambda _md, payload, *_a, **_k: calls.append(payload["task"]["description"]) or {"status": "ok"}
    orch._section_written = lambda *_a: None
    task = {"task_id": "T9", "target_node": "thesis.md#ch3", "assigned_agent": "seed_writer", "description": "Chapter 3.", "revise_sections": [2]}
    orch._execute_builder_step(task, "LRM")
    assert len(calls) == 1 and "ONLY section 3.2" in calls[0]


def _pause(tmp_path: Path, answer: str, dropped: str | None):
    orch = _orch(tmp_path)

    def latex(_ws: Path) -> Path:
        path = orch.workspace_dir / "thesis.tex"
        path.write_text(_TEX, encoding="utf-8")
        return path

    orch._thesis_latex = latex
    (orch.state_dir / PAUSE_FILE).write_text("{}", encoding="utf-8")
    asked: list[str] = []

    def human(question: str, _options: list[str]) -> str:
        asked.append(question)
        if dropped is not None:
            (orch.state_dir / IMPORT_DIR).mkdir(exist_ok=True)
            (orch.state_dir / IMPORT_DIR / "thesis.tex").write_text(dropped, encoding="utf-8")
        return answer

    set_human_handler(human)
    try:
        state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
        sent = orch._pause_if_requested(state)
    finally:
        set_human_handler(None)
    return orch, state, sent, asked


def test_continue_without_notes_resumes_with_no_work_and_the_export_was_ready(tmp_path: Path):
    orch, state, sent, asked = _pause(tmp_path, texts.PAUSE_CONTINUE, dropped=_TEX.replace("0.91 s", "1 s"))
    assert asked == [texts.PAUSE_QUESTION] and sent is False and state.tasks == []
    assert not (orch.state_dir / PAUSE_FILE).exists() and not (orch.state_dir / IMPORT_DIR).exists()
    with zipfile.ZipFile(orch.state_dir / EXPORT_DIR / EXPORT_ZIP) as z:
        assert {"thesis.tex", "README.txt"} <= set(z.namelist()) and "XeLaTeX" in z.read("README.txt").decode("utf-8") and "%% adk:3.2" in z.read("thesis.tex").decode("utf-8")


def test_the_authors_edit_and_note_become_author_tasks_on_their_sections(tmp_path: Path):
    edited = _TEX.replace("w czasie 0.91 s.", "w czasie liniowym, 0.91 s.")
    orch, state, sent, _ = _pause(tmp_path, "Wstęp jest za krótki.", dropped=edited)
    assert sent is True
    edit = next(t for t in state.tasks if t["target_node"] == "thesis.md#ch3")
    assert edit["by_author"] and edit["revise_sections"] == [2] and edit["task_id"].startswith("P1_")
    assert "liniowym" in edit["description"]
    note = next(t for t in state.tasks if t["target_node"] == "thesis.md#ch1")  # the mock triage places it in ch1
    assert note["by_author"] and "Wstęp jest za krótki." in note["description"]
    h = orch._project_h()
    assert any(e["task_id"] == edit["task_id"] for e in h.vertices["thesis.md#ch3.2"].history)
    assert not h.vertices["thesis.md#ch3.1"].history


def test_the_direction_question_shows_the_paper_each_direction_builds_on_as_a_link():
    papers = [{"key": "a2024", "title": "Fast A*", "year": 2024, "url": "https://arxiv.org/abs/1"}]
    directions = [{"title": "Kierunek A", "builds_on": "a2024", "gap": "luka", "proposal": "p", "hypothesis": "h", "metric": "m"},
                  {"title": "Własny", "builds_on": "none: nowy problem"}]
    text = directions_summary(directions, [{"key": "a2024", "approach": "heurystyka"}], papers)
    assert "### Kierunek A" in text and "[Fast A* (2024)](https://arxiv.org/abs/1)" in text
    assert "brak pracy bazowej (nowy problem)" in text and "— heurystyka" in text


def test_a_finished_run_resumed_with_the_authors_latex_and_notes_gets_their_tasks(tmp_path: Path):
    """9.12: „biorę pracę i mówię: nie ma liczby remisów” — a run that had ended takes the author's edits and notes in
    as it resumes (`main.py --author-feedback`), by the same routes as a pause."""
    orch = _orch(tmp_path)
    folder = tmp_path / "feedback"
    folder.mkdir()
    (folder / "exported.tex").write_text(_TEX, encoding="utf-8")
    (folder / "import.tex").write_text(_TEX.replace("0.91 s.", "0.91 s, a remisy liczymy osobno."), encoding="utf-8")
    (folder / "notes.json").write_text(json.dumps(["Brakuje liczby remisów."]), encoding="utf-8")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    assert orch._take_feedback_folder(state, folder) is True
    assert {t["target_node"] for t in state.tasks} == {"thesis.md#ch3", "thesis.md#ch1"}
    assert all(t["by_author"] for t in state.tasks)


def test_an_older_latex_without_marks_is_one_note_with_the_whole_change(tmp_path: Path):
    orch = _orch(tmp_path)
    folder = tmp_path / "feedback"
    folder.mkdir()
    plain = _TEX.replace("%% adk:3.2\n", "").replace("%% adk:3.1\n", "").replace("%% adk:3\n", "")
    (folder / "exported.tex").write_text(plain, encoding="utf-8")
    (folder / "import.tex").write_text(plain.replace("0.91 s", "1 s"), encoding="utf-8")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    orch._take_feedback_folder(state, folder)
    [task] = state.tasks
    assert "+Algorytm działa w czasie 1 s." in task["description"]
