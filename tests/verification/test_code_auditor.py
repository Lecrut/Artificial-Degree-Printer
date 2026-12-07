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


def test_a_module_is_blocked_once_then_the_finding_is_a_warning(tmp_path: Path) -> None:
    orch, h, calls = _audited(tmp_path, {"findings": [_finding(problem="returns seed % 3, not a game")]})
    blocking, overruled = orch._code_audit({"task_id": "T2"}, "game.py", h)
    assert len(blocking) == 1 and overruled == []
    [call] = calls
    assert call["agent"] == "code_auditor" and call["tier"] == "LRM"
    assert set(call["payload"]) >= {"file", "source", "planned_interface", "tests"} and "tests/test_game.py" in call["payload"]["tests"]
    assert "experiment_metrics" in call["payload"]  # game.py is run by the experiment

    assert orch._code_audit({"task_id": "T2_FIX1"}, "game.py", h) == ([], [])  # the same code is not read again
    assert len(calls) == 1
    (orch.workspace_dir / "game.py").write_text((orch.workspace_dir / "game.py").read_text(encoding="utf-8") + "\n# changed\n", encoding="utf-8")
    blocking, overruled = orch._code_audit({"task_id": "T2_FIX2"}, "game.py", h)
    assert blocking == [] and len(overruled) == 1 and len(calls) == 2  # blocked once per run (§XI B0)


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
