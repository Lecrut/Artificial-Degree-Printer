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
