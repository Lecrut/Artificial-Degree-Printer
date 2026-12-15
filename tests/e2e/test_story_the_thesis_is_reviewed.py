"""The final review (§XLI.5 C): after the defense passed, a reviewer reads the whole thesis with its values; its
findings send a chapter back to the writer or the method back to the planner, and the loop ends when it accepts,
when a round changes nothing, or after its rounds."""

from __future__ import annotations

import json
from pathlib import Path

from adk.orchestration.verification.thesis_review import MAX_REVIEW_ROUNDS, review_findings
from adk.orchestrator import NeuroSymbolicOrchestrator


_NO_REDTEAM_FINDINGS = {"status": "ok", "output": {"findings": []}}  # the red team reads in every round (§LX)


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


def test_a_code_bug_fails_its_module_in_any_round_a_late_change_of_the_method_does_not(tmp_path: Path) -> None:
    """04 of 5.12 (§LVIII H4): FedAvg added whole weights as updates (loss 11.4 ± 1e-30); the reviewer called it a code
    bug, but as `edit_section` it reached the writer only, and the thesis explained the defect as the method's behaviour."""
    from adk.hypergraph.schedule import FAILED
    from adk.orchestration.verification import thesis_review

    bug = {"type": "code_bug", "where": "core.py", "problem": "Loss 11.4 with std 1e-30 in every run.", "fix": "Aggregate deltas, not weights."}
    late = {"type": "change_method", "where": "core.py", "problem": "p", "fix": "f"}
    _, [found] = review_findings({"findings": [bug]}, {1}, {"core.py"})
    assert found["blocking"] is True and found["where"] == "core.py"

    orch, state, _ = _reviewing(tmp_path, [[bug, late]])
    del orch._send_back  # the real routing
    orch._review_rounds = thesis_review.METHOD_CHANGE_ROUNDS  # a late reading
    assert orch._review_thesis(state) is True
    vertex = orch._project_h().vertices["core.py"]
    assert vertex.state == FAILED and "FINAL_REVIEW [code_bug]" in str(vertex.history[-1]) and "the method stays" in str(vertex.history[-1])
    assert not any("[change_method]" in str(h) for h in vertex.history) and state.tasks == []


def test_a_long_thesis_is_read_in_parts_and_a_late_reading_does_not_change_the_method(tmp_path: Path, monkeypatch) -> None:
    from adk.orchestration.common import _RunState
    from adk.orchestration.verification import thesis_review
    from tests.support.failed_vertex_project import _planned

    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nTekst.\n\n## Rozdział 2: Wyniki\nTekst.\n", encoding="utf-8")
    monkeypatch.setattr(thesis_review, "REVIEW_PAYLOAD_CHARS", 10)  # anything is "too long"
    seen: list[dict] = []
    method = {"type": "change_method", "where": "core.py", "problem": "p", "fix": "f"}

    def reviewer(prompt, payload, *_a, **_k):
        if "redteam" in str(prompt):
            return _NO_REDTEAM_FINDINGS
        seen.append(payload)
        return {"status": "ok", "output": {"verdict": "REVISE", "findings": [method]}}

    orch._call_agent = reviewer
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    orch._review_rounds = thesis_review.METHOD_CHANGE_ROUNDS  # a late reading
    assert orch._review_thesis(state) is False  # the only finding was a change of the method: dropped, nothing sent back
    assert [p.get("part", "") for p in seen] == ["chapter 1", "chapter 2", "whole thesis, each chapter condensed to its opening and close"]
    assert all(p["can_change_method"] is False and isinstance(p.get("current_year"), int) for p in seen)


def test_the_red_team_reads_a_long_thesis_one_chapter_at_a_time_beside_the_code(tmp_path: Path, monkeypatch) -> None:
    """02 of 6.12: the red team got 119-149k characters at once, over the 32k window, and read a cut prompt every round."""
    from adk.orchestration.common import _RunState
    from adk.orchestration.verification import thesis_review
    from tests.support.failed_vertex_project import _planned

    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nTekst.\n\n## Rozdział 2: Wyniki\nTekst.\n", encoding="utf-8")
    monkeypatch.setattr(thesis_review, "REVIEW_PAYLOAD_CHARS", 10)
    read: list[dict] = []

    def agent(prompt, payload, *_a, **_k):
        if "redteam" in str(prompt):
            read.append(payload)
        return {"status": "ok", "output": {"verdict": "ACCEPT", "findings": []}}

    orch._call_agent = agent
    orch._review_thesis(_RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[]))
    assert [p["part"] for p in read] == ["chapter 1", "chapter 2"]
    assert all("code_files" in p and list(p["compiled_docs"]) == ["thesis.md"] for p in read)
    assert read[1]["compiled_docs"]["thesis.md"].startswith("## Chapter 2\n")


def test_the_red_team_is_heard_its_finding_sends_the_chapter_back(tmp_path: Path) -> None:
    """02 of 28.11: the red team said five times that the proposed method scores 0 while the thesis calls it better;
    as a warning nobody acted on it (§XLII.3.7). It reads in the review round (§LX), and its finding sends the chapter
    back even when the reviewer accepts."""
    from adk.orchestration.common import _RunState
    from tests.support.failed_vertex_project import _planned

    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nMetoda jest lepsza.\n", encoding="utf-8")
    redteam_answer = {"verdict": "REVISE", "findings": [
        {"type": "edit_section", "where": "thesis.md#ch1", "problem": "Claims superiority; the method scores 0.", "fix": "Report the zeros and their cause.", "severity": "blocking", "blocking_kind": "contradicts_results"},
        {"type": "edit_section", "where": "thesis.md#ch9", "problem": "p", "fix": "f"},  # no such chapter: dropped
    ]}
    orch._call_agent = lambda prompt, *_a, **_k: {
        "status": "ok", "output": redteam_answer if "redteam" in str(prompt) else {"verdict": "ACCEPT", "findings": []},
    }
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    assert orch._review_thesis(state) is True
    [task] = state.tasks  # chapter 9 does not exist: dropped
    assert task["target_node"] == "thesis.md#ch1" and task["assigned_agent"] == "seed_writer" and "scores 0" in task["description"]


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


def test_only_blocking_findings_send_the_thesis_back_and_minor_ones_are_reported(tmp_path: Path) -> None:
    """F5 (§LVII.6): "fewer findings" is not "no defects" — the thesis is accepted when no blocking finding is left."""
    minor = {"type": "edit_section", "where": "thesis.md#ch1", "problem": "Could be clearer.", "fix": "f", "severity": "minor"}
    unnamed = {"type": "edit_section", "where": "thesis.md#ch1", "problem": "p", "fix": "f", "severity": "blocking"}  # no kind
    method = {"type": "change_method", "where": "core.py", "problem": "p", "fix": "f"}  # blocking by its nature
    language = {**_edit("„jedną z paradygmatów, w której”"), "blocking_kind": "language_error"}  # 12.12: wrong Polish goes back
    _, findings = review_findings({"findings": [minor, unnamed, _edit("a"), method, language]}, {1}, {"core.py"})
    assert [f["blocking"] for f in findings] == [False, False, True, True, True]

    orch, state, _ = _reviewing(tmp_path, [[minor]])
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0
    assert orch._review_thesis(state) is False and orch._review_open == []  # accepted, nothing left open
    assert [e["event"] for e in _events(orch, seen) if e["event"] == "THESIS_REVIEW_MINOR"] == ["THESIS_REVIEW_MINOR"]


def _reviewing(tmp_path: Path, answers: list[list[dict]], statuses: list[dict[str, str]] | None = None):
    """An orchestrator whose reviewer answers each round with the next list of findings; sends nothing back for real.
    The open findings it is given are `fixed` unless `statuses` (id → status) says otherwise."""
    from adk.orchestration.common import _RunState
    from tests.support.failed_vertex_project import _planned

    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nTekst.\n", encoding="utf-8")
    payloads: list[dict] = []

    def reviewer(prompt, payload, *_a, **_k):
        if "redteam" in str(prompt):
            return _NO_REDTEAM_FINDINGS
        payloads.append(payload)
        judged = [{"id": f["id"], "status": (statuses or {}).get(f["id"], "fixed")} for f in payload.get("open_findings") or []]
        found = [dict(f) for f in answers[min(len(payloads), len(answers)) - 1]]
        return {"status": "ok", "output": {"verdict": "REVISE", "findings": found, "open_findings_status": judged}}

    orch._call_agent = reviewer
    orch._send_back = lambda *_a, **_k: None
    return orch, _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[]), payloads


def _edit(problem: str) -> dict:
    return {"type": "edit_section", "where": "thesis.md#ch1", "problem": problem, "fix": "f", "severity": "blocking", "blocking_kind": "contradicts_results"}


def test_the_review_stops_when_two_rounds_leave_as_many_findings(tmp_path: Path) -> None:
    """02 of 4.12: 18, 16, 15, 18 findings — each round rewrote the chapters and found as much anew (§LVI P9)."""
    lit = {"type": "missing_literature", "where": "thesis.md#ch1", "problem": "p", "fix": "f", "severity": "blocking", "blocking_kind": "missing_element"}
    # different places each round, so the older rule (the same places as the round before) does not decide
    orch, state, _ = _reviewing(tmp_path, [[_edit("a"), _edit("b")], [lit], [_edit("d"), lit]])
    (orch.workspace_dir / "literature.json").write_text('[{"key": "smith2020", "title": "T"}]', encoding="utf-8")
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0

    assert [orch._review_thesis(state) for _ in range(3)] == [True, True, False]  # 2, 1, then 2 again: not fewer
    assert [e["counts"] for e in _events(orch, seen) if e["event"] == "THESIS_REVIEW_NO_PROGRESS"] == [[2, 1, 2]]


def test_the_reviewer_judges_its_open_findings_and_does_not_read_from_zero(tmp_path: Path) -> None:
    """02 of 9.12 (§LXVI.6): every round read the thesis from zero and found as much anew. Like the code auditor, the
    reviewer gets its open findings with ids and judges them first; one it does not judge stays open, one it closes is
    gone, and the red team is told what is already asked for."""
    redteam_saw: list[dict] = []
    orch, state, payloads = _reviewing(tmp_path, [[_edit("a"), _edit("b")], [], []], statuses={"R1": "still_open"})
    reviewer = orch._call_agent
    orch._call_agent = lambda prompt, payload, *a, **k: (redteam_saw.append(payload) or _NO_REDTEAM_FINDINGS) if "redteam" in str(prompt) else reviewer(prompt, payload, *a, **k)
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0

    assert orch._review_thesis(state) is True
    assert [f["id"] for f in orch._review_open] == ["R1", "R2"] and "open_findings" not in payloads[0]
    assert orch._review_thesis(state) is True  # R1 still open, R2 fixed, nothing new
    assert [f["id"] for f in payloads[1]["open_findings"]] == ["R1", "R2"] and redteam_saw[1]["already_raised"] == ["a"]  # R2 closed before it reads
    assert [(f["id"], f["problem"]) for f in orch._review_open] == [("R1", "a")]
    reviewed = [e for e in _events(orch, seen) if e["event"] == "THESIS_REVIEWED"]
    assert reviewed[1]["closed"] == ["R2"] and reviewed[1]["last_id"] == 2

    orch._call_agent = lambda prompt, *_a, **_k: _NO_REDTEAM_FINDINGS if "redteam" in str(prompt) else {
        "status": "ok", "output": {"verdict": "ACCEPT", "findings": []},  # no verdict on R1: it stays open
    }
    assert orch._review_thesis(state) is False and [f["id"] for f in orch._review_open] == ["R1"]


def test_a_method_finding_cut_as_too_late_is_settled_for_the_next_readings(tmp_path: Path) -> None:
    """§LVI P8: an ablation refused after round 2 came back as `edit_section` in every later round."""
    from adk.orchestration.verification import thesis_review

    late = {"type": "new_experiment", "where": "", "problem": "No ablation of the subspaces.", "fix": "Add one."}
    orch, state, payloads = _reviewing(tmp_path, [[late, _edit("a")], [_edit("b")]])
    orch._review_rounds = thesis_review.METHOD_CHANGE_ROUNDS

    orch._review_thesis(state)
    orch._review_thesis(state)

    assert "settled" not in payloads[0] and payloads[1]["settled"] == ["No ablation of the subspaces."]


def test_a_resumed_run_goes_on_with_the_rounds_and_the_settled_findings_of_the_review(tmp_path: Path) -> None:
    """02 of 6.12: the resumed run read from round 1 again, five readings in all and two more changes of the method."""
    from adk.orchestration.verification import thesis_review

    late = {"type": "new_experiment", "where": "", "problem": "No ablation of the subspaces.", "fix": "Add one."}
    orch, state, _ = _reviewing(tmp_path, [[late, _edit("a")], [_edit("b")]])
    orch.logger.events_path.parent.mkdir(parents=True, exist_ok=True)
    orch.logger.events_path.write_text("", encoding="utf-8")  # the history of this run only, as a resumed task has
    orch._review_rounds = thesis_review.METHOD_CHANGE_ROUNDS
    orch._review_thesis(state)
    for name in ("_review_rounds", "_review_counts", "_review_signature", "_review_settled", "_review_open"):
        delattr(orch, name)  # what a new process starts with

    orch._restore_review_state()

    assert orch._review_rounds == 1  # the one reading in the history (the round set by hand was not logged)
    assert orch._review_counts == [1] and orch._review_signature == ["R1"] and orch._review_last_id == 1
    assert orch._review_settled == ["No ablation of the subspaces."]


def test_without_papers_a_finding_asking_for_citations_is_dropped(tmp_path: Path) -> None:
    """§LVI P6: with an empty pool the reviewer asked five rounds in a row for citations the writer could not give."""
    literature = {"type": "missing_literature", "where": "thesis.md#ch1", "problem": "No citations.", "fix": "Cite."}
    orch, state, _ = _reviewing(tmp_path, [[literature]])

    assert orch._review_thesis(state) is False  # nothing left to send back


def test_a_review_round_does_not_spend_the_budget_of_the_chapter(tmp_path: Path) -> None:
    """§LVI P5: five review rounds spent chapter 4's budget of 8, and its one real failure got three empty re-plans."""
    from adk.orchestration.common import _RunState
    from adk.hypergraph.model import save
    from tests.support.failed_vertex_project import _planned

    orch, h = _planned(tmp_path)
    for v in h.vertices.values():  # the code is written: a chapter comes after it in ≺ (§LXXIII.4)
        if v.kind in ("code", "entry"):
            v.state = "impl"
    save(h, orch.hypergraph_path)
    tasks = [{"task_id": f"V{i}_1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "status": "TODO", "review_round": i} for i in (1, 2)]
    tasks.append({"task_id": "T1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "status": "TODO"})
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=tasks)

    for _idx, task in orch._task_order(state):
        task["status"] = "DONE"

    assert orch._project_h().vertices["thesis.md#ch1"].attempts == 1  # T1 only


def test_a_review_that_never_converges_stops_and_revises_only_the_named_sections(tmp_path: Path) -> None:
    """02 of 4.12 replayed by the mocks: every reading finds as much as the one before, in another chapter. The loop
    stops on the count, before its last rounds, and each round revises the one section named, not the chapter."""
    from adk.mocks import install_simulated_agents
    from tests.support.adk_sandbox import _clone_adk_env

    agents = install_simulated_agents(flaws={"reviewer_never_converges"})
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0
    traced = len(orch.logger.trace_jsonl_path.read_text(encoding="utf-8").splitlines()) if orch.logger.trace_jsonl_path.exists() else 0
    result = orch.run("Zbuduj moduł walidacji parametrów")

    events = _events(orch, seen)
    # F5 (§LVII.6): the findings the loop could not close are not dropped, they end the run as gaps of the review
    assert result["status"] == "COMPLETED_WITH_GAPS" and result["reason"] == "REVIEW_BLOCKING_LEFT" and agents.flaws_left == set()
    assert any(g["kind"] == "recenzja" for g in result["gaps"])
    assert [e["counts"] for e in events if e["event"] == "THESIS_REVIEW_NO_PROGRESS"] == [[1, 1, 1]]
    assert len([e for e in events if e["event"] == "THESIS_REVIEWED"]) == 3 < MAX_REVIEW_ROUNDS
    review_calls = [json.loads(line) for line in orch.logger.trace_jsonl_path.read_text(encoding="utf-8").splitlines()[traced:]]
    asked = [str(r["user_payload"]["task"]["description"]) for r in review_calls
             if r.get("phase") == "request" and str((r.get("user_payload") or {}).get("task", {}).get("task_id", "")).startswith("V")]
    assert asked and all("revises ONLY section" in d and ".2 (" in d for d in asked)  # one section per round, never all


def test_a_review_without_an_answer_is_a_gap_not_an_acceptance(tmp_path: Path) -> None:
    """02 of 6.12: the reviewer got 502 seven times, said nothing, and the thesis was accepted (`accepted = not
    findings`). A reading that did not happen is recorded as an open gap of the review, and the run ends with gaps."""
    from adk.orchestration.common import _RunState
    from tests.support.failed_vertex_project import _planned

    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nMetoda jest lepsza.\n", encoding="utf-8")
    orch.logger.events_path.write_text("", encoding="utf-8")
    orch._call_agent = lambda prompt, *_a, **_k: (
        _NO_REDTEAM_FINDINGS if "redteam" in str(prompt) else {"status": "error", "error": "timeout", "output": {}}
    )
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    assert orch._review_thesis(state) is False and state.tasks == []
    [gap] = orch._review_open
    assert "nie odbyła się" in gap["problem"]
    assert any(e.get("event") == "THESIS_REVIEW_UNANSWERED" for e in _events(orch, 0))
