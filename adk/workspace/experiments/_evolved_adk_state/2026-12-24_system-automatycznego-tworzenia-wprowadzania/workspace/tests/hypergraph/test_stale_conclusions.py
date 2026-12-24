"""A chapter is written again when a value it cites changes after it was verified (D, audit of 7.12): 02 of 2026-11-28
kept 'the proposed method wins' after its F1 had fallen to 0.0, and 02 of 6.12 explained an AUC of 0.047 that had
become 0.95 — the ordering of the methods, the old fingerprint, had not changed. A chapter citing nothing that changed
stays verified."""

from __future__ import annotations

import json
from pathlib import Path

from adk.hypergraph import load
from adk.orchestration.common import _RunState
from tests.support.sample_research_project import _ENTRY, _GOOD

_CHAPTERS = [{"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction"}, {"index": 4, "title": "Wyniki", "focus": "eksperyment", "role": "experiments"}]
_F1 = "\\ref_csv{results.csv:proposed+f1:value}"
_THESIS = f"## Rozdział 1: Wstęp\nCel pracy.\n\n## Rozdział 4: Wyniki\nF1 metody wynosi {_F1}.\n"


def _orch(tmp_path: Path):
    from tests.support.orchestrator_sandbox import _orch as sandbox

    orch = sandbox(tmp_path)
    orch.include_docs = True
    orch._build_project_hypergraph(_GOOD, {"entrypoint": _ENTRY, "planned_chapters": _CHAPTERS, "metrics": ["f1"]}, [])
    (orch.workspace_dir / "thesis.md").write_text(_THESIS, encoding="utf-8")
    return orch


def _results(orch, proposed: float, baseline: float) -> None:
    rows = f"method,metric,value,std_dev,n_runs\nbaseline,f1,{baseline},0.01,3\nproposed,f1,{proposed},0.01,3\n"
    (orch.workspace_dir / "results.csv").write_text(rows, encoding="utf-8")
    orch._record_data_produced()


def _cited(orch, vertex: str) -> dict:
    return json.loads(load(orch.hypergraph_path).edges[f"N:{vertex}"].fingerprint)


def test_a_changed_value_sends_the_chapter_citing_it_back_and_nothing_else(tmp_path: Path):
    orch = _orch(tmp_path)
    _results(orch, proposed=0.8, baseline=0.5)
    task = {"task_id": "T9", "target_node": "thesis.md", "description": "Chapter 4: the results.", "status": "DONE"}
    intro = {"task_id": "T8", "target_node": "thesis.md", "description": "Chapter 1: the introduction.", "status": "DONE"}
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[intro, task])
    orch._set_vertex_state("thesis.md#ch1", "verified")
    orch._set_vertex_state("thesis.md#ch4", "verified")
    assert _cited(orch, "thesis.md#ch4") == {_F1: "0.8"}
    assert _cited(orch, "thesis.md#ch1") == {}  # cites nothing

    _results(orch, proposed=0.8, baseline=0.4)  # a value the chapter does not cite
    assert orch._project_h().vertices["thesis.md#ch4"].state == "verified"
    assert orch._requeue_stale_chapters(state) == []

    _results(orch, proposed=0.95, baseline=0.4)  # the same ordering, another value: the text may explain the old one
    h = orch._project_h()
    assert h.vertices["thesis.md#ch4"].state == "stale"
    assert h.vertices["thesis.md#ch1"].state == "verified"
    assert orch._requeue_stale_chapters(state) == ["T9"]
    assert task["status"] == "TODO" and intro["status"] == "DONE"
    assert task["description"].startswith("Chapter 4: the results.")
    assert f"{_F1}: 0.8 -> 0.95" in task["description"]
    assert orch._task_vertex(task) == "thesis.md#ch4"
    assert orch._requeue_stale_chapters(state) == []  # once per change

    orch._set_vertex_state("thesis.md#ch4", "verified")  # rewritten: now against the new value
    assert _cited(orch, "thesis.md#ch4") == {_F1: "0.95"}


def test_a_chapter_verified_before_the_experiment_ran_is_checked_against_its_first_results(tmp_path: Path):
    """§LI (03 of 30.11): chapters verified before the run were never checked against its results."""
    orch = _orch(tmp_path)
    orch._set_vertex_state("thesis.md#ch4", "verified")
    assert _cited(orch, "thesis.md#ch4") == {_F1: None}
    _results(orch, proposed=0.8, baseline=0.5)
    assert orch._project_h().vertices["thesis.md#ch4"].state == "stale"


def test_a_stale_chapter_whose_writer_named_no_chapter_gets_a_new_task(tmp_path: Path):
    orch = _orch(tmp_path)
    _results(orch, proposed=0.8, baseline=0.5)
    orch._set_vertex_state("thesis.md#ch4", "verified")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[{"task_id": "Q1", "target_node": "thesis.md", "description": "fix the review findings", "status": "DONE"}])
    _results(orch, proposed=0.0, baseline=0.5)
    [new_id] = orch._requeue_stale_chapters(state)
    new = state.tasks[-1]
    assert new["task_id"] == new_id and new["status"] == "TODO" and new["assigned_agent"] == "seed_writer"
    assert orch._task_vertex(new) == "thesis.md#ch4"


def test_a_stale_chapter_is_written_before_the_run_stops(tmp_path: Path):
    """02 of 1.12: the run stopped one second after the chapters went stale (§LIII S6)."""
    orch = _orch(tmp_path)
    _results(orch, proposed=0.0, baseline=0.0)
    task = {"task_id": "T9", "target_node": "thesis.md", "description": "Chapter 4: the results.", "status": "DONE"}
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[task])
    orch._set_vertex_state("thesis.md#ch4", "verified")
    _results(orch, proposed=0.93, baseline=0.98)
    assert orch._project_h().vertices["thesis.md#ch4"].state == "stale"

    # Re-planning is spent: the stale chapter goes back to its writer first, the stop comes after it.
    stops: list[list[str]] = []
    orch._failed_vertices = lambda: ["model.py"]
    orch._redesign_due = lambda *_a: False
    orch._replan_exhausted = lambda _state, failed: stops.append(failed) or {"status": "COMPLETED_WITH_GAPS"}
    orch.__dict__["_replan_progress"] = [3, 3, 3, 3]
    assert "stop" not in orch._replan_failed(state) and task["status"] == "TODO" and stops == []
    assert "stop" in orch._replan_failed(state) and stops == [["model.py"]]


def test_a_fingerprint_of_the_old_kind_is_no_reason_to_rewrite(tmp_path: Path):
    """A run resumed from before 7.12 has `f1: proposed > baseline` in its N edges: nothing to compare values with."""
    from adk.hypergraph import save

    orch = _orch(tmp_path)
    orch._set_vertex_state("thesis.md#ch4", "verified")
    h = orch._project_h()
    h.edges["N:thesis.md#ch4"].fingerprint = "f1: proposed > baseline"
    save(h, orch.hypergraph_path)
    _results(orch, proposed=0.8, baseline=0.5)
    assert orch._project_h().vertices["thesis.md#ch4"].state == "verified"


def test_a_chapter_still_stale_at_the_end_is_listed_among_the_gaps(tmp_path: Path):
    orch = _orch(tmp_path)
    orch._set_vertex_state("thesis.md#ch4", "stale")
    closing = orch._finalize_with_gaps({}, {})
    assert any(g["kind"] == "rozdział" and "Rozdział 4" in g["detail"] and "wcześniejsze wyniki" in g["detail"] for g in closing["gaps"])
