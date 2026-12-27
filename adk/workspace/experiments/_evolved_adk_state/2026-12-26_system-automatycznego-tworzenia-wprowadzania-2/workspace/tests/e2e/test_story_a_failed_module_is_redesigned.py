"""Story: a module fails after every repair, the queue ends, the designer revises the design, the module is designed and built again and the run completes with what worked kept."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adk.orchestration.common import _RunState
from adk.orchestrator import NeuroSymbolicOrchestrator


def _events_of(orch: NeuroSymbolicOrchestrator, since: int, *kinds: str) -> list[dict]:
    lines = orch.logger.events_path.read_text(encoding="utf-8").splitlines()[since:]
    return [e for e in map(json.loads, lines) if e["event"] in kinds]


def test_a_whole_run_redesigns_after_a_failed_module_and_completes(tmp_path: Path) -> None:
    """The real loop of `run`: the first task on `core.py` ends as if its repairs were spent, the queue goes on and
    ends, the local re-plan gets its round (§XXX P4) and its task on `core.py` fails too, so the designer is asked,
    the failed module is designed and built again, and the run completes."""
    from adk.mocks import install_simulated_agents
    from tests.support.adk_sandbox import _clone_adk_env

    install_simulated_agents(flaws=set())
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    execute, failed_once = orch._execute_task, []

    def spend_the_repairs(state: _RunState, idx: int, task: dict[str, Any]) -> dict[str, Any] | None:
        if len(failed_once) < 2 and Path(str(task["target_node"])).name == "core.py":
            failed_once.append(task["task_id"])
            task["status"] = "FAILED"
            orch._mark_failed({"failed_file": "core.py"}, task)
            return None
        return execute(state, idx, task)

    orch._execute_task = spend_the_repairs
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0  # the log is shared
    result = orch.run("Zbuduj moduł walidacji parametrów")
    assert len(failed_once) == 2 and failed_once[1].startswith("R1_") and result["status"] == "COMPLETED"
    assert [e["event"] for e in _events_of(orch, seen, "REDESIGN_STARTED", "REDESIGN_GUIDELINES", "REDESIGN_APPLIED")] == [
        "REDESIGN_STARTED", "REDESIGN_GUIDELINES", "REDESIGN_APPLIED",
    ]
    applied = _events_of(orch, seen, "REDESIGN_APPLIED")[-1]
    assert applied["redesigned"] == ["core.py"] and "config.py" in applied["kept"]
    h = orch._project_h()
    assert h.vertices["core.py"].state == "verified" and h.vertices["config.py"].state == "verified"
    assert any(t["task_id"].startswith("D1_") and t["status"] == "DONE" for t in result["tasks"])


def test_a_redesign_after_the_defense_that_never_passes_delivers_the_last_verified_work(tmp_path: Path) -> None:
    """02 of 15.12: everything was verified, the defense found the method wrong in two modules, the redesign rewrote
    them and had not passed when the run ended: stubs and no results under a thesis about them. Now the code stays the
    base of its rewrite (REDESIGN_REWRITE), and a run that ends before it passes delivers the last verified state."""
    from adk.mocks import install_simulated_agents
    from tests.support.adk_sandbox import _clone_adk_env

    install_simulated_agents(flaws=set())
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    verify, execute, defended = orch._run_verification_step, orch._execute_task, []

    def defense_finds_the_method_wrong(task: dict[str, Any], include_docs: bool | None = None, is_final_gate: bool = False) -> dict[str, Any]:
        if is_final_gate and not defended:
            defended.append(task.get("task_id"))
            finding = "core.py -- the method is not the planned one"
            return {"status": "FAIL", "failed_file": "core.py", "failed_agent": "seed_coder", "issues": [finding], "errors": [finding]}
        return verify(task, include_docs=include_docs, is_final_gate=is_final_gate)

    def core_never_passes_again(state: _RunState, idx: int, task: dict[str, Any]) -> dict[str, Any] | None:
        if defended and Path(str(task["target_node"])).name == "core.py":
            task["status"] = "FAILED"
            orch._mark_failed({"failed_file": "core.py"}, task)
            return None
        return execute(state, idx, task)

    orch._run_verification_step, orch._execute_task = defense_finds_the_method_wrong, core_never_passes_again
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0
    result = orch.run("Zbuduj moduł walidacji parametrów")
    assert defended and result["status"] == "COMPLETED_WITH_GAPS"
    assert _events_of(orch, seen, "REDESIGN_APPLIED") and _events_of(orch, seen, "SNAPSHOT_RESTORED")
    h = orch._project_h()
    assert {v.state for v in h.vertices.values() if v.kind in ("code", "entry", "test", "data")} == {"verified"}
    core = (orch.workspace_dir / "core.py").read_text(encoding="utf-8")
    assert "NotImplementedError" not in core and (orch.workspace_dir / "results.csv").is_file()
    assert any(g["kind"] == "przywrócenie" and "core.py" in g["detail"] for g in result["gaps"])
