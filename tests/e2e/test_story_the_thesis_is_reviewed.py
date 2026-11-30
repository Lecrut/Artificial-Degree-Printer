"""The final review (§XLI.5 C): after the defense passed, a reviewer reads the whole thesis with its values; its
findings send a chapter back to the writer or the method back to the planner, and the loop ends when it accepts,
when a round changes nothing, or after its rounds."""

from __future__ import annotations

import json
from pathlib import Path

from adk.orchestration.verification.thesis_review import MAX_REVIEW_ROUNDS, review_findings
from adk.orchestrator import NeuroSymbolicOrchestrator


def _events(orch, seen: int) -> list[dict]:
    return [json.loads(line) for line in orch.logger.events_path.read_text(encoding="utf-8").splitlines()[seen:]]


def test_a_finding_sends_the_chapter_back_and_the_rewritten_thesis_is_read_again(tmp_path: Path) -> None:
    from adk.mocks import install_simulated_agents
    from tests.support.adk_sandbox import _clone_adk_env

    install_simulated_agents(flaws={"reviewer_sends_back"})
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0
    result = orch.run("Zbuduj moduł walidacji parametrów")

    events = _events(orch, seen)
    reviews = [e for e in events if e["event"] == "THESIS_REVIEWED"]
    assert result["status"] == "COMPLETED"
    assert [r["accepted"] for r in reviews] == [False, True]  # sent back once, then accepted
    review_tasks = [t for t in result["tasks"] if str(t.get("task_id", "")).startswith("V1_")]
    assert review_tasks and review_tasks[0]["assigned_agent"] == "seed_writer" and review_tasks[0]["status"] == "DONE"


def test_a_finding_about_the_method_fails_its_module_for_the_replan(tmp_path: Path) -> None:
    from adk.hypergraph.schedule import FAILED
    from adk.orchestration.common import _RunState
    from tests.support.failed_vertex_project import _planned

    orch, h = _planned(tmp_path)
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    finding = {"type": "change_method", "where": "core.py", "problem": "The baseline is random play.", "fix": "Reproduce the method of the cited paper."}
    orch._send_back(state, [finding], 1)
    vertex = orch._project_h().vertices["core.py"]
    assert vertex.state == FAILED and "FINAL_REVIEW [change_method]" in str(vertex.history[-1])
    assert state.tasks == []  # no writer task: the re-plan takes the module


def test_a_long_thesis_is_read_in_parts_and_a_late_reading_does_not_change_the_method(tmp_path: Path, monkeypatch) -> None:
    from adk.orchestration.common import _RunState
    from adk.orchestration.verification import thesis_review
    from tests.support.failed_vertex_project import _planned

    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nTekst.\n\n## Rozdział 2: Wyniki\nTekst.\n", encoding="utf-8")
    monkeypatch.setattr(thesis_review, "REVIEW_PAYLOAD_CHARS", 10)  # anything is "too long"
    seen: list[dict] = []
    method = {"type": "change_method", "where": "core.py", "problem": "p", "fix": "f"}

    def reviewer(_prompt, payload, *_a, **_k):
        seen.append(payload)
        return {"status": "ok", "output": {"verdict": "REVISE", "findings": [method]}}

    orch._call_agent = reviewer
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    orch._review_rounds = thesis_review.METHOD_CHANGE_ROUNDS  # a late reading
    assert orch._review_thesis(state) is False  # the only finding was a change of the method: dropped, nothing sent back
    assert [p.get("part", "") for p in seen] == ["chapter 1", "chapter 2", "whole thesis, each chapter condensed to its opening and close"]
    assert all(p["can_change_method"] is False and isinstance(p.get("current_year"), int) for p in seen)


def test_the_red_team_is_heard_its_finding_sends_the_chapter_back(tmp_path: Path) -> None:
    """02 of 28.11: the red team said five times that the proposed method scores 0 while the thesis calls it better;
    as a warning nobody acted on it (§XLII.3.7). Its finding now joins the review round, even when the reviewer accepts."""
    from adk.orchestration.common import _RunState
    from tests.support.failed_vertex_project import _planned

    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nMetoda jest lepsza.\n", encoding="utf-8")
    redteam_answer = {"verdict": "REVISE", "findings": [
        {"type": "edit_section", "where": "thesis.md#ch1", "problem": "Claims superiority; the method scores 0.", "fix": "Report the zeros and their cause."},
        {"type": "edit_section", "where": "thesis.md#ch9", "problem": "p", "fix": "f"},  # no such chapter: dropped
    ]}
    orch._redteam_findings = orch._usable_redteam_findings(redteam_answer)
    assert [f["where"] for f in orch._redteam_findings] == ["thesis.md#ch1"]
    orch._call_agent = lambda *_a, **_k: {"status": "ok", "output": {"verdict": "ACCEPT", "findings": []}}
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    assert orch._review_thesis(state) is True
    [task] = state.tasks
    assert task["target_node"] == "thesis.md#ch1" and task["assigned_agent"] == "seed_writer" and "scores 0" in task["description"]
    assert orch._redteam_findings == []  # heard once


def test_a_finding_is_usable_only_with_a_place_a_problem_and_a_fix():
    output = {"verdict": "REVISE", "findings": [
        {"type": "edit_section", "where": "chapter 3", "problem": "p", "fix": "f"},
        {"type": "edit_section", "where": "thesis.md#ch9", "problem": "p", "fix": "f"},  # no such chapter
        {"type": "change_method", "where": "baseline.py", "problem": "p", "fix": "f"},
        {"type": "new_experiment", "where": "", "problem": "p", "fix": "f"},  # the experiment as a whole
        {"type": "edit_section", "where": "thesis.md#ch3", "problem": "p"},  # no fix
        {"type": "praise", "where": "thesis.md#ch3", "problem": "p", "fix": "f"},
    ]}
    accepted, findings = review_findings(output, {1, 2, 3}, {"baseline.py"})
    assert not accepted and [(f["type"], f["where"]) for f in findings] == [
        ("edit_section", "thesis.md#ch3"), ("change_method", "baseline.py"), ("new_experiment", ""),
    ]
    assert MAX_REVIEW_ROUNDS == 5
