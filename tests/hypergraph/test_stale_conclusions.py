"""A results chapter is written again when new results change a conclusion it was written against (which method is
higher on a metric, or that they are within the spread); new values alone leave it verified (02 of 2026-11-28: the
text kept 'the proposed method wins' after its F1 had fallen to 0.0)."""

from __future__ import annotations

from pathlib import Path

from adk.hypergraph import load
from adk.orchestration.common import _RunState
from tests.support.sample_research_project import _ENTRY, _GOOD

_CHAPTERS = [{"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction"}, {"index": 4, "title": "Wyniki", "focus": "eksperyment", "role": "experiments"}]


def _orch(tmp_path: Path):
    from tests.support.orchestrator_sandbox import _orch as sandbox

    orch = sandbox(tmp_path)
    orch.include_docs = True
    orch._build_project_hypergraph(_GOOD, {"entrypoint": _ENTRY, "planned_chapters": _CHAPTERS, "metrics": ["f1"]}, [])
    return orch


def _results(orch, proposed: float, baseline: float) -> None:
    rows = f"method,metric,value,std_dev,n_runs\nbaseline,f1,{baseline},0.01,3\nproposed,f1,{proposed},0.01,3\n"
    (orch.workspace_dir / "results.csv").write_text(rows, encoding="utf-8")
    orch._record_data_produced()


def test_a_changed_conclusion_sends_the_results_chapter_back_and_new_values_do_not(tmp_path: Path):
    orch = _orch(tmp_path)
    _results(orch, proposed=0.8, baseline=0.5)
    task = {"task_id": "T9", "target_node": "thesis.md", "description": "Chapter 4: the results.", "status": "DONE"}
    intro = {"task_id": "T8", "target_node": "thesis.md", "description": "Chapter 1: the introduction.", "status": "DONE"}
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[intro, task])
    orch._set_vertex_state("thesis.md#ch1", "verified")
    orch._set_vertex_state("thesis.md#ch4", "verified")
    assert load(orch.hypergraph_path).edges["N:thesis.md#ch4"].fingerprint == "f1: proposed > baseline"
    assert load(orch.hypergraph_path).edges["N:thesis.md#ch1"].fingerprint is None  # cites no results

    _results(orch, proposed=0.9, baseline=0.4)  # other values, the same conclusion
    assert orch._project_h().vertices["thesis.md#ch4"].state == "verified"
    assert orch._requeue_stale_chapters(state) == []

    _results(orch, proposed=0.0, baseline=0.5)  # the conclusion flips
    h = orch._project_h()
    assert h.vertices["thesis.md#ch4"].state == "stale"
    assert h.vertices["thesis.md#ch1"].state == "verified"
    assert orch._requeue_stale_chapters(state) == ["T9"]
    assert task["status"] == "TODO" and intro["status"] == "DONE"
    assert task["description"].startswith("Chapter 4: the results.")
    assert "f1: proposed > baseline" in task["description"] and "f1: baseline > proposed" in task["description"]
    assert orch._task_vertex(task) == "thesis.md#ch4"
    assert orch._requeue_stale_chapters(state) == []  # once per change

    orch._set_vertex_state("thesis.md#ch4", "verified")  # rewritten: now against the new conclusion
    assert load(orch.hypergraph_path).edges["N:thesis.md#ch4"].fingerprint == "f1: baseline > proposed"


def test_a_difference_within_the_spread_is_one_conclusion_whichever_side_is_higher(tmp_path: Path):
    orch = _orch(tmp_path)
    _results(orch, proposed=0.505, baseline=0.5)
    orch._set_vertex_state("thesis.md#ch4", "verified")
    assert load(orch.hypergraph_path).edges["N:thesis.md#ch4"].fingerprint == "f1: baseline ≈ proposed"
    _results(orch, proposed=0.5, baseline=0.505)
    assert orch._project_h().vertices["thesis.md#ch4"].state == "verified"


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


def test_equal_zeros_are_no_winner_and_a_stale_chapter_is_written_before_the_run_stops(tmp_path: Path):
    """02 of 1.12: 0.0 ± 0 for both methods read as `proposed > baseline`, so the real results (0.93 against 0.98) did
    not change the conclusion until late, and the run stopped one second after the chapters went stale (§LIII S4, S6)."""
    orch = _orch(tmp_path)
    rows = "method,metric,value,std_dev,n_runs\nbaseline,f1,{b},0.0,3\nproposed,f1,{p},0.0,3\n"
    (orch.workspace_dir / "results.csv").write_text(rows.format(b=0.0, p=0.0), encoding="utf-8")
    orch._record_data_produced()
    task = {"task_id": "T9", "target_node": "thesis.md", "description": "Chapter 4: the results.", "status": "DONE"}
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[task])
    orch._set_vertex_state("thesis.md#ch4", "verified")
    assert load(orch.hypergraph_path).edges["N:thesis.md#ch4"].fingerprint == "f1: baseline ≈ proposed"

    (orch.workspace_dir / "results.csv").write_text(rows.format(b=0.98, p=0.93), encoding="utf-8")
    orch._record_data_produced()
    assert orch._project_h().vertices["thesis.md#ch4"].state == "stale"

    # Re-planning is spent: the stale chapter goes back to its writer first, the stop comes after it.
    stops: list[list[str]] = []
    orch._failed_vertices = lambda: ["model.py"]
    orch._redesign_due = lambda *_a: False
    orch._replan_exhausted = lambda _state, failed: stops.append(failed) or {"status": "COMPLETED_WITH_GAPS"}
    orch.__dict__["_replan_progress"] = [3, 3, 3, 3]
    assert "stop" not in orch._replan_failed(state) and task["status"] == "TODO" and stops == []
    assert "stop" in orch._replan_failed(state) and stops == [["model.py"]]


def test_a_chapter_still_stale_at_the_end_is_listed_among_the_gaps(tmp_path: Path):
    orch = _orch(tmp_path)
    orch._set_vertex_state("thesis.md#ch4", "stale")
    closing = orch._finalize_with_gaps({}, {})
    assert any(g["kind"] == "rozdział" and "Rozdział 4" in g["detail"] and "wcześniejsze wyniki" in g["detail"] for g in closing["gaps"])
