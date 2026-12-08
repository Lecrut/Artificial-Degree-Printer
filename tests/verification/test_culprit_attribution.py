"""Whom a failure is charged to: the deepest frame in the workspace, the author of the code under test, the producer of a derived artifact, the thesis for a document finding, the module that fails the experiment."""

from __future__ import annotations

import json
from pathlib import Path
from types import SimpleNamespace

from adk.mocks import code_fixtures as fx
from adk.mocks.scenarios import config_source
from adk.orchestration.common import _RunState
from adk.orchestration.verification.attribution import _pytest_culprits, _traceback_culprit
from adk.orchestration.verification.findings import repair_findings
from adk.orchestrator import NeuroSymbolicOrchestrator
from adk.tools.verification import test_runner
from tests.support.failed_vertex_project import _CONFIG as _CONFIG_failed_vertex_project
from tests.support.failed_vertex_project import _planned
from tests.support.orchestrator_sandbox import _orch
from tests.support.planned_projects import with_plan
from tests.support.run_loop_fixtures import _orch_with_workspace
from tests.support.sample_research_project import _EXPERIMENT_IFACE, _spec_orch
from tests.support.workspace_files import _write


def _game_with_test(tmp_path: Path, test_body: str) -> NeuroSymbolicOrchestrator:
    """game.py (coder) and its test (tester), as planned: the test is a T member of game.py's I bag in H."""
    orch = _orch(tmp_path)
    with_plan(
        orch, {"game.py": '"""Game."""\n\n\ndef size() -> int:\n    """Board size."""\n'}, None,
        [{"task_id": "T10", "target_node": "tests/test_game.py", "description": "tests", "assigned_agent": "seed_tester"}],
    )
    orch._materialize_workspace_artifact(
        "game.py", {"files": [{"filename": "game.py", "content": '"""Game."""\n\nBOARD_SIZE = 9\n\n\ndef size() -> int:\n    """Board size."""\n    return BOARD_SIZE\n'}]},
        writer={"agent": "seed_coder", "task_id": "T5"},
    )
    orch._materialize_workspace_artifact(
        "tests/test_game.py",
        {"files": [{"filename": "tests/test_game.py", "content": "from game import size\n\n\ndef test_size() -> None:\n" + test_body}]},
        writer={"agent": "seed_tester", "task_id": "T10"},
    )
    return orch


_HANG = (
    "Pytest failure: Pytest: a test hung and was stopped after 20s (probably an infinite loop). Stack (newest frame first):\n"
    r'File "tests\test_figures.py", line ??? in mock_read_csv' "\n"
    r'File "tests\test_figures.py", line 53 in mock_read_csv' "\n"
    r'File "tests\test_figures.py", line 60 in test_plot'
)


def test_fast_repair_of_a_derived_artifact_goes_to_its_producer(tmp_path: Path) -> None:
    """Results go to the experiment, figures to the plotting module, the compiled thesis to thesis.md (from H)."""
    orch = _orch(tmp_path)
    plots = '"""Plots."""\n\n\ndef draw_figures() -> list:\n    """Paths."""\n'
    run = '"""Run."""\n\n\ndef main() -> None:\n    """Run."""\n'
    with_plan(orch, {"figures_of_runs.py": plots, "run.py": run}, "run.py:main", plots="figures_of_runs.py:draw_figures")

    assert orch._repair_target("figures/comparison.pdf") == "figures_of_runs.py"
    assert orch._repair_target("results.csv") == "run.py"
    assert orch._repair_target("thesis.compiled.md") == "thesis.md"


def test_verification_blames_the_side_that_breaks_the_specification(tmp_path: Path):
    """X5: the importer was blamed, the definition side never; σ decides."""
    orch = _spec_orch(tmp_path)
    (orch.workspace_dir / "src/experiment.py").write_text(_EXPERIMENT_IFACE.replace("SEEDS", "SEED_VALUE"), encoding="utf-8")
    report = orch._run_verification_step({"task_id": "T9", "target_node": "src/experiment.py"})
    assert report["status"] == "FAIL" and report["failed_file"] == "src/experiment.py"
    assert any("IMPORT_OUTSIDE_SPEC" in str(i) for i in report.get("issues", []) + report.get("errors", []) + [report])


def test_with_a_known_culprit_both_fast_repairs_go_to_its_author(tmp_path: Path):
    orch = _spec_orch(tmp_path)
    orch.enable_layer4 = False
    calls: list[str] = []
    orch._execute_builder_step = lambda task, **_kw: calls.append(task["task_id"])
    orch._repair_cycle = lambda *_a, **_k: calls.append("CYCLE") or []
    failing = {"status": "FAIL", "failed_file": "src/config.py", "failed_agent": "seed_coder",
               "issues": ["API_MISSING [src/config.py]: lacks SEEDS"], "errors": []}
    orch._run_verification_step = lambda *_a, **_k: dict(failing)
    task = {"task_id": "T2", "target_node": "src/config.py", "description": "config", "assigned_agent": "seed_coder"}
    state = _RunState(user_prompt="p", max_retries=3, multi_cycle_waves=True, tasks=[task])
    report = orch._repair_task(state, task, dict(failing), "src/config.py", "src/config.py")
    assert report["status"] == "FAIL"
    # A breach of σ keeps both fast attempts (the planner may judge the interface between them, §XIX), then one cycle.
    assert calls[:2] == ["T2_FIX1", "T2_FIX2"]


def test_a_pytest_failure_points_at_the_deepest_frame_in_the_workspace(tmp_path: Path):
    (tmp_path / "config.py").write_text(_CONFIG_failed_vertex_project, encoding="utf-8")
    issue = (
        "Pytest failure: F\n___ test_dir ___\ntests/test_config.py:4: in test_dir\n    get_results_dir()\n"
        "config.py:12: in get_results_dir\n    return self.output_path\nE   NameError: name 'self' is not defined\n=== 1 failed ==="
    )
    [f] = repair_findings([issue], tmp_path)
    assert f.symbol == "get_results_dir" and f.text == "test_dir: NameError: name 'self' is not defined"


def test_a_failed_run_is_charged_to_the_deepest_workspace_frame(tmp_path: Path) -> None:
    """E1: plots.py raised and three repairs rewrote the correct entrypoint."""
    ws = tmp_path / "ws"
    trace = (
        "Traceback (most recent call last):\n"
        '  File "<string>", line 59, in <module>\n'
        f'  File "{ws / "src" / "experiment.py"}", line 3, in run\n'
        f'  File "{ws / "src" / "plots.py"}", line 20, in plot_results\n'
        '  File "C:\\venv\\Lib\\site-packages\\matplotlib\\axes.py", line 9, in boxplot\n'
        "TypeError: unexpected keyword argument 'labels'"
    )
    assert _traceback_culprit(trace, ws) == "src/plots.py"
    assert _traceback_culprit("no traceback here", ws) is None


def test_the_defense_blames_the_thesis_for_a_document_finding_not_the_last_code_task(tmp_path: Path) -> None:
    orch, _h = _planned(tmp_path)
    orch.include_docs = True
    (orch.workspace_dir / "config.py").write_text(config_source(fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (orch.workspace_dir / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    (orch.workspace_dir / "thesis.md").write_text("# Praca\n\nWynik: \\ref_csv{no_such_file.csv}\n", encoding="utf-8")
    orch._call_agent = lambda _md, *_a, **_k: {"status": "ok", "output": {"status": "PASS", "issues": []}}
    report = orch._run_verification_step({"task_id": "R3_1", "target_node": "core.py"}, include_docs=True, is_final_gate=True)
    assert report["status"] == "FAIL" and report["failed_file"] == "thesis.md"
    # 03 of 30.11: the thesis has no vertex of its own, and the agent of the last code task was blamed (§XLVII H7).
    assert report["failed_agent"] == "seed_writer"


def test_a_failed_figures_run_fails_the_task_of_the_plots_module(tmp_path: Path) -> None:
    orch, _h = _planned(tmp_path)
    orch.include_docs = False
    (orch.workspace_dir / "config.py").write_text(config_source(fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (orch.workspace_dir / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    orch._call_agent = lambda _md, *_a, **_k: {"status": "ok", "output": {"status": "PASS", "issues": []}}
    task = {"task_id": "R3_1", "target_node": "config.py"}  # the entrypoint of this plan is core.py
    orch._last_experiment_error = "Traceback (most recent call last):\n  File \"config.py\", line 3, in plots\nValueError: boom"
    assert orch._run_verification_step(task, include_docs=False)["status"] == "PASS"  # config.py is not the plots module
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    orch.blueprint_path.write_text(json.dumps({**blueprint, "plots": "config.py:make_figures"}), encoding="utf-8")
    report = orch._run_verification_step(task, include_docs=False)
    assert report["status"] == "FAIL" and "boom" in json.dumps(report)


def test_metrics_that_measure_nothing_fail_any_module_the_experiment_runs_and_the_defense(tmp_path: Path) -> None:
    """02 of 28.11: the detector's repair turned the proposed method's scores into zeros after the entrypoint was
    verified; only the entrypoint's task checked, and the defense did not (§XLII.3.1)."""
    orch, h = _planned(tmp_path)
    orch.include_docs = False
    (orch.workspace_dir / "config.py").write_text(config_source(fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (orch.workspace_dir / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    (orch.workspace_dir / "results.csv").write_text("method,metric,value,std_dev,n_runs\nproposed,win_rate,0.0,0.0,400\n", encoding="utf-8")
    orch._call_agent = lambda _md, *_a, **_k: {"status": "ok", "output": {"status": "PASS", "issues": []}}
    assert h.edges["R:run"].members.get("config.py") in ("P", "C")
    module = orch._run_verification_step({"task_id": "R5_1", "target_node": "config.py"}, include_docs=False)
    assert module["status"] == "FAIL" and "measures nothing" in json.dumps(module)
    defense = orch._run_verification_step({"task_id": "FINAL", "target_node": "core.py"}, include_docs=False, is_final_gate=True)
    assert defense["status"] == "FAIL" and defense["failed_file"] == "core.py"
    # The figures only read the results: 01 of 1.12 sent three repairs to `figures.py` for them (§LIII S7).
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    orch.blueprint_path.write_text(json.dumps({**blueprint, "plots": "config.py:make_figures"}), encoding="utf-8")
    figures = orch._run_verification_step({"task_id": "R6_2", "target_node": "config.py"}, include_docs=False)
    assert "measures nothing" not in json.dumps(figures)


def test_a_finding_about_code_goes_to_its_module_and_a_pointer_finding_to_the_writer(tmp_path: Path) -> None:
    """02 of 28.11: "Remove the unused ERROR_COLOR parameter from plots.py" was sent to the writer on thesis.md, and the
    writer pasted LaTeX into the thesis (§XLII.3.6). 2026-11-16: "Symbol 'CONFIG' not found in 'config.py'" went to the
    coder, though the pointer is the writer's (X6). Since §LX the module's finding fails it for the re-plan."""
    orch, _h = _planned(tmp_path)
    (orch.workspace_dir / "plot_results.py").write_text("def generate_plots() -> None:\n    pass\n", encoding="utf-8")
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wstęp\nTekst.\n", encoding="utf-8")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=False)
    added = orch._route_audit(state, {"pytest_status": "PASS", "csv_columns": ["method"], "trigger_issues": [
        "Remove the unused ERROR_COLOR parameter from plot_results.py to eliminate lint warnings.",
        "Symbol 'ERROR_COLOR' not found in 'plot_results.py'",
    ]}, 1)
    assert orch._project_h().vertices["plot_results.py"].state == "failed"
    [thesis_task] = [t for t in state.tasks if t["task_id"] in added]
    assert thesis_task["assigned_agent"] == "seed_writer" and "Symbol 'ERROR_COLOR'" in thesis_task["description"]
    assert "Remove the unused" not in thesis_task["description"]


def test_audit_routes_lint_error_to_the_file_that_failed(tmp_path: Path):
    orch = _orch_with_workspace(tmp_path, {"plot_results.py": "X = 1\n", "core.py": "Y = 1\n"})
    ws = str(orch.workspace_dir).replace("/", "\\")
    err = (
        "Ruff lint failure: F841 Local variable `plot_df` is assigned to but never used\n"
        f"  --> {ws}\\plot_results.py:17:9\n"
    )
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=False)
    orch._route_audit(state, {"pytest_status": "FAIL", "pytest_errors": [err]}, 1)
    # No plan to re-plan from: the file's author gets the errors as a task of its own.
    assert [(t["target_node"], t["assigned_agent"]) for t in state.tasks] == [("plot_results.py", "seed_coder")]


def test_audit_redirects_derived_artifact_to_its_producer(tmp_path: Path):
    orch = _orch_with_workspace(
        tmp_path,
        {
            "core.py": "def run():\n    import csv\n    open('results.csv', 'w').write('a')\n",
            "results.csv": "method,metric,value\n",
        },
    )
    with_plan(orch, {"core.py": '"""Core."""\n\n\ndef run() -> None:\n    """Run."""\n'}, "core.py:run")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=False)
    orch._route_audit(state, {"pytest_status": "FAIL", "pytest_errors": ['File "results.csv", line 1\n  bad']}, 1)
    assert orch._project_h().vertices["core.py"].state == "failed"
    assert "results.csv" not in {t["target_node"] for t in state.tasks}


def test_import_failure_caused_by_a_sibling_is_not_this_files_error(tmp_path: Path) -> None:
    ws = tmp_path / "ws"
    _write(ws, "src/__init__.py", "from . import env\n")
    _write(ws, "src/env.py", "def broken(:\n")
    _write(ws, "src/learner.py", "X = 1\n")

    res = test_runner.run_isolated_tests(ws, verification_dir=tmp_path / "none", scope={"files": ["src/learner.py"], "tests": []})

    assert res["status"] == "PASS", res["errors"]
    assert any("src/env.py" in note for note in res["out_of_scope"])


def test_a_wrong_result_goes_to_the_author_of_the_code_under_test(tmp_path: Path) -> None:
    """2026-11-14: a failed assertion was charged to the test file (named first by pytest); 77 repairs went to
    the tester while the bug was in the module. The module under test is read from H (the test's I bag)."""
    orch = _game_with_test(tmp_path, "    assert size() == 10\n")

    report = orch._run_verification_step(
        {"task_id": "T10", "target_node": "tests/test_game.py", "assigned_agent": "seed_tester"}, include_docs=False
    )

    assert report["status"] == "FAIL"
    assert report["failed_file"] == "game.py"
    assert report["failed_agent"] == "seed_coder"


def test_a_test_misusing_the_api_is_returned_to_the_tester_at_once(tmp_path: Path) -> None:
    """A test that calls the planned API wrongly never reaches the coder's verification: run on the stubs it fails
    for a reason of its own, and the write goes back to the tester (Φ_I.4)."""
    import pytest

    from adk.orchestration.common import MaterializationError

    with pytest.raises(MaterializationError, match="TEST_INVALID_ON_STUBS"):
        _game_with_test(tmp_path, "    assert size(3) == 9\n")


def test_explicit_path_never_routes_to_a_file_whose_name_merely_contains_it(tmp_path: Path) -> None:
    """2026-11-13: T4 on `tictoc_config.py` was sent to `config.py` by a substring match in the description."""
    import pytest

    orch = _orch(tmp_path)
    with_plan(orch, {"config.py": '"""Config."""\nSEED: int = 1\n'})

    assert orch._resolve_target_node(
        "tictoc_config.py", task={"description": "Moduł konfiguracji `tictoc_config.py` z klasą Config"}
    ) == ("tictoc_config.py", "tictoc_config.py")
    # A label that is not a path, whose description names no planned file: an error, never `config.py`.
    with pytest.raises(ValueError):
        orch._resolve_target_node("v9", task={"description": "Uzupełnij tictoc_config.py."})


def test_hung_test_is_charged_to_the_file_of_the_newest_frame():
    assert _pytest_culprits(_HANG) == [("tests/test_figures.py", False)]
    in_code = _HANG.replace(r'File "tests\test_figures.py", line ??? in mock_read_csv', 'File "figures.py", line 9 in plot')
    assert _pytest_culprits(in_code) == [("figures.py", False)]


_TEST_ONLY = (
    "Pytest failure:\n_____ test_learn _____\ntests/test_agent.py:41: in test_learn\n    assert s in [tuple(x) for x in q]\n"
    "E   {exc}\n"
)


def test_an_exception_raised_in_the_test_frame_alone_is_the_tests_unless_it_is_a_failed_assertion():
    """§XXX P6, 01 of 2026-11-25: `state1 in [tuple(s) ...]` raised `ValueError` in the test and six repairs of the
    correct module followed. Only a failed assertion (`E   assert a == b`) or `Failed` is a wrong result of the code."""
    for exc in ("ValueError: The truth value of an array is ambiguous", "IndexError: index 2 is out of bounds", "KeyError: 3"):
        assert _pytest_culprits(_TEST_ONLY.format(exc=exc)) == [("tests/test_agent.py", False)], exc
    for exc in ("assert 9 == 10", "AssertionError: wrong", "Failed: DID NOT RAISE"):
        assert _pytest_culprits(_TEST_ONLY.format(exc=exc)) == [("tests/test_agent.py", True)], exc
    in_code = _TEST_ONLY.format(exc="IndexError: index 2 is out of bounds").replace(
        "E   Index", "agent.py:42: in act\n    q[i]\nE   Index"
    )
    assert _pytest_culprits(in_code) == [("agent.py", True)]  # a frame below the test: the code raised


def _pair(module_state: str, history: list[dict], test_state: str = "written", test_history: list[dict] | None = None) -> SimpleNamespace:
    mod = SimpleNamespace(state=module_state, history=history)
    return SimpleNamespace(
        vertices={"agent.py": mod, "tests/test_agent.py": SimpleNamespace(state=test_state, history=test_history or [])},
        owner_of=lambda rel: rel,
    )


def _failure(version: str, exc: str = "IndexError: index 2 is out of bounds for axis 0 with size 2") -> dict:
    return {"task_id": "R1_2", "version": version, "issues": [
        f"Pytest failure:\ntests/test_agent.py:35: in test_act\nagent.py:42: in act\nE   {exc}"
    ]}


def test_a_test_is_suspect_when_its_error_survives_two_versions_of_a_module_that_never_passed():
    from adk.orchestration.verification.attribution import _suspect_test

    assert _suspect_test(_pair("failed", [_failure("a1"), _failure("b2")]), "agent.py", "tests/test_agent.py")
    assert not _suspect_test(_pair("failed", [_failure("a1"), _failure("a1")]), "agent.py", "tests/test_agent.py")  # same code twice: not a rewrite
    assert not _suspect_test(_pair("failed", [_failure("a1"), _failure("b2", "KeyError: 1")]), "agent.py", "tests/test_agent.py")  # a new error each time
    assert not _suspect_test(_pair("failed", [_failure("a1")]), "agent.py", "tests/test_agent.py")
    assert not _suspect_test(_pair("failed", [_failure("a1"), _failure("b2")], "verified"), "agent.py", "tests/test_agent.py")
    assert _suspect_test(_pair("verified", []), "agent.py", "tests/test_agent.py")  # the old rule (§XIV Q2) stays


def test_a_test_whose_error_survives_two_rewrites_of_the_test_is_not_the_suspect_even_against_a_verified_module():
    """§XXXVI: 01, 2026-11-26: the correct `test_get_legal_actions_terminated_game` was rewritten fifteen times
    against `environment.py`, which was `verified` (it compiled) and never set `_terminated`."""
    from adk.orchestration.verification.attribution import _suspect_test

    twice = [_failure("t1", "assert 2 == 0"), _failure("t2", "assert 2 == 0")]
    assert not _suspect_test(_pair("verified", [], test_history=twice), "agent.py", "tests/test_agent.py")
    assert not _suspect_test(_pair("failed", [_failure("a1"), _failure("b2")], test_history=twice), "agent.py", "tests/test_agent.py")
    assert _suspect_test(_pair("verified", [], test_history=twice[:1]), "agent.py", "tests/test_agent.py")  # one failed version: still new
    assert _suspect_test(_pair("verified", [], test_history=[twice[0], _failure("t2", "assert 3 == 0")]), "agent.py", "tests/test_agent.py")  # a different error each time


def test_every_verdict_remembered_on_a_vertex_carries_the_version_of_its_file(tmp_path: Path) -> None:
    orch = _game_with_test(tmp_path, "    assert size() == 9\n")
    orch._remember_verdict("game.py", "T5", ["Pytest failure: x"])
    first = orch._project_h().vertices["game.py"].history[-1]["version"]
    (orch.workspace_dir / "game.py").write_text('"""Game."""\n\n\ndef size() -> int:\n    """Board size."""\n    return 8\n', encoding="utf-8")
    orch._remember_verdict("game.py", "T5", ["Pytest failure: x"])
    assert first and orch._project_h().vertices["game.py"].history[-1]["version"] != first


def test_a_failure_called_directly_by_the_test_says_the_test_may_be_wrong(tmp_path: Path) -> None:
    (tmp_path / "tests").mkdir()
    (tmp_path / "agent.py").write_text("def act(q, moves):\n    return [q[i] for i in moves]\n", encoding="utf-8")
    (tmp_path / "tests/test_agent.py").write_text("def test_a():\n    act([0.5, 0.0], [0, 2])\n", encoding="utf-8")
    issue = ("Pytest failure:\n_____ test_a _____\ntests/test_agent.py:2: in test_a\n    act([0.5, 0.0], [0, 2])\n"
             "agent.py:2: in act\n    return [q[i] for i in moves]\nE IndexError: index 2 is out of bounds\n")
    [finding] = repair_findings([issue], tmp_path)
    assert finding.file == "agent.py" and "called directly by the test at tests/test_agent.py:2 (`act([0.5, 0.0], [0, 2])`)" in finding.text


def test_a_failing_test_file_is_the_testers_even_when_the_coder_was_its_last_writer(tmp_path: Path) -> None:
    """§XXXI P1, 01 of 2026-11-25: the repair of `tests/test_game.py` went to `seed_coder` three times and was refused three
    times ("test files belong to the tester"); the tester was never asked. The agent follows the file, not `last_writer`."""
    orch = _game_with_test(tmp_path, '    if size() == 9:\n        raise ValueError("the test breaks itself")\n    assert size() > 0\n')
    orch._project_h().vertices["tests/test_game.py"].last_writer = {"agent": "seed_coder", "task_id": "T5"}

    report = orch._run_verification_step(
        {"task_id": "T5", "target_node": "game.py", "assigned_agent": "seed_coder"}, include_docs=False
    )

    assert report["status"] == "FAIL" and report["failed_file"] == "tests/test_game.py"
    assert report["failed_agent"] == "seed_tester"


def test_a_not_callable_parameter_is_charged_to_the_caller_that_passed_it(tmp_path: Path) -> None:
    """§XXXVII.2: `evaluator.py` called its parameter `opponent(env)`; `experiment.py` passed an object without `__call__`."""
    ws = tmp_path / "ws"
    (ws / "src").mkdir(parents=True)
    (ws / "src" / "evaluator.py").write_text("def evaluate(env, opponent):\n    action = opponent(env)\n    return action\n", encoding="utf-8")
    (ws / "src" / "experiment.py").write_text("def run():\n    evaluate(1, object())\n", encoding="utf-8")
    trace = (
        "Traceback (most recent call last):\n"
        f'  File "{ws / "src" / "experiment.py"}", line 2, in run\n    evaluate(1, object())\n'
        f'  File "{ws / "src" / "evaluator.py"}", line 2, in evaluate\n    action = opponent(env)\n'
        "TypeError: 'RandomAgent' object is not callable"
    )
    assert _traceback_culprit(trace, ws) == "src/experiment.py"
    # The called name is not a parameter: the function itself is wrong.
    (ws / "src" / "evaluator.py").write_text("def evaluate(env, opponent):\n    helper = 3\n    action = helper(env)\n", encoding="utf-8")
    own = trace.replace("line 2, in evaluate\n    action = opponent(env)", "line 3, in evaluate\n    action = helper(env)")
    assert _traceback_culprit(own, ws) == "src/evaluator.py"


def test_a_hung_test_is_charged_to_the_code_the_test_called_not_to_the_newest_frame() -> None:
    """§XXXVII.7: the loop was in `trainer.py`, the newest frame happened to be `environment.py:__init__`."""
    hang = (
        "Pytest failure: Pytest: a test hung and was stopped after 20s (probably an infinite loop). Stack (newest frame first):\n"
        'File "environment.py", line 18 in __init__\n'
        'File "trainer.py", line 40 in train_agent\n'
        r'File "tests\test_trainer.py", line 12 in test_train' "\n"
        r'File "C:\venv\Lib\site-packages\_pytest\python.py", line 1 in pytest_pyfunc_call'
    )
    assert _pytest_culprits(hang) == [("trainer.py", False)]


def test_every_workspace_file_of_a_traceback_is_named(tmp_path: Path) -> None:
    from adk.orchestration.verification.attribution import _traceback_files

    ws = tmp_path / "ws"
    trace = f'  File "{ws / "a.py"}", line 3, in f\n  File "{ws / "src" / "b.py"}", line 9, in g\n  File "C:\\lib\\x.py", line 1, in h\n'
    assert _traceback_files(trace, ws) == {"a.py", "src/b.py"}


def test_a_frame_outside_the_project_is_nobodys_culprit() -> None:
    """01 of 27.11: `R3_2` was charged to `Lib/unittest/mock.py` and the repair went nowhere."""
    nl = chr(10)
    issue = nl.join([
        "Pytest failure:", "___ test_x ___", "tests/test_pipeline.py:53: in test_x", "    mock.assert_called_once()",
        "C:/Python313/Lib/unittest/mock.py:950: in assert_called_once", "    raise AssertionError(msg)", "E   AssertionError: Called 0 times.",
    ])
    assert _pytest_culprits(issue) == [("tests/test_pipeline.py", True)]


def test_a_missing_name_the_plan_promises_the_neighbour_is_the_neighbours_fault() -> None:
    from adk.hypergraph import Edge, Hypergraph
    from adk.orchestration.verification.attribution import _neighbour_behind_plan

    h = Hypergraph({}, {"I:evaluator.py": Edge("I:evaluator.py", "I", {}, spec={"symbols": {"evaluate_match": {}, "compute_baseline_stats": {}}})})
    issue = "Import contract violation: experiment.py imports compute_baseline_stats from evaluator.py, which that module does not define. Available in evaluator.py: x."
    assert _neighbour_behind_plan(h, issue) == "evaluator.py"
    assert _neighbour_behind_plan(h, issue.replace("compute_baseline_stats", "invented_name")) is None  # the importer invented it


def test_results_a_failed_run_left_on_disk_are_not_judged_for_zeros(tmp_path: Path) -> None:
    """03 of 29.11: the run was refused for duplicate rows, yet `weighted_a_star.py` failed three times on a zero read
    from the results.csv that refused run left behind."""
    orch, _h = _planned(tmp_path)
    orch.include_docs = False
    (orch.workspace_dir / "config.py").write_text(config_source(fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (orch.workspace_dir / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    (orch.workspace_dir / "results.csv").write_text("method,metric,value,std_dev,n_runs\nproposed,win_rate,0.0,0.0,400\n", encoding="utf-8")
    orch._call_agent = lambda _md, *_a, **_k: {"status": "ok", "output": {"status": "PASS", "issues": []}}
    orch._last_experiment_error = "results.csv has several rows for proposed+win_rate."
    report = orch._run_verification_step({"task_id": "D1_1", "target_node": "config.py"}, include_docs=False)
    assert "measures nothing" not in json.dumps(report)


def test_the_entrypoint_fails_while_a_method_of_the_hypothesis_is_no_method_of_the_results(tmp_path: Path) -> None:
    """B4 (audit of 7.12): the hypothesis stayed undecided in 01 and 02 and no task was asked to change anything."""
    orch, _h = _planned(tmp_path)
    orch.include_docs = False
    (orch.workspace_dir / "config.py").write_text(config_source(fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (orch.workspace_dir / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    (orch.workspace_dir / "results.csv").write_text(
        "method,metric,value,std_dev,n_runs\nqlearning,win_rate,0.8,0.1,5\nrandom,win_rate,0.3,0.1,5\n", encoding="utf-8"
    )
    orch._call_agent = lambda _md, *_a, **_k: {"status": "ok", "output": {"status": "PASS", "issues": []}}
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    hypothesis = {"method": "QLearningAgent", "baseline": "random", "metric": "win_rate", "better": "higher"}
    orch.blueprint_path.write_text(json.dumps({**blueprint, "metrics": ["win_rate"], "hypothesis": hypothesis}), encoding="utf-8")
    task = {"task_id": "T2", "target_node": "core.py"}  # the entrypoint of this plan
    report = orch._run_verification_step(task, include_docs=False)
    assert report["status"] == "FAIL" and "Method 'QLearningAgent' of the plan's hypothesis" in json.dumps(report)
    orch.blueprint_path.write_text(json.dumps({**blueprint, "metrics": ["win_rate"], "hypothesis": {**hypothesis, "method": "qlearning"}}), encoding="utf-8")
    assert "of the plan's hypothesis" not in json.dumps(orch._run_verification_step(task, include_docs=False))


def test_a_run_over_the_time_limit_is_the_parameters_modules_not_where_its_stack_stood(tmp_path: Path) -> None:
    """02 of 7.12: the module in the stack was told to cut the workload by 10x and capped it with `_LOCAL` constants."""
    from adk.tools.building.experiment_runner import EXPERIMENT_TIMED_OUT

    orch, _h = _planned(tmp_path)
    orch.include_docs = False
    (orch.workspace_dir / "config.py").write_text(config_source(fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (orch.workspace_dir / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    orch._call_agent = lambda _md, *_a, **_k: {"status": "ok", "output": {"status": "PASS", "issues": []}}
    orch._last_experiment_error = f"{EXPERIMENT_TIMED_OUT} 180s. The run was here when the limit came:\n  File \"core.py\", line 9, in train"
    task = {"task_id": "T2", "target_node": "core.py"}  # the entrypoint of this plan
    assert orch._run_verification_step(task, include_docs=False)["failed_file"] == "core.py"  # no parameters module declared
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    orch.blueprint_path.write_text(json.dumps({**blueprint, "parameters": "config.py"}), encoding="utf-8")
    assert orch._run_verification_step(task, include_docs=False)["failed_file"] == "config.py"
