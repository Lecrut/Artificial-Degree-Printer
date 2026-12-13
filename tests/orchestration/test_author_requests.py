"""The author's review carried out request by request (13.12): one task each, first in the queue, run once more when it
fails; a new title done by the harness; the viewer's rendered passage found in thesis.md. On the real review of 02
(`tests/support/author_review_02.py`), which the run of 13.12 lost."""

from __future__ import annotations

import json
from pathlib import Path

from adk.orchestration.common import _RunState
from adk.orchestration.run.author_requests import RETRY_SUFFIX, clean_title, heading_rename, source_passage
from tests.support import author_review_02 as review
from tests.support.sample_research_project import _ENTRY, _GOOD


def _orch(tmp_path: Path):
    from tests.support.orchestrator_sandbox import _orch as sandbox

    orch = sandbox(tmp_path)
    orch.include_docs = True
    orch._build_project_hypergraph(_GOOD, {"entrypoint": _ENTRY, "planned_chapters": review.CHAPTERS, "metrics": ["f1"]}, [])
    (orch.workspace_dir / "thesis.md").write_text(review.THESIS, encoding="utf-8")
    orch.blueprint_path.write_text(json.dumps({"planned_chapters": review.CHAPTERS}), encoding="utf-8")
    return orch


def _take_review(tmp_path: Path, queued: list[dict] | None = None):
    orch = _orch(tmp_path)
    folder = tmp_path / "feedback"
    folder.mkdir()
    (folder / "comments.json").write_text(json.dumps(review.REVIEW), encoding="utf-8")
    (folder / "notes.json").write_text(json.dumps(review.NOTES), encoding="utf-8")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=list(queued or []))
    assert orch._take_feedback_folder(state, folder) is True
    return orch, state


def test_each_request_of_the_author_is_its_own_task_and_goes_first(tmp_path: Path):
    waiting = {"task_id": "R3_1", "target_node": "thesis.md#ch2", "assigned_agent": "seed_writer", "status": "TODO"}
    done = {"task_id": "T1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "status": "DONE"}
    _orch_, state = _take_review(tmp_path, [done, waiting])
    ids = [t["task_id"] for t in state.tasks]
    authors = [t for t in state.tasks if t.get("by_author")]
    # Three changes, C1, the rest of C2, C3 and the note: seven requests, seven tasks, all before the run's own R3_1.
    assert len(authors) == 7 and ids[0] == "T1" and ids[-1] == "R3_1"
    marks = ["[Z1]", "[Z2]", "[Z3]", "wskazywane", "lanie wodu", "po prostu w pracy", "całościowo"]
    for mark in marks:
        assert sum(mark in t["description"] for t in authors) == 1, mark  # each request in one task, none twice
    assert all(sum(m in t["description"] for m in marks) == 1 for t in authors)  # and no task with two


def test_a_new_title_the_author_asks_for_is_made_by_the_harness_in_the_plan_h_and_the_text(tmp_path: Path):
    orch, state = _take_review(tmp_path)
    text = (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    assert "### 1.4 Metodologia\n" in text and "Układ pracy" not in text
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    assert blueprint["planned_chapters"][0]["sections"][3]["title"] == "Metodologia"
    h = orch._project_h()
    assert h.vertices["thesis.md#ch1.4"].description.startswith("Metodologia")
    assert h.edges["N:thesis.md#ch1"].spec["sections"][3]["title"] == "Metodologia"
    # The rest of C2 is still the writer's: drop „w rozdziale trzecim”, cut the padding.
    rest = next(t for t in state.tasks if "lanie wodu" in t["description"])
    assert rest["target_node"] == "thesis.md#ch1" and rest["revise_sections"] == [4]


def test_the_rendered_passage_of_a_change_is_given_as_thesis_md_has_it(tmp_path: Path):
    _orch_, state = _take_review(tmp_path)
    z2 = next(t for t in state.tasks if "[Z2]" in t["description"])
    [change] = z2["author_changes"]
    assert change["passage"] == "(*Random Subspace Ensemble*)" and z2["revise_sections"] == [2]
    z3 = next(t for t in state.tasks if "[Z3]" in t["description"])
    assert z3["author_changes"][0]["passage"] == "(*ensembles*)"


def test_a_failed_author_task_runs_once_more_first_then_is_reported_not_applied(tmp_path: Path):
    orch, state = _take_review(tmp_path, [{"task_id": "R3_1", "target_node": "thesis.md#ch2", "status": "TODO"}])
    first = state.tasks[0]
    first["status"] = "FAILED"
    orch._author_task_failed(state, first, {"issues": ["edit 1: 'find' 'x' is not in thesis.md"]})
    again = next(t for t in state.tasks if t["status"] == "TODO")
    assert again["task_id"] == first["task_id"] + RETRY_SUFFIX and again["by_author"] and again["author_retry"] == 1
    assert "failed once" in again["description"] and "'find' 'x' is not in thesis.md" in again["description"]
    assert again["author_changes"] == first.get("author_changes")
    again["status"] = "FAILED"
    orch._author_task_failed(state, again, {"issues": ["still"]})
    assert sum(t["task_id"].endswith(RETRY_SUFFIX) for t in state.tasks) == 1  # no third run
    assert any("nie została naniesiona" in n for n in orch._author_notes)  # the final review reads it


def test_a_review_task_of_the_run_is_not_retried_as_the_authors(tmp_path: Path):
    orch = _orch(tmp_path)
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    task = {"task_id": "V4_1", "target_node": "thesis.md#ch4", "status": "FAILED", "review_round": 4}
    state.tasks.append(task)
    orch._author_task_failed(state, task, {"issues": ["x"]})
    assert state.tasks == [task]


def test_source_passage_finds_the_markup_and_a_comment_is_widened_until_it_is_unique():
    thesis = review.THESIS
    # In its own section, despite the second `(*Random Subspace Ensemble*)` in 3.1.
    assert source_passage(thesis, "1.2", "(Random Subspace Ensemble)", widen=False) == "(*Random Subspace Ensemble*)"
    widened = source_passage(thesis, "1.2", "(Random Subspace Ensemble)")
    assert thesis.count(widened) == 1 and widened.startswith("Centralna teza") and "(*Random Subspace Ensemble*)" in widened
    assert source_passage(thesis, "4.1", "wizualizuje") == "wizualizuje"
    assert source_passage(thesis, "4.1", "nie ma tego") == "nie ma tego"  # not found: as given


def test_a_heading_change_is_a_rename_and_a_change_of_text_is_not():
    thesis = review.THESIS
    assert heading_rename({"section": "1.4", "passage": "1.4 Układ pracy", "replacement": "1.4 Metodologia"}, thesis) == "Metodologia"
    assert heading_rename({"section": "1", "passage": "Rozdział 1: Wprowadzenie", "replacement": "Rozdział 1: Wstęp"}, thesis) == "Wstęp"
    assert heading_rename({"section": "4.1", "passage": "wizualizuje", "replacement": "przedstawia"}, thesis) is None
    assert clean_title("### 2.3 Komitety") == "Komitety" and clean_title("Rozdział 4: Wyniki.") == "Wyniki"


def test_a_heading_changed_in_the_viewer_renames_without_a_writer_task(tmp_path: Path):
    orch = _orch(tmp_path)
    folder = tmp_path / "feedback"
    folder.mkdir()
    rename = {"section": "1.4", "passage": "1.4 Układ pracy", "replacement": "1.4 Metodologia", "source": "text"}
    (folder / "comments.json").write_text(json.dumps([rename]), encoding="utf-8")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    assert orch._take_feedback_folder(state, folder) is True and state.tasks == []
    assert "### 1.4 Metodologia" in (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")


def test_the_triage_is_told_which_module_runs_the_experiment_and_which_draws_the_figures(tmp_path: Path):
    """01 of 13.12: "the figures look strange" went to the writer of chapter 4; the triage had bare module names."""
    from adk.orchestration.run.pause import module_roles

    h = _orch(tmp_path)._project_h()
    entry = h.entry()
    plots = next(v for v, x in sorted(h.vertices.items()) if x.kind == "code")
    h.edges["R:run"].spec["plots"] = f"{plots}:plot"
    roles = module_roles(h, ["figures/f1.png"])
    assert set(roles) == {v for v, x in h.vertices.items() if x.kind in ("code", "entry")}
    assert roles[plots].startswith("Draws every figure") and "figures/f1.png" in roles[plots]
    assert roles[entry].startswith("Runs the experiment and writes results.csv")


def test_an_author_request_is_judged_by_what_it_adds_and_the_chapter_keeps_its_debt(tmp_path: Path):
    """01 of 13.12: 12 requests on chapters 3-4 failed on findings the chapter had before them (§LXXI)."""
    orch = _orch(tmp_path)
    own = {"task_id": "T4", "target_node": "thesis.md#ch1", "vertex": "thesis.md#ch1"}
    assert orch._settle_chapter_debt(own, "thesis.md#ch1", ["stara  usterka", "druga"], [], orch._project_h()) == ["stara  usterka", "druga"]
    assert orch._project_h().vertices["thesis.md#ch1"].debt == ["stara usterka", "druga"]

    request = {"task_id": "P1", "target_node": "thesis.md#ch1", "vertex": "thesis.md#ch1", "by_author": True}
    warnings: list[str] = []
    assert orch._settle_chapter_debt(request, "thesis.md#ch1", ["stara usterka", "nowa"], warnings, orch._project_h()) == ["nowa"]
    assert warnings == ["stara usterka"]
    assert orch._project_h().vertices["thesis.md#ch1"].debt == ["stara usterka"]  # "druga" was fixed on the way

    orch._on_task_result(request, True)
    assert orch._project_h().vertices["thesis.md#ch1"].state != "verified"  # the debt still stands
    orch._settle_chapter_debt(own, "thesis.md#ch1", [], [], orch._project_h())
    orch._on_task_result(request, True)
    assert orch._project_h().vertices["thesis.md#ch1"].state == "verified"


def test_the_request_critic_judges_a_revision_of_the_authors_request(tmp_path: Path):
    from adk.mocks import install_simulated_agents

    orch = _orch(tmp_path)
    task = {"task_id": "P2", "target_node": "thesis.md#ch1", "by_author": True, "revise_sections": [2],
            "description": "Autor: „dodaj przykład”"}
    install_simulated_agents(flaws={"author_request_unmet"})
    unmet = orch._author_request_unmet(task)
    assert len(unmet) == 1 and unmet[0].startswith("AUTHOR_REQUEST_UNMET") and "bez zmian" in unmet[0]
    assert orch._author_request_unmet(task) == []  # the flaw is made once
    # The author's own words are checked at the write; a task of the harness is not the author's.
    assert orch._author_request_unmet({**task, "author_changes": [{"section": "1.2"}]}) == []
    assert orch._author_request_unmet({**task, "by_author": False}) == []
