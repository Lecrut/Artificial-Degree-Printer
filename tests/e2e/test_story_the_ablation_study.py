"""Story: the ablation study (§LXXXIV). A run of a variant is kept under its own name, and without H's choices the
harness reads everything, waits for nothing, and still finishes."""

from __future__ import annotations

from pathlib import Path

import pytest

from adk.benchmarks import run_benchmark_suite
from adk.benchmarks.ablation import WithoutHypergraph, ablation_spec, base_task, code_version
from adk.benchmarks.tasks import get_benchmark_task
from adk.core.llm import set_llm_handler
from adk.mocks.agents import SimulatedAgents
from adk.mocks.scenarios import SCENARIOS
from adk.orchestrator import NeuroSymbolicOrchestrator
from tests.support.adk_sandbox import _clone_adk_env


def test_a_run_takes_the_next_free_name_also_after_an_interrupted_one(tmp_path: Path) -> None:
    results, sandboxes = tmp_path / "results", tmp_path / "sandboxes"
    (results / "03_graph_pathfinding__h_r1").mkdir(parents=True)
    (sandboxes / "03_graph_pathfinding__h_r2").mkdir(parents=True)  # interrupted: it left no result
    spec = get_benchmark_task("3")
    assert ablation_spec(spec, "h", results, sandboxes).slug == "03_graph_pathfinding__h_r3"
    first = ablation_spec(spec, "h-evo", results, sandboxes)
    assert first.slug == first.task_id == "03_graph_pathfinding__h-evo_r1" and first.prompt == spec.prompt
    assert base_task(first.task_id) == spec.task_id


def test_the_code_version_is_stable() -> None:
    assert code_version() == code_version() and len(code_version()) == 12


@pytest.mark.parametrize("wrong", [{"ablation": "other"}, {"ablation": "h", "ask_human": True}])
def test_a_wrong_ablation_is_refused_before_anything_runs(tmp_path: Path, wrong: dict) -> None:
    with pytest.raises(ValueError):
        run_benchmark_suite(task_keys=["3"], provider="mock", output_root=tmp_path, **wrong)


def test_without_h_everything_is_read_and_nothing_waits(tmp_path: Path) -> None:
    set_llm_handler(SimulatedAgents(SCENARIOS["default"]))
    orch = WithoutHypergraph(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    assert orch.run("Zbuduj Kolko i Krzyzyk z Q-Learning")["status"] == "COMPLETED"
    h = orch._project_h()
    code = sorted(v for v, x in h.vertices.items() if x.kind in ("code", "entry"))
    tests = sorted(v for v, x in h.vertices.items() if x.kind == "test")
    module = code[0]
    h.vertices[code[-1]].state = "failed"
    assert orch._waits_for(h, tests[0]) == []
    scope = orch._verification_scope(module, set(), h)
    assert set(code) <= set(scope["files"]) and set(tests) <= set(scope["tests"])
    assert set(orch._context_for(module, module)["specification"]) == {e.id.removeprefix("I:") for e in h.edges.values() if e.type == "I"}
    with_h = NeuroSymbolicOrchestrator._verification_scope(orch, module, set(), h)
    assert set(with_h["files"]) < set(scope["files"])
