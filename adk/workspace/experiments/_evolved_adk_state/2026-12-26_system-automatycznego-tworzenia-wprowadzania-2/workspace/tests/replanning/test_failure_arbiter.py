"""The failure arbiter (§LXVII.9 N2/N3): the same failure after its author's repair is judged once, against the plan,
the test and the code; its verdict picks the file of the next attempt."""

from __future__ import annotations

import json
from pathlib import Path

from tests.support.failed_vertex_project import _events, _planned, _seen

_FAILURE = "Pytest failure:\ntests\\test_core.py:40: in test_x\ncore.py:88: in f\nE AssertionError: 5478 != 19683"


def _answering(orch, output: dict) -> list[dict]:
    sent: list[dict] = []
    orch._call_agent = lambda _md, payload, **_k: sent.append(payload) or {"status": "ok", "output": output}
    return sent


def test_a_wrong_dependency_is_amended_and_its_author_goes_next(tmp_path: Path, monkeypatch) -> None:
    """01 of 10.12: `N_STATES = 5478` in the parameters module made a correct base-3 coder fail six times."""
    from adk.orchestration.planning import change

    monkeypatch.setattr(change, "code_violations", lambda *_a, **_k: ([], []))  # the fixture's plan as a whole is not the subject
    orch, _h = _planned(tmp_path)
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    blueprint["critic_warnings"] = {"config.py": ["N_STATES contradicts the base-3 code"]}
    orch.blueprint_path.write_text(json.dumps(blueprint), encoding="utf-8")
    amended = blueprint["interfaces"]["config.py"] + "\nN_STATES = 19683\n"
    sent = _answering(orch, {"decision": "AMEND", "module": "config.py", "interface": amended, "reason": "3**9 states"})
    seen = _seen(orch)
    verdict = orch._arbitrate("core.py", [_FAILURE], "T2")
    assert verdict == {"decision": "AMEND", "file": "config.py", "reason": "3**9 states"}
    assert sent[0]["critic_warnings"] == {"config.py": ["N_STATES contradicts the base-3 code"]}
    assert "config.py" in sent[0]["dependencies"]
    assert "N_STATES = 19683" in json.loads(orch.blueprint_path.read_text(encoding="utf-8"))["interfaces"]["config.py"]
    assert [e["module"] for e in _events(orch, seen) if e["event"] == "SPEC_AMENDED"] == ["config.py"]
    assert orch._arbitrate("core.py", [_FAILURE], "T2") == {}  # once per module and failure


def test_a_wrong_test_sends_the_next_attempt_to_the_tester(tmp_path: Path) -> None:
    """03 of 10.12: a test with a hand-computed path cost failed a correct module until the run gave up."""
    orch, _h = _planned(tmp_path)
    _answering(orch, {"decision": "TEST", "reason": "the expected cost is computed by hand and wrong"})
    assert orch._arbitrate("core.py", [_FAILURE], "T2")["file"] == "tests/test_core.py"


def test_a_module_outside_the_dependencies_is_not_amended(tmp_path: Path) -> None:
    orch, _h = _planned(tmp_path)
    plots = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))["interfaces"]["plot_results.py"]
    _answering(orch, {"decision": "AMEND", "module": "plot_results.py", "interface": plots, "reason": "x"})
    seen = _seen(orch)
    assert orch._arbitrate("core.py", [_FAILURE], "T2") == {}
    assert [e["event"] for e in _events(orch, seen) if e["event"].startswith("SPEC_AMEND")] == ["SPEC_AMEND_REJECTED"]


def test_the_guard_keeping_the_interface_blames_the_code(tmp_path: Path) -> None:
    """One judge of the plan: the arbiter is `plan_change_guard` with a wider input, its `KEEP` is the verdict `CODE`."""
    orch, _h = _planned(tmp_path)
    sent = _answering(orch, {"decision": "KEEP", "reason": "the coder skips the diagonal"})
    assert orch._arbitrate("core.py", [_FAILURE], "T2") == {"decision": "CODE", "file": "core.py", "reason": "the coder skips the diagonal"}
    assert {"used_by", "rejected_writes", "dependencies", "test"} <= set(sent[0])
