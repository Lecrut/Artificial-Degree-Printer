"""The code auditor (§LIX.2 pt 3): a module that passes its tests is read for what they cannot see; a finding the code
stands behind (a known type, a function the named file defines) fails the task until it is closed, for at most
`BLOCKING_READINGS` readings; then it is a warning."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from adk.orchestration.verification.code_audit import _usable_findings
from adk.orchestration.verification.failure_kinds import _issue_category, error_signature
from tests.support.planned_projects import set_plan_facts
from tests.support.game_project import _planned

_TEST = '"""Tests."""\nfrom game import play\n\n\ndef test_play() -> None:\n    assert play(4) == 1\n'
_SOURCES = {"game.py": "def play(seed: int) -> int:\n    return 1\n", "tests/test_game.py": _TEST}


def audit_findings(output: Any, module: str, sources: dict[str, str]) -> list[str]:
    return [f["text"] for f in _usable_findings(output, module, sources)]


def _finding(**kw: str) -> dict[str, str]:
    return {"type": "hardcoded_result", "file": "game.py", "function": "play", "problem": "returns 1 for any seed", "fix": "compute the score", **kw}


def test_only_a_finding_the_code_stands_behind_is_kept() -> None:
    kept = audit_findings({"findings": [
        _finding(),
        _finding(function="no_such_function"),
        _finding(type="style"),  # not a type of the closed list
        _finding(fix=""),
        _finding(file="other.py"),  # a file the auditor was not shown
        _finding(type="test_fits_code"),  # a fitted test is the test's, not the module's
        _finding(type="test_fits_code", file="tests/test_game.py", function="test_play", problem="asserts what play returns now"),
    ]}, "game.py", _SOURCES)
    assert [k.split(":")[0] for k in kept] == ["CODE_AUDIT hardcoded_result [game.py > play]", "CODE_AUDIT test_fits_code [tests/test_game.py > test_play]"]
    assert audit_findings("not json", "game.py", _SOURCES) == [] and audit_findings({"findings": [_finding()] * 2}, "game.py", _SOURCES) == kept[:1]


def test_a_finding_has_its_own_category_and_fingerprint() -> None:
    [text] = audit_findings({"findings": [_finding()]}, "game.py", _SOURCES)
    assert _issue_category([text]) == "audit:hardcoded_result"
    assert "game.py:audit:hardcoded_result" in error_signature([text])


def _audited(tmp_path: Path, answer: dict[str, Any]):
    orch, h = _planned(tmp_path)
    (orch.workspace_dir / "tests").mkdir(exist_ok=True)
    (orch.workspace_dir / "tests" / "test_game.py").write_text(_TEST, encoding="utf-8")
    calls: list[dict[str, Any]] = []

    def agent(md: Any, payload: dict[str, Any], **kw: Any) -> dict[str, Any]:
        calls.append({"agent": Path(md).stem, "payload": payload, "tier": kw.get("model_tier")})
        return {"status": "ok", "output": answer}

    orch._call_agent = agent
    return orch, h, calls


def _change(orch) -> None:
    (orch.workspace_dir / "game.py").write_text((orch.workspace_dir / "game.py").read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8")


def test_a_finding_stays_open_until_a_later_reading_closes_it(tmp_path: Path) -> None:
    """C (audit of 7.12): 02 of 6.12 lost its F1 finding to the cap of one block per vertex; silence closes nothing."""
    orch, h, calls = _audited(tmp_path, {"findings": [_finding(problem="returns seed % 3, not a game")]})
    blocking, withdrawn = orch._code_audit({"task_id": "T2"}, "game.py", h)
    assert len(blocking) == 1 and withdrawn == []
    [call] = calls
    assert call["agent"] == "code_auditor" and call["tier"] == "LRM"
    assert set(call["payload"]) >= {"file", "source", "planned_interface", "tests"} and "tests/test_game.py" in call["payload"]["tests"]
    assert "experiment_metrics" in call["payload"] and "open_findings" not in call["payload"]

    assert orch._code_audit({"task_id": "T2_FIX1"}, "game.py", h) == (blocking, [])  # the same code: not read, still open
    assert len(calls) == 1
    _change(orch)
    assert orch._code_audit({"task_id": "T2_FIX2"}, "game.py", h) == (blocking, [])  # the same finding again: one finding
    [opened] = calls[1]["payload"]["open_findings"]
    assert opened["id"] == "A1" and opened["function"] == "play"

    answer = {"open_findings_status": [{"id": "A1", "status": "withdrawn", "reason": "seed % 3 is the game's rule"}], "findings": []}
    orch._call_agent = lambda _md, _payload, **_kw: {"status": "ok", "output": answer}
    _change(orch)
    assert orch._code_audit({"task_id": "T2_FIX3"}, "game.py", h) == ([], blocking)


def test_a_finding_without_a_verdict_stays_open_and_blocks_for_two_readings_then_warns(tmp_path: Path) -> None:
    """04 of 11.12: fedavg.py got 13 findings in a row, "read mu from the parameters" and "mu from the parameters
    breaks FedAvg" by turns. Silence still closes nothing, but past `BLOCKING_READINGS` the module is not failed."""
    orch, h, calls = _audited(tmp_path, {"findings": [_finding(problem="returns seed % 3, not a game")]})
    blocking, _withdrawn = orch._code_audit({"task_id": "T2"}, "game.py", h)
    orch._call_agent = lambda _md, payload, **_kw: calls.append({"payload": payload}) or {"status": "ok", "output": {"findings": []}}
    _change(orch)
    assert orch._code_audit({"task_id": "T2_FIX1"}, "game.py", h) == (blocking, [])  # no verdict on A1: it stays open
    _change(orch)
    assert orch._code_audit({"task_id": "T2_FIX2"}, "game.py", h) == ([], blocking)  # the third reading: a warning
    assert orch._code_audit({"task_id": "T2_FIX3"}, "game.py", h) == ([], blocking)  # the same code, not read: still
    assert calls[-1]["payload"]["open_findings"][0]["id"] == "A1"  # still judged

    for name in ("_code_audit_open", "_code_audit_ids", "_code_audit_seen", "_code_audit_readings"):
        del orch.__dict__[name]
    orch._restore_code_audit_state()
    assert orch._code_audit_readings["game.py"] == 3


def test_a_setting_outside_the_parameters_without_a_counted_number_is_a_warning(tmp_path: Path) -> None:
    """03 of 11.12: core.py was failed for GRID_SIZE, a setting of config.py no code read: a fault of the plan."""
    unbacked = _finding(type="setting_outside_parameters", problem="GRID_SIZE of config.py is never read")
    orch, h, _calls = _audited(tmp_path, {"findings": [unbacked]})
    game = orch.workspace_dir / "game.py"
    game.write_text(game.read_text(encoding="utf-8").replace("seed % 3", "seed % SEED"), encoding="utf-8")
    blocking, warnings = orch._code_audit({"task_id": "T2"}, "game.py", h)  # game.py has no number of its own
    assert blocking == [] and [w.split(":")[0] for w in warnings] == ["CODE_AUDIT setting_outside_parameters [game.py > play]"]
    assert orch._code_audit_open.get("game.py") == []

    orch, h, _calls = _audited(tmp_path / "counted", {"findings": [unbacked]})
    # game.py types a 3 outside config.py: the harness counted it
    blocking, warnings = orch._code_audit({"task_id": "T2"}, "game.py", h)
    assert len(blocking) == 1 and warnings == []


def test_a_stub_and_a_test_vertex_are_not_audited(tmp_path: Path) -> None:
    orch, h, calls = _audited(tmp_path, {"findings": [_finding()]})
    assert orch._code_audit({"task_id": "T3"}, "tests/test_game.py", h) == ([], [])
    (orch.workspace_dir / "game.py").write_text('"""Game."""\n\n\ndef play(seed: int) -> int:\n    """Score."""\n    raise NotImplementedError\n', encoding="utf-8")
    assert orch._code_audit({"task_id": "T2"}, "game.py", h) == ([], [])
    assert calls == []


def test_a_finding_fails_a_module_whose_tests_pass(tmp_path: Path) -> None:
    orch, _h, calls = _audited(tmp_path, {"findings": [_finding(problem="returns seed % 3, not a game")]})
    orch.include_docs = False
    report = orch._run_verification_step({"task_id": "T2", "target_node": "game.py"}, include_docs=False)
    assert [c["agent"] for c in calls] == ["code_auditor"]
    assert report["status"] == "FAIL" and report["supervisors"]["code_auditor"]["status"] == "FAIL"
    assert any("CODE_AUDIT hardcoded_result [game.py > play]" in i for i in report["supervisors"]["code_auditor"]["issues"])


def test_an_audit_without_an_answer_is_asked_again_not_passed(tmp_path: Path) -> None:
    """Not read is not "nothing found": the same code is read again at its next verification."""
    orch, h, calls = _audited(tmp_path, {"findings": [_finding(problem="returns seed % 3, not a game")]})
    plain = orch._call_agent
    orch._call_agent = lambda md, payload, **kw: (plain(md, payload, **kw), {"status": "error", "error": "502", "output": {}})[1]
    [unanswered] = orch._code_audit({"task_id": "T2"}, "game.py", h)[0]
    assert unanswered.startswith("CODE_AUDIT_UNANSWERED [game.py]")  # the module is not verified on silence (A)
    orch._call_agent = plain
    blocking, _withdrawn = orch._code_audit({"task_id": "T2_FIX1"}, "game.py", h)
    assert len(blocking) == 1 and len(calls) == 2


def test_the_auditor_is_given_the_numbers_outside_the_parameters_and_the_unread_settings(tmp_path: Path) -> None:
    """B2 (audit of 7.12): counted by code, judged by the auditor (`setting_outside_parameters`), refused by nobody."""
    orch, h, calls = _audited(tmp_path, {"findings": []})
    set_plan_facts(orch, parameters="config.py")
    assert orch._code_audit({"task_id": "T2"}, "game.py", h) == ([], [])
    [call] = calls
    assert call["payload"]["parameters_module"] == "config.py"
    assert call["payload"]["numbers_outside_parameters"] == ["line 7: 3"]
    assert call["payload"]["unread_parameters"] == ["SEED"]  # imported by game.py, read by nothing


def test_the_open_findings_survive_a_resume(tmp_path: Path) -> None:
    """A resumed run reads the module again with what is still open, and goes on numbering where it stopped."""
    orch, h, calls = _audited(tmp_path, {"findings": [_finding(problem="returns seed % 3, not a game")]})
    blocking, _withdrawn = orch._code_audit({"task_id": "T2"}, "game.py", h)
    for name in ("_code_audit_open", "_code_audit_ids", "_code_audit_seen"):
        del orch.__dict__[name]  # a new process: nothing in memory

    orch._restore_code_audit_state()
    orch._call_agent = lambda _md, payload, **_kw: calls.append({"payload": payload}) or {"status": "ok", "output": {"findings": [_finding(problem="ignores the seed")]}}
    still, _withdrawn = orch._code_audit({"task_id": "T2_RESUMED"}, "game.py", h)
    [opened] = calls[-1]["payload"]["open_findings"]
    assert opened["id"] == "A1" and still[0] == blocking[0] and len(still) == 2
    assert orch._code_audit_open["game.py"][1]["id"] == "A2"


def test_a_test_fitted_to_the_code_goes_to_the_tester_not_the_coder(tmp_path: Path) -> None:
    """01 of 9.12: `test_fits_code [tests/test_experiment.py > ...]` blamed the module and its coder, who may not write
    tests, while the test waited for the module to be verified; D1_3, R4_1 and D2_1 failed on it and the run ended."""
    fitted = _finding(type="test_fits_code", file="tests/test_game.py", function="test_play", problem="asserts what play returns now")
    orch, _h, _calls = _audited(tmp_path, {"findings": [fitted]})
    report = orch._run_verification_step({"task_id": "T2", "target_node": "game.py", "assigned_agent": "seed_coder"}, include_docs=False)
    assert report["status"] == "FAIL"
    assert (report["failed_file"], report["failed_agent"]) == ("tests/test_game.py", "seed_tester")

    orch, _h, _calls = _audited(tmp_path / "module", {"findings": [_finding()]})
    report = orch._run_verification_step({"task_id": "T2", "target_node": "game.py", "assigned_agent": "seed_coder"}, include_docs=False)
    assert report["failed_file"] == "game.py"  # a finding on the module stays the module's


def test_a_new_planned_interface_settles_the_open_findings(tmp_path: Path) -> None:
    """01 of 9.12: "the plan says 'alpha=0.1;gamma=0.9'" stayed open through two redesigns whose plan no longer said
    so; the module is read afresh against the new interface, also after a resume."""
    orch, h, calls = _audited(tmp_path, {"findings": [_finding(problem="returns seed % 3, not a game")]})
    blocking, _withdrawn = orch._code_audit({"task_id": "T2"}, "game.py", h)
    assert len(blocking) == 1
    orch._call_agent = lambda _md, payload, **_kw: calls.append({"payload": payload}) or {"status": "ok", "output": {"findings": []}}

    interface = h.edges["I:game.py"].spec["interface"]
    orch._set_interface(h, "game.py", interface + "\n\ndef rules() -> str:\n    \"\"\"The rules of the game.\"\"\"\n    ...\n")
    assert orch._code_audit({"task_id": "D1_1"}, "game.py", h) == ([], [])  # the same code, read again: the plan changed
    assert len(calls) == 2 and "open_findings" not in calls[1]["payload"]
    assert any('"CODE_AUDIT_RESET"' in line for line in orch.logger.events_path.read_text(encoding="utf-8").splitlines())

    for name in ("_code_audit_open", "_code_audit_ids", "_code_audit_seen", "_code_audit_plan"):
        del orch.__dict__[name]
    orch._restore_code_audit_state()
    assert orch._code_audit_open == {} and orch._code_audit_plan["game.py"]


def test_the_tester_repairs_only_what_the_auditor_found_in_its_test(tmp_path: Path) -> None:
    """§LXVI H5: the tester's repair carried the module's findings too ("change run_grid_search"), which it may not do."""
    from tests.support.queue_state import _state

    orch, _h, _calls = _audited(tmp_path, {"findings": []})
    texts_of = audit_findings({"findings": [
        _finding(type="test_fits_code", file="tests/test_game.py", function="test_play", problem="asserts what play returns now"),
        _finding(problem="returns 1 for any seed"),
    ]}, "game.py", _SOURCES)
    built: list[dict[str, Any]] = []
    orch._execute_builder_step = lambda task, **_k: built.append(task)
    orch._refresh_experiment_after_code = lambda *_a, **_k: None
    orch._amend_spec_if_wrong = lambda *_a, **_k: False
    failing = {"status": "FAIL", "failed_file": "tests/test_game.py", "failed_agent": "seed_tester", "issues": texts_of, "errors": []}
    orch._run_verification_step = lambda *_a, **_k: dict(failing)
    task = {"task_id": "T2", "target_node": "game.py", "assigned_agent": "seed_coder", "description": "game", "status": "TODO"}
    state = _state([task])
    state.max_retries = 1
    orch._repair_task(state, task, dict(failing), "game.py", "game.py")
    [fix] = built
    assert fix["target_node"] == "tests/test_game.py" and fix["assigned_agent"] == "seed_tester"
    assert "test_play" in fix["description"] and "returns 1 for any seed" not in fix["description"]
