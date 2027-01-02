"""Guards against a false `verified`: a test without assertions, a function that promises a value and never returns, stubs that are not stubs, degenerate and unmeasured metrics."""

from __future__ import annotations

from pathlib import Path

from adk.hypergraph.oracles import (
    assertionless_tests,
    functions_without_return,
    magic_numbers,
    static_defects,
)
from adk.hypergraph.validate import code_violations
from adk.orchestration.common import _degenerate_metrics
from tests.support.failed_vertex_project import _planned

_ENTRY = (
    '"""Runs the experiment; writes results.csv with win_rate."""\n\n\ndef run() -> None:\n    """Writes the rows."""\n    ...\n'
)


_BASE_AND_NOOP = '''
class Agent:
    def act(self, obs) -> int:
        raise NotImplementedError

    def update(self, r: float) -> None:
        raise NotImplementedError


class RandomAgent(Agent):
    def act(self, obs) -> int:
        return 0

    def update(self, r: float) -> None:
        pass
'''


def test_only_an_unmeasured_declared_metric_blocks(tmp_path: Path) -> None:
    """K6: a measured but undeclared metric blocked the final gate although documented as non-blocking; `F1` ≠ `f1`."""
    from adk.orchestration import agent_texts as texts
    from adk.orchestration.common import _declared_vs_measured_metrics

    (tmp_path / "results.csv").write_text("method,metric,value\na,f1,1\na,auc,1\n", encoding="utf-8")
    findings = _declared_vs_measured_metrics(["F1", "recall"], tmp_path)
    assert texts.metric_not_measured("F1") not in findings
    assert texts.metric_not_measured("recall") in findings and texts.metric_not_declared("auc") in findings


def test_the_methods_of_the_hypothesis_are_compared_with_the_methods_measured(tmp_path: Path) -> None:
    """B4 (audit of 7.12): the hypothesis said `RandomSubspaceEnsemble`, results.csv wrote `random_subspace`."""
    from adk.hypergraph import code_violations
    from adk.orchestration.common import _declared_methods_not_measured

    hypothesis = {"method": "RandomSubspaceEnsemble", "baseline": "isolation_forest", "metric": "auc", "better": "higher"}
    assert _declared_methods_not_measured(hypothesis, tmp_path) == []  # nothing measured yet
    (tmp_path / "results.csv").write_text("method,metric,value\nrandom_subspace,auc,0.9\nisolation_forest,auc,0.8\n", encoding="utf-8")
    [finding] = _declared_methods_not_measured(hypothesis, tmp_path)
    assert "'RandomSubspaceEnsemble'" in finding and "isolation_forest, random_subspace" in finding
    assert _declared_methods_not_measured({**hypothesis, "method": "random_subspace"}, tmp_path) == []

    entry = '"""Runs it."""\n\n\ndef run() -> None:\n    """Writes `auc` for random_subspace and isolation_forest."""\n    ...\n'
    found = code_violations({"exp.py": entry}, "exp.py:run", None, ["auc"], ["random_subspace", "isolation_forest", "Isolation_Forest"])[1]
    assert [v.detail.split("`")[1] for v in found if v.rule == "METHOD_NOT_IN_ENTRYPOINT"] == ["Isolation_Forest"]  # spelled exactly


def test_declared_metrics_are_compared_with_what_was_measured(tmp_path: Path):
    from adk.orchestrator import _declared_vs_measured_metrics

    (tmp_path / "results.csv").write_text(
        "method,metric,value\nproposed,win_rate,0.6\nproposed,episode_length,7\n", encoding="utf-8"
    )
    findings = _declared_vs_measured_metrics(["win_rate", "draw_rate"], tmp_path)
    assert any("'draw_rate'" in f and "was not measured" in f for f in findings)
    assert any("'episode_length'" in f and "not declared" in f for f in findings)
    assert not any("'win_rate'" in f for f in findings)
    # Before the experiment has run there is nothing to compare yet.
    assert _declared_vs_measured_metrics(["win_rate"], tmp_path / "empty") == []


def test_degenerate_metric_is_zero_without_spread_over_several_runs(tmp_path: Path):
    (tmp_path / "results.csv").write_text(
        "method,metric,value,std_dev,n_runs\n"
        "q,win_rate,0.0,0.0,3\nq,td_error,0.14,0.0,3\nq,draws,0.0,0.0,1\nq,loss,0.0,0.2,3\n",
        encoding="utf-8",
    )
    assert _degenerate_metrics(tmp_path) == [
        "Metric 'win_rate' is exactly 0 in every run (std_dev 0): the experiment measures nothing. Find the cause in "
        "the modules the experiment uses (a game that never ends, an agent that never learns, a value that is never "
        "updated) and fix it there, not by changing how the number is written."
    ]


def test_zeros_without_n_runs_are_degenerate_and_equal_values_are_no_comparison(tmp_path: Path):
    """02 of 1.12: F1, sensitivity and FPR 0.0 ± 0 for both methods, no `n_runs` column. The check skipped every row
    and the writer was told `ensemble > zscore`, so it wrote that the method wins (§LIII)."""
    from adk.orchestration.building.writer_context import results_view

    (tmp_path / "results.csv").write_text(
        "method,metric,value,std_dev\nensemble,F1_score,0.0,0.0\nzscore,F1_score,0.0,0.0\n", encoding="utf-8"
    )
    assert [f.split(" is ")[0] for f in _degenerate_metrics(tmp_path)] == ["Metric 'F1_score'"]
    [comparison] = results_view(tmp_path, ["results.csv"])["results"]["comparisons"]
    assert comparison["within_spread"] is True


def test_every_declared_metric_is_named_in_the_entrypoint_interface():
    plan = {"run.py": _ENTRY}
    rules = {v.rule for v in code_violations(plan, "run.py:run", "", ["win_rate", "mean_td_error"])[1]}
    assert "METRIC_NOT_IN_ENTRYPOINT" in rules
    messages = [str(v) for v in code_violations(plan, "run.py:run", "", ["win_rate", "mean_td_error"])[1]]
    assert any("mean_td_error" in m for m in messages) and not any("`win_rate`" in m for m in messages)
    assert "METRIC_NOT_IN_ENTRYPOINT" not in {v.rule for v in code_violations(plan, "run.py:run", "", ["win_rate"])[1]}


def test_abstract_base_methods_and_a_noop_update_are_not_stubs():
    from adk.hypergraph.oracles import stub_functions

    assert stub_functions(_BASE_AND_NOOP) == []


def test_real_stubs_stay_stubs():
    from adk.hypergraph.oracles import stub_functions

    only_stubs = _BASE_AND_NOOP.replace("return 0", "raise NotImplementedError")
    assert stub_functions(only_stubs) == ["RandomAgent.act", "RandomAgent.update"]
    assert stub_functions("class A:\n    def f(self) -> None:\n        pass\n    def g(self) -> int:\n        ...\n") == ["A.f", "A.g"]
    assert stub_functions("class A:\n    def f(self) -> None:\n        pass\n    def g(self) -> int:\n        return 1\n") == []
    assert stub_functions("def f() -> None:\n    pass\n") == ["f"]


def test_a_test_of_comments_only_checks_nothing():
    src = "def test_a():\n    x = 1\n    # assert x\n\ndef test_b():\n    assert 1\n"
    assert assertionless_tests(src) == ["test_a"]


def test_every_kind_of_check_counts_as_an_assertion():
    src = (
        "import pytest\nimport numpy as np\n\n"
        "def _check(v):\n    assert v\n\n"
        "def test_raises():\n    with pytest.raises(ValueError):\n        int('x')\n\n"
        "def test_approx():\n    pytest.approx(1.0)\n\n"
        "def test_numpy():\n    np.testing.assert_allclose(1, 1)\n\n"
        "def test_helper():\n    _check(1)\n\n"
        "class TestK:\n    def test_m(self):\n        self.assertEqual(1, 1)\n"
    )
    assert assertionless_tests(src) == []


def test_a_nested_function_does_not_make_a_test_check_something():
    assert assertionless_tests("def test_a():\n    def inner():\n        assert 1\n") == ["test_a"]


def test_a_function_promising_a_value_without_return_is_found():
    src = "def f(n: int) -> int:\n    for _ in range(n):\n        pass\n"
    assert functions_without_return(src) == ["f"]


def test_functions_that_legitimately_have_no_return_value_pass():
    src = (
        "from abc import abstractmethod\nfrom typing import Iterator, NoReturn\n\n"
        "def none() -> None:\n    x = 1\n\n"
        "def untyped(n):\n    x = n\n\n"
        "def gen() -> Iterator[int]:\n    yield 1\n\n"
        "def fails() -> int:\n    x = 1\n    raise ValueError(x)\n\n"
        "def never() -> NoReturn:\n    x = 1\n\n"
        "def stub() -> int:\n    ...\n\n"
        "def nested() -> int:\n    def inner() -> int:\n        return 1\n    return inner()\n\n"
        "class A:\n    @abstractmethod\n    def m(self) -> int:\n        x = 1\n\n"
        "    def n(self) -> int:\n        return 2\n"
    )
    assert functions_without_return(src) == []


def test_a_return_only_in_a_nested_function_does_not_count():
    src = "def f() -> int:\n    def inner() -> int:\n        return 1\n    inner()\n"
    assert functions_without_return(src) == ["f"]


def test_static_defects_judge_by_the_kind_of_the_vertex(tmp_path: Path):
    orch, h = _planned(tmp_path)
    (orch.workspace_dir / "tests").mkdir()
    (orch.workspace_dir / "tests/test_core.py").write_text("def test_a():\n    pass\n", encoding="utf-8")
    (orch.workspace_dir / "config.py").write_text("def f() -> int:\n    x = 1\n", encoding="utf-8")
    assert [v.rule for v in static_defects(orch.workspace_dir, "tests/test_core.py", h)] == ["TEST_NO_ASSERTIONS"]
    assert [v.rule for v in static_defects(orch.workspace_dir, "config.py", h)] == ["FUNCTION_NEVER_RETURNS"]
    assert static_defects(orch.workspace_dir, "unplanned.py", h) == []


def test_static_defects_ignore_a_file_that_does_not_parse(tmp_path: Path):
    orch, h = _planned(tmp_path)
    (orch.workspace_dir / "config.py").write_text("def f(:\n", encoding="utf-8")
    assert static_defects(orch.workspace_dir, "config.py", h) == []


_MAGIC = '''import math

N_STEPS = 10_000
SEEDS = [0, 1, 2]
WEIGHTS: tuple[float, ...] = (1.0, 1.5)


class Agent:
    GAMMA = 0.95

    def learn(self, steps: int = 500) -> float:
        total = 0.0
        for step in range(N_STEPS):
            total += math.sqrt(step) ** 2 - 1 + step ** 0.5
        return round(total * 0.1, 3)
'''


def test_every_number_in_project_code_has_a_name():
    """§XLI.5 B2: whether an agent learns in 10 steps or in 10 000 is a decision the thesis cites and a redesign may
    change. Constants (also lists, tuples, class constants), 0, 1, -1 and the exponents 2 and 0.5 stay; the rest is reported."""
    assert magic_numbers(_MAGIC) == ["line 11: 500", "line 15: 0.1", "line 15: 3"]


def test_numbers_of_a_module_are_facts_for_the_auditor_not_a_refusal(tmp_path: Path):
    """B2 (audit of 7.12): 01 of 6.12 was refused for a table of board lines, `TUNED_ALPHA = 0.3` passed. The write is
    not refused; the auditor gets the numbers and the module's numeric constants and judges which are settings."""
    from adk.orchestration.verification.code_audit import numbers_outside_parameters

    orch, h = _planned(tmp_path)
    source = "ALPHA = 0.5\n\n\ndef scaled(x: float) -> float:\n    return x * 7\n"
    (orch.workspace_dir / "config.py").write_text(source, encoding="utf-8")
    assert static_defects(orch.workspace_dir, "config.py", h) == []
    assert numbers_outside_parameters(source) == ["line 5: 7", "line 1: ALPHA = 0.5"]


_DETECTOR_IFACE = '"""Detector."""\n\nTHRESHOLD = 3.0\n\n\ndef detect(signal: list[float]) -> list[bool]:\n    """Flags the samples above THRESHOLD."""\n    ...\n\n\ndef log(signal: list[float]) -> None:\n    """Prints the signal."""\n    ...\n'
_DETECTOR = '"""Detector."""\n\nTHRESHOLD = 3.0\n\n\ndef detect(signal: list[float]) -> list[bool]:\n    """Flags the samples above THRESHOLD."""\n    return [x > THRESHOLD for x in signal]\n\n\ndef log(signal: list[float]) -> None:\n    """Prints the signal."""\n    print(signal)\n'


def test_tests_that_pass_for_an_implementation_doing_nothing_are_refused(tmp_path: Path):
    """02 of 28.11: nine tests of the proposed detector checked shape, type and clean input only; a detector returning
    `False` everywhere passed them all and scored 0 (§XLII.3.2)."""
    from adk.hypergraph.oracles import vacuous_tests
    from tests.support.orchestrator_sandbox import _orch
    from tests.support.planned_projects import with_plan

    orch = _orch(tmp_path)
    tasks = [{"task_id": "T2", "target_node": "tests/test_detector.py", "description": "tests", "assigned_agent": "seed_tester"}]
    h = with_plan(orch, {"detector.py": _DETECTOR_IFACE}, None, tasks)
    (orch.workspace_dir / "detector.py").write_text(_DETECTOR, encoding="utf-8")
    (orch.workspace_dir / "tests").mkdir(exist_ok=True)
    test = orch.workspace_dir / "tests" / "test_detector.py"
    header = "from detector import detect, log\n\n\n"
    shape_only = "def test_shape():\n    assert len(detect([1.0, 9.0])) == 2\n\n\ndef test_clean():\n    assert not any(detect([0.0, 0.5]))\n"
    test.write_text(header + shape_only, encoding="utf-8")
    [finding] = vacuous_tests(orch.workspace_dir, "tests/test_detector.py", h)
    assert finding.rule == "TEST_VACUOUS" and "detector.py" in finding.detail
    test.write_text(header + shape_only + "\n\ndef test_spike():\n    assert detect([0.0, 9.0]) == [False, True]\n", encoding="utf-8")
    assert vacuous_tests(orch.workspace_dir, "tests/test_detector.py", h) == []
    test.write_text(header + "def test_log():\n    assert log([1.0]) is None\n", encoding="utf-8")
    assert vacuous_tests(orch.workspace_dir, "tests/test_detector.py", h) == []  # nothing was neutralized: no verdict


def test_a_planned_signature_with_a_literal_default_breaks_the_plan():
    interfaces = {"run.py": '"""Runs."""\n\n\ndef run(steps: int = 500) -> None:\n    """Runs the steps."""\n    ...\n'}
    _specs, found = code_violations(interfaces, "run.py:run")
    assert any(v.rule == "MAGIC_NUMBER" and v.culprit == "run.py" for v in found)


def test_one_zero_of_one_method_is_no_proof_that_the_experiment_measures_nothing(tmp_path: Path) -> None:
    """03 of 29.11: Dijkstra's optimality gap to itself is 0 by definition and failed `weighted_a_star.py` three times.
    Still caught: a metric 0 for every method, and a method 0 in two metrics (02 of 28.11: F1, precision, recall)."""
    rows = "method,metric,value,std_dev,n_runs\n"
    (tmp_path / "results.csv").write_text(
        rows + "dijkstra,optimality_gap,0.0,0.0,20\ndijkstra,expansions,812.8,13.9,20\n"
        "astar,optimality_gap,0.9,1.1,20\nastar,expansions,40.7,4.8,20\n",
        encoding="utf-8",
    )
    assert _degenerate_metrics(tmp_path) == []
    (tmp_path / "results.csv").write_text(
        rows + "rsd,f1,0.0,0.0,30\nrsd,recall,0.0,0.0,30\nrsd,accuracy,0.95,0.01,30\n"
        "zscore,f1,0.4,0.1,30\nzscore,recall,0.5,0.1,30\nzscore,accuracy,0.9,0.02,30\n",
        encoding="utf-8",
    )
    [finding] = _degenerate_metrics(tmp_path)
    assert finding.startswith("Method 'rsd' is exactly 0") and "f1, recall" in finding


def test_mathematics_is_not_a_magic_number_a_decision_still_is() -> None:
    """02 of 29.11: 13 of 22 refusals were `x.ndim == 2` and `2 * np.pi`; `n // 2` (a split) is a decision."""
    source = "import numpy as np\n\n\ndef f(x):\n    if x.ndim == 2:\n        return 2 * np.pi * x\n    return x // 2\n"
    assert magic_numbers(source) == ["line 7: 2"]


def test_an_index_is_a_position_not_a_value_a_slice_bound_still_is() -> None:
    """02 of 5.12: `d[2]` (the third field of a tuple) failed `figures.py` at the defense three times and stopped the
    run (§LVIII H1). An index, also negative or in a tuple (`a[:, 3]`), stays plain; `x[:500]` is a decision."""
    source = "def f(d, a, x):\n    return d[2], d[-2], a[:, 3], x[:500]\n"
    assert magic_numbers(source) == ["line 2: 500"]


def test_a_wrong_result_that_survived_prompt_evolution_is_not_called_a_harness_bug(tmp_path: Path) -> None:
    """01 of 29.11: four `HARNESS_BUG_REPORTED` for a minimax that did not prefer the shorter win (`assert 1 == 8`).
    Repairs stop all the same; the record says the agent is stuck. An exception that survived stays a harness suspect."""
    import json

    orch, _h = _planned(tmp_path)
    stuck = orch._report_harness_bug("tests/test_baseline.py::TestMinimaxAgent::test_act_wins:assert", "D2_4")
    suspect = orch._report_harness_bug("tests/test_trainer.py::test_run:ValueError", "D1_8")
    assert stuck["source"] == "agent" and "nie błąd harnessu" in stuck["reason"] and suspect["source"] == "harness"
    events = [json.loads(line)["event"] for line in orch.logger.events_path.read_text(encoding="utf-8").splitlines()]
    assert "REPAIR_STUCK" in events and "HARNESS_BUG_REPORTED" in events
    assert stuck["files_in_error"] == ["tests/test_baseline.py"]


def test_the_files_of_a_harness_bug_are_paths_not_the_head_of_a_traceback(tmp_path: Path) -> None:
    """01 of 6.12: `files_in_error` was `['Traceback (most recent call last)']`."""
    orch, _h = _planned(tmp_path)
    signature = "Traceback (most recent call last):\n  File <id>, line #, in <module>\n  File tictactoe/qlearning.py, line #, in update\nTypeError: x"
    assert orch._report_harness_bug(signature, "D2_3")["files_in_error"] == ["tictactoe/qlearning.py"]


def test_an_old_table_of_the_author_is_not_judged_as_the_results(tmp_path: Path):
    """22.12: a zero in a CSV the author brought failed the new experiment as one that measures nothing."""
    header = "method,metric,value,std_dev,n_runs\n"
    (tmp_path / "results.csv").write_text(f"{header}adk,pass_rate,0.9,0.1,5\n", encoding="utf-8")
    (tmp_path / "old").mkdir()
    (tmp_path / "old" / "runs.csv").write_text(f"{header}x,errors,0,0,5\n", encoding="utf-8")
    assert _degenerate_metrics(tmp_path) == []
