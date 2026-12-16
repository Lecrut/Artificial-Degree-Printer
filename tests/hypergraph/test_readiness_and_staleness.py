"""Readiness and staleness: a module runs after the modules it uses, a test waits for its module to be verified, a failure blocks only what depends on it, results chapters wait for current results and a code change makes results stale."""

from __future__ import annotations

from pathlib import Path

from adk.hypergraph import load
from adk.hypergraph.schedule import FAILED, readiness, vertex_of
from adk.orchestration.common import _RunState
from tests.support.failed_vertex_project import _TASKS, _planned
from tests.support.game_project import _GAME, _GAME_IMPL
from tests.support.game_project import _planned as _planned_game_project
from tests.support.sample_research_project import _CONFIG, _h, _spec_orch


def _run_order(orch, tasks, fail: set[str] = frozenset()) -> list[str]:
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=tasks)
    order = []
    for _idx, task in orch._task_order(state):
        order.append(task["task_id"])
        task["status"] = "FAILED" if task["task_id"] in fail else "DONE"
        if task["task_id"] not in fail:
            vertex = orch._task_vertex(task)
            orch._set_vertex_state(vertex, "impl")
    return order


def _tasks(*pairs):
    return [{"task_id": tid, "target_node": target, "description": f"implement {target}", "status": "TODO"} for tid, target in pairs]


def test_a_code_change_after_the_experiment_makes_the_results_stale_and_reruns_them(tmp_path: Path):
    orch = _spec_orch(tmp_path)
    runs: list[str] = []
    orch._refresh_experiment_after_code = lambda node, full=False: runs.append(node)
    orch._record_data_produced()
    assert load(orch.hypergraph_path).edges["R:run"].fingerprint
    orch._ensure_fresh_results()
    assert runs == []  # nothing changed since the results were produced
    (orch.workspace_dir / "src/config.py").write_text(_CONFIG.replace("3", "5"), encoding="utf-8")
    orch._ensure_fresh_results()
    assert runs == ["src/experiment.py"]
    assert any('"DATA_STALE"' in line for line in orch.logger.events_path.read_text(encoding="utf-8").splitlines())



def test_a_write_to_the_experiment_code_makes_the_results_stale_so_chapters_wait(tmp_path: Path):
    """02 of 9.12: R4_1 changed run_experiment.py and failed without a new run; results.csv stayed `verified`, chapters
    4 and 5 went to the writer and failed on "CSV file 'results.csv' is older than Python source code"."""
    orch = _spec_orch(tmp_path)
    orch._record_data_produced()
    assert load(orch.hypergraph_path).vertices["results.csv"].state == "verified"
    coder = {"agent": "seed_coder", "task_id": "R4_1"}

    test = orch.workspace_dir / "tests" / "test_config.py"
    test.parent.mkdir(exist_ok=True)
    test.write_text("def test_x() -> None:\n    assert True\n", encoding="utf-8")
    orch._record_written("tests/test_config.py", {test: None}, {"agent": "seed_tester", "task_id": "T9"})
    assert load(orch.hypergraph_path).vertices["results.csv"].state == "verified"  # a test does not make the results

    config = orch.workspace_dir / "src/config.py"
    orch._record_written("src/config.py", {config: config.read_text(encoding="utf-8")}, coder)
    assert load(orch.hypergraph_path).vertices["results.csv"].state == "verified"  # written, but the same code

    config.write_text(_CONFIG.replace("3", "5"), encoding="utf-8")
    orch._record_written("src/config.py", {config: _CONFIG}, coder)
    assert load(orch.hypergraph_path).vertices["results.csv"].state == "stale"  # a results chapter waits on it (below)
    orch._record_data_produced()  # the experiment ran again on the new code
    assert load(orch.hypergraph_path).vertices["results.csv"].state == "verified"


def test_a_task_keeps_its_vertex_and_an_unfinished_vertex_without_a_task_is_reported(tmp_path: Path):
    """§LXVI H2: the vertex was read from the description every time (`Chapter N`), and the description grows with
    notes naming other chapters; an unfinished vertex no open task works on was noticed by nobody."""
    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction"}, {"index": 2, "title": "Wyniki", "focus": "wyniki", "role": "experiments"}]
    orch, _h = _planned_game_project(tmp_path, chapters)
    task = {"task_id": "T5", "target_node": "thesis.md", "description": "Chapter 2: the results.", "status": "TODO"}
    assert orch._task_vertex(task) == "thesis.md#ch2" and task["vertex"] == "thesis.md#ch2"
    task["description"] = "Chapter 1 says the method wins; fix the results. " + task["description"]
    assert orch._task_vertex(task) == "thesis.md#ch2"

    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[task])
    uncovered = orch._report_uncovered(state)
    assert "thesis.md#ch1" in uncovered and "game.py" in uncovered and "thesis.md#ch2" not in uncovered
    assert orch._report_uncovered(state) == uncovered  # reported once
    events = [line for line in orch.logger.events_path.read_text(encoding="utf-8").splitlines() if '"VERTEX_WITHOUT_TASK"' in line]
    assert len(events) == 1 and '"waits_for"' in events[0]

    # 03 in the mocks (10.12): the experiment's task failed on another module; it runs again once that one is verified
    state.tasks.append({"task_id": "T2", "target_node": "game.py", "vertex": "game.py", "status": "FAILED", "blamed": "thesis.md#ch1"})
    assert "game.py" not in orch._report_uncovered(state)

def test_a_module_runs_after_the_modules_it_uses_whatever_the_plan_order(tmp_path: Path):
    orch = _spec_orch(tmp_path)
    tasks = _tasks(("T1", "src/experiment.py"), ("T2", "src/config.py"), ("T3", "src/data_generator.py"))
    assert _run_order(orch, tasks) == ["T2", "T3", "T1"]


def test_a_failure_blocks_only_what_depends_on_it_and_nothing_is_lost(tmp_path: Path):
    """X1: the failed SKELETON blocked every later task on the entrypoint file, and rebuilt queues dropped them."""
    orch = _spec_orch(tmp_path)
    tasks = _tasks(("T1", "src/config.py"), ("T2", "src/data_generator.py"), ("T3", "src/config.py"))
    # the second task on the same file still runs (no block by file); once config has code, its user may run
    assert _run_order(orch, tasks, fail={"T1"}) == ["T1", "T3", "T2"]

    orch = _spec_orch(tmp_path / "again")
    tasks = _tasks(("T1", "src/config.py"), ("T2", "src/data_generator.py"), ("T3", "src/config.py"))
    assert _run_order(orch, tasks, fail={"T1", "T3"}) == ["T1", "T3"]
    assert tasks[1]["status"] == "WAITING"  # the generator waits for config, it is not dropped (the queue is never replaced, §LX)


def _code_written(h) -> None:
    for v in h.vertices.values():
        if v.kind in ("code", "entry"):
            v.state = "impl"


def test_when_a_chapter_is_written_comes_from_the_order_of_h():
    """§LXXIII.4: every chapter after the code (§LXVI.8 had it in the order of the queue only), the method and the
    results after the experiment ran; all of it as pairs of ≺ in H, read by `readiness`."""
    from adk.hypergraph.build import build_from_plan
    from tests.support.sample_research_project import _ENTRY, _GOOD

    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction"},
                {"index": 3, "title": "Metoda", "focus": "algorytm", "role": "method"}]
    h, _ = build_from_plan(_GOOD, _ENTRY, [], chapters, ["f1"])
    modules = sorted(v for v, x in h.vertices.items() if x.kind in ("code", "entry"))
    assert {(f"I:{m}", "N:thesis.md#ch1") for m in modules} <= set(h.order)
    assert ("R:run", "N:thesis.md#ch3") in h.order and ("R:run", "N:thesis.md#ch1") not in h.order
    assert readiness(h, "thesis.md#ch1") == [f"{m} has no implementation yet" for m in modules]
    _code_written(h)
    assert readiness(h, "thesis.md#ch1") == []
    assert readiness(h, "thesis.md#ch3") == ["results.csv: the experiment has not produced current results"]
    h.order.remove(("R:run", "N:thesis.md#ch3"))  # the order is H's: a pair less, one wait less
    assert readiness(h, "thesis.md#ch3") == []


def test_a_failed_module_does_not_hold_back_the_thesis():
    """§LXXIII.4: a module given up on would have kept every chapter waiting, the introduction too (the old order let
    them be written around the gap). A module using it still waits; the results chapter still waits for results."""
    from adk.hypergraph.build import build_from_plan
    from adk.hypergraph.schedule import FAILED
    from tests.support.sample_research_project import _ENTRY, _GOOD

    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel", "role": "introduction"},
                {"index": 3, "title": "Metoda", "focus": "algorytm", "role": "method"},
                {"index": 4, "title": "Wyniki", "focus": "f1", "role": "results"}]
    h, _ = build_from_plan(_GOOD, _ENTRY, [], chapters, ["f1"])
    _code_written(h)
    used = next(p for e in h.edges.values() if e.type == "I" for p in e.spec.get("uses", {}))
    h.vertices[used].state = FAILED
    assert readiness(h, "thesis.md#ch1") == []
    assert readiness(h, "thesis.md#ch3") == []  # the experiment of a failed module will not run: the method is written
    assert readiness(h, "thesis.md#ch4") == ["results.csv: the experiment has not produced current results"]
    user = next(e.id.removeprefix("I:") for e in h.edges.values() if e.type == "I" and used in e.spec.get("uses", {}))
    assert f"{used} failed; it waits for its re-plan" in readiness(h, user)


def test_a_results_chapter_waits_for_current_results():
    """01: the conclusions claimed the thesis was not confirmed while no results existed."""
    h, _ = _h()
    assert vertex_of(h, "thesis.md", "[Increment 3] Write Chapter 4 (Results) of thesis.md") == "thesis.md#ch4"
    _code_written(h)
    assert readiness(h, "thesis.md#ch4") == ["results.csv: the experiment has not produced current results"]
    assert readiness(h, "thesis.md#ch1") == []
    h.vertices["results.csv"].state = "verified"
    assert readiness(h, "thesis.md#ch4") == []


def test_a_section_of_the_results_chapter_waits_for_current_results_too():
    """11.12: only `chapter` vertices were checked; a task on one section (4.1) would run with no results.csv."""
    from adk.hypergraph.build import build_from_plan
    from tests.support.sample_research_project import _ENTRY, _GOOD

    chapters = [{"index": 1, "title": "Wstęp", "focus": "cel"},
                {"index": 4, "title": "Wyniki", "focus": "eksperyment", "sections": [{"title": "Tabela", "focus": "f1"}]}]
    h, _ = build_from_plan(_GOOD, _ENTRY, [], chapters, ["f1"])
    assert h.vertices["thesis.md#ch4.1"].kind == "section"
    _code_written(h)
    assert readiness(h, "thesis.md#ch4.1") == ["results.csv: the experiment has not produced current results"]
    h.vertices["results.csv"].state = "verified"
    assert readiness(h, "thesis.md#ch4.1") == []


def test_a_test_waits_for_its_module_to_be_verified(tmp_path: Path):
    _orch_, h = _planned(tmp_path)
    h.vertices["core.py"].state = "impl"
    assert readiness(h, "tests/test_core.py") == ["core.py is not verified yet"]
    h.vertices["core.py"].state = "verified"
    assert readiness(h, "tests/test_core.py") == []


def test_a_module_never_builds_on_a_failed_one(tmp_path: Path):
    _orch_, h = _planned(tmp_path)
    assert "config.py" in h.edges["I:core.py"].spec.get("uses", {})
    h.vertices["config.py"].state = FAILED
    assert readiness(h, "core.py") == ["config.py failed; it waits for its re-plan"]


def test_a_task_failing_for_another_vertex_is_deferred_to_it(tmp_path: Path):
    orch, h = _planned(tmp_path)
    test_task = _TASKS[2]
    blamed = orch._mark_failed({"failed_file": "core.py"}, test_task)
    assert blamed == "core.py" and h.vertices["core.py"].state == FAILED
    assert orch._waits_on_failed(test_task)


def test_the_experiment_does_not_run_while_a_module_it_runs_is_a_stub(tmp_path: Path):
    orch, _ = _planned_game_project(tmp_path)
    (orch.workspace_dir / "game.py").write_text(_GAME + "    raise NotImplementedError\n", encoding="utf-8")
    assert orch._experiment_still_stubbed() is True
    (orch.workspace_dir / "game.py").write_text(_GAME_IMPL, encoding="utf-8")
    assert orch._experiment_still_stubbed() is False
