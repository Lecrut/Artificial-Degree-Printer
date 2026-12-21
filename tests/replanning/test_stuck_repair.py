"""§LXXIII.3: the same error after the author's repair changes the approach: the next attempt sees both sides of the
failing call and goes to the other side when it is a module, without the old rejected answer."""

from __future__ import annotations

from pathlib import Path

from adk.orchestration.common import _RunState
from adk.orchestration.recovery import repair
from adk.orchestration.recovery.stuck import interface_sides
from tests.support.failed_vertex_project import _events, _seen
from tests.support.game_project import _planned


def _traceback(ws: Path) -> str:
    run_line = next(i for i, line in enumerate((ws / "run.py").read_text(encoding="utf-8").splitlines(), 1) if "play(0)" in line)
    game_line = next(i for i, line in enumerate((ws / "game.py").read_text(encoding="utf-8").splitlines(), 1) if "return seed" in line)
    return (
        "Traceback (most recent call last):\n"
        f'  File "{ws / "run.py"}", line {run_line}, in main\n    play(0)\n'
        f'  File "{ws / "game.py"}", line {game_line}, in play\n    return seed % 3\n'
        "ValueError: operands could not be broadcast together with shapes (3,) (4,)"
    )


def test_the_sides_of_a_failing_call_come_from_the_traceback(tmp_path: Path) -> None:
    orch, _h = _planned(tmp_path)
    ws = orch.workspace_dir
    sides = interface_sides([_traceback(ws)], ws)
    assert [(s["file"], s["symbol"]) for s in sides] == [("run.py", "main"), ("game.py", "play")]
    one_file = f'Traceback:\n  File "{ws / "game.py"}", line 6, in play\n'
    assert interface_sides([one_file], ws) == []  # one file: no interface to look across


def test_the_same_error_twice_sends_the_next_repair_to_the_other_side(tmp_path: Path) -> None:
    orch, _h = _planned(tmp_path)
    built: list[dict] = []
    orch._execute_builder_step = lambda task, **_k: built.append(dict(task))
    orch._refresh_experiment_after_code = lambda *_a, **_k: None
    orch._amend_spec_if_wrong = lambda *_a, **_k: False
    orch._arbitrate = lambda *_a, **_k: {"decision": "CODE"}
    failing = {"status": "FAIL", "failed_file": "game.py", "failed_agent": "seed_coder", "issues": [_traceback(orch.workspace_dir)], "errors": []}
    orch._run_verification_step = lambda *_a, **_k: dict(failing)
    task = {"task_id": "T2", "target_node": "game.py", "description": "Implement game.py", "assigned_agent": "seed_coder"}
    state = _RunState(user_prompt="p", max_retries=repair.FAST_REPAIR_ATTEMPTS, multi_cycle_waves=True, tasks=[task])
    seen = _seen(orch)
    orch._repair_task(state, task, dict(failing), "game.py", "game.py")

    assert [b["target_node"] for b in built] == ["game.py", "run.py"]
    assert not built[0].get("stuck") and built[1]["stuck"]
    assert set(built[1]["interface_sides"]) == {"run.py:main", "game.py:play"}
    assert "def play(" in built[1]["interface_sides"]["game.py:play"]
    assert "left exactly this error" in built[1]["description"]
    assert [e["target"] for e in _events(orch, seen) if e["event"] == "REPAIR_STUCK"][:1] == ["game.py"]


def test_a_known_defect_of_the_harness_gets_no_repairs_in_a_later_task(tmp_path: Path) -> None:
    """2026-12-20: one defect of the harness was reported 15 times, each task after three repairs of its own."""
    orch, _h = _planned(tmp_path)
    built: list[dict] = []
    orch._execute_builder_step = lambda task, **_k: built.append(dict(task))
    orch._refresh_experiment_after_code = lambda *_a, **_k: None
    orch._amend_spec_if_wrong = lambda *_a, **_k: False
    orch._arbitrate = lambda *_a, **_k: {"decision": "CODE"}
    failing = {"status": "FAIL", "failed_file": "game.py", "failed_agent": "seed_coder", "issues": [_traceback(orch.workspace_dir)], "errors": []}
    orch._run_verification_step = lambda *_a, **_k: dict(failing)
    first = {"task_id": "T2", "target_node": "game.py", "description": "Implement game.py", "assigned_agent": "seed_coder"}
    later = {**first, "task_id": "R1_1"}
    state = _RunState(user_prompt="p", max_retries=repair.FAST_REPAIR_ATTEMPTS + 1, multi_cycle_waves=True, tasks=[first, later])
    signature = repair._issue_signature({"issues": failing["issues"]})
    report = {"source": "harness", "reason": "survived"}
    orch._report_harness_bug = lambda *_a, **_k: dict(report)
    orch.enable_layer4 = True  # the evolution that the failure survived
    state.seen_evo.add(("seed_coder", repair._issue_category(failing["issues"])))
    state.repeats_after_evolution[("seed_coder", repair._issue_category(failing["issues"]))] = 1
    seen = _seen(orch)

    orch._repair_task(state, first, dict(failing), "game.py", "game.py")
    assert state.harness_bugs[signature]["task_id"] == "T2"
    repairs_of_first = len(built)

    orch._repair_task(state, later, dict(failing), "game.py", "game.py")
    assert len(built) == repairs_of_first  # no repair of the later task
    assert later["harness_bug"]["task_id"] == "T2"
    assert [e["task_id"] for e in _events(orch, seen) if e["event"] == "HARNESS_BUG_KNOWN"] == ["R1_1"]


def test_a_wrong_result_blamed_on_the_agent_does_not_stop_later_tasks() -> None:
    state = _RunState(user_prompt="p", max_retries=3, multi_cycle_waves=True)
    repair.RepairMixin._remember_harness_bug(state, "sig", {"source": "agent"}, "T1")
    assert state.harness_bugs == {}
