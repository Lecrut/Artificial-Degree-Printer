"""The code auditor (§LIX.2 pt 3): a module that passes its tests is read for what they cannot see; a finding the code
stands behind (a known type, a function the named file defines) fails the task once, then it is a warning."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from adk.orchestration.verification.code_audit import audit_findings
from adk.orchestration.verification.failure_kinds import _issue_category, error_signature
from tests.support.game_project import _planned

_TEST = '"""Tests."""\nfrom game import play\n\n\ndef test_play() -> None:\n    assert play(4) == 1\n'
_SOURCES = {"game.py": "def play(seed: int) -> int:\n    return 1\n", "tests/test_game.py": _TEST}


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

    orch._call_agent = lambda _md, payload, **_kw: calls.append({"payload": payload}) or {"status": "ok", "output": {"findings": []}}
    _change(orch)
    assert orch._code_audit({"task_id": "T2_FIX3"}, "game.py", h) == (blocking, [])  # no verdict on A1: it stays open

    answer = {"open_findings_status": [{"id": "A1", "status": "withdrawn", "reason": "seed % 3 is the game's rule"}], "findings": []}
    orch._call_agent = lambda _md, _payload, **_kw: {"status": "ok", "output": answer}
    _change(orch)
    assert orch._code_audit({"task_id": "T2_FIX4"}, "game.py", h) == ([], blocking)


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
    from adk.core.models import read_json_state, write_json_state

    orch, h, calls = _audited(tmp_path, {"findings": []})
    write_json_state(orch.blueprint_path, {**read_json_state(orch.blueprint_path), "parameters": "config.py"})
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
