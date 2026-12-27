"""`HARNESS_PARALLEL` (§LXXXII): the tasks nothing blocks are written ahead, the run and its result stay the serial ones."""

from __future__ import annotations

import json
import threading
import time
from pathlib import Path
from typing import Any

import pytest

from adk.core.llm import set_llm_handler
from adk.core.logger import set_process_log_dir
from adk.hypergraph.schedule import readiness
from adk.mocks.agents import SimulatedAgents
from adk.mocks.scenarios import SCENARIOS
from adk.orchestration.run.parallel import _Ahead, _Dropped, _left_out, parallel_limit
from adk.orchestrator import NeuroSymbolicOrchestrator
from tests.support.orchestrator_sandbox import _orch
from tests.support.adk_sandbox import _clone_adk_env


class _SlowAgents:
    """The simulated agents, each answer a little late, so that calls can meet; remembers how many did."""

    def __init__(self) -> None:
        self.agents, self.lock = SimulatedAgents(SCENARIOS["default"]), threading.Lock()
        self.now = self.most = self.calls = 0

    def __call__(self, agent: str, system: str, payload: dict[str, Any], tier: str) -> dict[str, Any]:
        with self.lock:
            self.now, self.calls = self.now + 1, self.calls + 1
            self.most = max(self.most, self.now)
        try:
            time.sleep(0.15)
            return self.agents(agent, system, payload, tier)
        finally:
            with self.lock:
                self.now -= 1


def _run(root: Path, monkeypatch: pytest.MonkeyPatch, parallel: int) -> tuple[Any, _SlowAgents, list[dict[str, Any]], dict[str, str]]:
    monkeypatch.setenv("HARNESS_PARALLEL", str(parallel))
    root.mkdir()
    set_process_log_dir(root / "logs")
    set_llm_handler(agents := _SlowAgents())
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(root), enable_layer4=False, provider="mock")
    try:
        assert orch.run("Zbuduj Kolko i Krzyzyk z Q-Learning")["status"] == "COMPLETED"
    finally:
        set_process_log_dir(None)
    events = [json.loads(line) for line in (root / "logs" / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    files = {
        p.relative_to(orch.workspace_dir).as_posix(): p.read_text(encoding="utf-8")
        for p in sorted(orch.workspace_dir.rglob("*")) if p.suffix in (".py", ".md", ".csv", ".tex")
    }
    return orch, agents, events, files


def _chapters(events: list[dict[str, Any]], tasks: list[str]) -> int:
    nodes = {e["task_id"]: str(e.get("node")) for e in events if e["event"] == "TASK_START"}
    return sum(nodes[t].startswith("thesis.md") for t in tasks)


def test_the_result_is_the_serial_one_and_the_limit_holds(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    serial, alone, serial_events, serial_files = _run(tmp_path / "one", monkeypatch, 1)
    assert alone.most == 1 and not any(e["event"] == "TASKS_WRITTEN_AHEAD" for e in serial_events)

    orch, agents, events, files = _run(tmp_path / "three", monkeypatch, 3)
    assert files == serial_files
    assert {v.id: v.state for v in orch._project_h().vertices.values()} == {v.id: v.state for v in serial._project_h().vertices.values()}
    order = [[e["task_id"] for e in found if e["event"] in ("TASK_START", "TASK_DONE")] for found in (serial_events, events)]
    assert order[0] == order[1]
    assert 1 < agents.most <= 3
    used = [e for e in events if e["event"] == "ANSWERS_AHEAD_USED"]
    assert used and all(e["used"] == e["asked"] > 0 for e in used), used  # nothing is written twice
    assert agents.calls == alone.calls
    steps = [e["step"] for e in events if e["event"] == "LLM_CALL_START"]
    assert len(steps) == len(set(steps)) == len([e for e in events if e["event"] == "LLM_CALL_END"])


def test_only_tasks_nothing_blocks_are_written_ahead(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    blocked: list[str] = []
    write_ahead = NeuroSymbolicOrchestrator._write_ahead

    def checked(self: Any, state: Any, picked: dict[str, Any] | None) -> None:
        write_ahead(self, state, picked)
        ahead = set(self.__dict__.get("_ahead", {}))
        assert picked is not None or not ahead
        blocked.extend(t["task_id"] for t in state.tasks if t["task_id"] in ahead and t is not picked and readiness(self._project_h(), self._task_vertex(t)))

    monkeypatch.setattr(NeuroSymbolicOrchestrator, "_write_ahead", checked)
    _, agents, events, _ = _run(tmp_path / "run", monkeypatch, 5)
    assert not blocked and agents.most <= 5
    chapters = [e for e in events if e["event"] == "TASKS_WRITTEN_AHEAD" and _chapters(events, [*e["tasks"], e["beside"]])]
    assert chapters and all(_chapters(events, [*e["tasks"], e["beside"]]) == 1 + len(e["tasks"]) for e in chapters)  # never beside the code
    assert any(len(e["tasks"]) < 4 for e in events if e["event"] == "TASKS_WRITTEN_AHEAD")  # fewer are open than may run


def test_an_answer_is_used_only_for_the_same_question() -> None:
    ahead = _Ahead()
    assert ahead.start()
    ahead.ask("a")
    ahead.answer("a", {"output": 1})
    ahead.ask("b")
    assert ahead.take("a") == {"output": 1}
    late = threading.Timer(0.1, ahead.answer, ("b", {"output": 2}))
    late.start()
    assert ahead.take("b") == {"output": 2}  # still being written: waited for
    ahead.ask("c")
    assert ahead.take("other") is None  # another input: the rest is not used either, and its writing stops
    assert ahead.take("c") is None
    with pytest.raises(_Dropped):
        ahead.ask("d")


def test_a_task_whose_turn_comes_before_its_writing_began_asks_itself() -> None:
    ahead = _Ahead()
    assert ahead.take("a") is None
    assert not ahead.start()


def test_a_question_is_the_same_whatever_happens_to_other_chapters(tmp_path: Path) -> None:
    orch, prompt = _orch(tmp_path), Path("adk/agents/building/seed_writer.md")
    thesis = orch.workspace_dir / "thesis.md"

    def question(text: str, **fields: Any) -> str:
        thesis.write_text(text, encoding="utf-8")
        payload = {"target_file": "thesis.md", "existing_content": text[:40], "task": {"target_node": "thesis.md#ch2", "status": fields.pop("status", "TODO")}, **fields}
        return orch._question(prompt, payload, "LRM")

    first = question("## Chapter 1: A\nx\n\n## Chapter 2: B\ny\n")
    assert first == question("## Chapter 1: A\nrewritten\n\n## Chapter 2: B\ny\n", status="IN_PROGRESS")
    assert first != question("## Chapter 1: A\nx\n\n## Chapter 2: B\nedited\n")
    assert first != question("## Chapter 1: A\nx\n\n## Chapter 2: B\ny\n", results="0.9")


@pytest.mark.parametrize(("given", "limit"), [(None, 1), ("", 1), ("x", 1), ("0", 1), ("3", 3), ("9", 5)])
def test_the_limit_is_one_to_five(monkeypatch: pytest.MonkeyPatch, given: str | None, limit: int) -> None:
    monkeypatch.delenv("HARNESS_PARALLEL", raising=False)
    if given is not None:
        monkeypatch.setenv("HARNESS_PARALLEL", given)
    assert parallel_limit() == limit


def test_reading_side_by_side_keeps_the_order(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HARNESS_PARALLEL", "3")
    delays = [0.09, 0.0, 0.05, 0.01]
    assert _orch(tmp_path)._in_parallel(lambda i: (time.sleep(delays[i]), i)[1], range(4)) == [0, 1, 2, 3]


def test_a_provider_that_fails_ahead_leaves_the_task_to_its_own_turn(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """The failure of a copy is not the run's: the run ends well when the task's own call answers."""
    from adk.core.llm import ProviderUnavailable
    from adk.orchestration.run import parallel

    answered = parallel.ParallelMixin._answered

    def failing(self: Any, *args: Any) -> dict[str, Any]:
        if self.__dict__.get("_writes_ahead"):
            raise ProviderUnavailable("down")
        return answered(self, *args)

    monkeypatch.setattr(NeuroSymbolicOrchestrator, "_answered", failing)
    _, _, events, _ = _run(tmp_path / "run", monkeypatch, 3)
    assert any(e["event"] == "AHEAD_STOPPED" for e in events) and not any(e.get("used") for e in events if e["event"] == "ANSWERS_AHEAD_USED")


def test_a_copy_has_the_projects_own_folders_but_not_the_other_runs(tmp_path: Path) -> None:
    """A project's `benchmarks/baseline.py` was left out with the repository's runs: all its chapters were written twice."""
    (tmp_path / "benchmarks").mkdir()
    (tmp_path / "experiments" / "_evolved_adk_state").mkdir(parents=True)
    assert _left_out(str(tmp_path), ["benchmarks", "experiments", "logs", "thesis.md", "thesis.pdf"]) == {"experiments", "logs", "thesis.pdf"}


@pytest.mark.parametrize("changed", ["prompt", "topic", "other agent"])
def test_after_an_evolution_the_copies_of_that_agent_start_again(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, changed: str) -> None:
    """The writer learns a rule while a chapter is repaired: the chapters written beside it with the old prompt are not
    used, so they are written again at once, side by side, and every one is used. Another agent's rule changes nothing."""
    from adk.orchestration.recovery.repair import RepairMixin
    from adk.orchestration.verification.step import VerificationMixin

    rule, evolved = "- RULE LEARNED IN THIS TEST", []
    verify = VerificationMixin._run_verification_step

    def evolve(self: Any, *_args: Any, **_kwargs: Any) -> dict[str, Any]:
        agent = "seed_coder" if changed == "other agent" else "seed_writer"
        if changed == "topic":
            self.current_user_prompt += " (the author's answer)"
        else:
            path = self.agents_dir / "building" / f"{agent}.md"
            path.write_text(path.read_text(encoding="utf-8") + "\n" + rule + "\n", encoding="utf-8")
        return {"action": "MUTATE_AGENT"}

    def failing_once(self: Any, task: dict[str, Any], *args: Any, **kwargs: Any) -> dict[str, Any]:
        if not evolved and str(task.get("target_node", "")).startswith("thesis.md#ch"):
            evolved.append(task["task_id"])
            state = next(s for s in states if task in s.tasks)
            state.agent_failures["seed_writer"] = 1
            RepairMixin._evolve_on_pattern(self, state, task, task["target_node"], "seed_writer", "thesis.md", "test", {task["task_id"]: "x"}, ["x"])
        return verify(self, task, *args, **kwargs)

    states: list[Any] = []
    order = NeuroSymbolicOrchestrator._task_order
    monkeypatch.setattr(NeuroSymbolicOrchestrator, "_task_order", lambda self, state: (states.append(state), order(self, state))[1])
    monkeypatch.setattr(NeuroSymbolicOrchestrator, "_run_evolution_step", evolve)
    monkeypatch.setattr(NeuroSymbolicOrchestrator, "_run_verification_step", failing_once)
    _, agents, events, _ = _run(tmp_path / "run", monkeypatch, 3)
    ahead = [e for e in events if e["event"] == "TASKS_WRITTEN_AHEAD"]
    again = [e for e in ahead if e.get("evolved")]
    if changed == "other agent":
        assert evolved and not again
    else:
        assert len(again) == 1 and again[0]["beside"] == evolved[0] and len(again[0]["tasks"]) > 1
    used = {e["task_id"]: (e["used"], e["asked"]) for e in events if e["event"] == "ANSWERS_AHEAD_USED"}
    chapters = again[0]["tasks"] if again else [t for e in ahead if e["beside"] == evolved[0] for t in e["tasks"]]
    assert chapters and all(used[t][0] == used[t][1] > 0 for t in chapters), used
    assert agents.most <= 3
