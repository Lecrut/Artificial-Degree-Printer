"""The author edits the live queue in the viewer (`adk/core/queue_edits.py`): between two tasks the harness removes a
waiting task, runs another one next, adds a request on a written chapter, and refuses what it cannot do."""

from __future__ import annotations

import json
from pathlib import Path

from adk.core.queue_edits import EDITS_DIR
from adk.orchestrator import NeuroSymbolicOrchestrator


def _write_edits(state_dir: Path, edits: list[dict]) -> None:
    folder = state_dir / EDITS_DIR
    folder.mkdir(parents=True, exist_ok=True)
    for i, edit in enumerate(edits):
        (folder / f"{i:03d}_{edit['id']}.json").write_text(json.dumps(edit), encoding="utf-8")


def test_the_author_removes_reorders_and_adds_tasks_between_two_tasks(tmp_path: Path) -> None:
    from adk.mocks import install_simulated_agents
    from tests.support.adk_sandbox import _clone_adk_env

    install_simulated_agents()
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    _write_edits(orch.state_dir, [{"id": "stale", "op": "remove", "task_id": "T1"}])  # left over: a new run drops it
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0
    execute = orch._execute_task

    def after_chapter_2(state, idx, task):  # the author acts while chapter 2 is being written
        if task.get("task_id") == "T6":  # the code first, then chapters 1-5 (§LXVI.8): T6 is chapter 2
            _write_edits(orch.state_dir, [
                {"id": "e1", "op": "remove", "task_id": "T7"},
                {"id": "e2", "op": "first", "task_id": "T9"},
                {"id": "e3", "op": "add", "target_node": "thesis.md#ch2", "description": "Dodaj przykład z życia."},
                {"id": "e4", "op": "add", "target_node": "thesis.md#ch5", "description": "Jeszcze nienapisany."},
                {"id": "e5", "op": "remove", "task_id": "T2"},
            ])
        return execute(state, idx, task)

    orch._execute_task = after_chapter_2
    result = orch.run("Zbuduj moduł walidacji parametrów")

    events = [json.loads(line) for line in orch.logger.events_path.read_text(encoding="utf-8").splitlines()[seen:]]
    edited = {e["id"]: e for e in events if e["event"] == "QUEUE_EDITED"}
    assert "stale" not in edited
    assert {k: (e["accepted"], e.get("reason")) for k, e in edited.items()} == {
        "e1": (True, None), "e2": (True, None), "e3": (True, None),
        "e4": (False, "not_written_yet"), "e5": (False, "not_waiting"),
    }
    started = [e["task_id"] for e in events if e["event"] == "TASK_START"]
    # The request goes ahead of the planned work (its chapter is written after the code, nothing to wait for), then
    # the task moved first, ahead of T8.
    after = started.index("T6")
    assert started[after + 1:after + 3] == ["A1", "T9"]
    assert "T7" not in started
    tasks = {t["task_id"]: t for t in result["tasks"]}
    assert tasks["T7"]["status"] == "REMOVED"
    added = tasks["A1"]
    assert added["assigned_agent"] == "seed_writer" and added["status"] == "DONE" and "Dodaj przykład z życia." in added["description"]
