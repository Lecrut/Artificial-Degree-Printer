"""Defects of the harness the recorded run of 03 (`tests/e2e/test_story_a_recorded_run.py`, 2026-11-30) found, each
pinned on its own: the figures ran on results that had already failed, chapters without a number in their heading
were outside every chapter check and out of order, a project value in a list could be typed into the text, a
chapter's own findings were dropped while another chapter waited, an agent created by evolution wrote tests, and
the coder saw the head of a traceback instead of its error."""

from __future__ import annotations

import json
from pathlib import Path

from adk.orchestration.building.document_write import _numbered_chapter_title
from adk.orchestration.verification.findings import repair_findings
from adk.orchestration.verification.thesis_checks import chapter_sections
from adk.tools.verification.literal_numbers import project_values
from tests.support.orchestrator_sandbox import _orch
from tests.support.planned_projects import with_plan

_CHAPTERS = [
    {"index": 1, "title": "Wprowadzenie", "role": "introduction"},
    {"index": 2, "title": "Tło teoretyczne", "role": "literature"},
    {"index": 5, "title": "Wnioski", "role": "conclusions"},
]


def test_the_figures_run_only_on_results_that_passed_their_checks(tmp_path: Path) -> None:
    """The figures read a column the incomplete results.csv lacked and raised first: the blame went to them, and
    "results.csv has no row for the declared metric" never reached the entrypoint."""
    orch = _orch(tmp_path)
    blueprint = {"entrypoint": "experiment.py:run_experiment", "plots": "figures.py:plot_results", "metrics": ["expansions"]}
    orch.blueprint_path.write_text(json.dumps(blueprint), encoding="utf-8")
    (orch.workspace_dir / "experiment.py").write_text(
        "def run_experiment() -> None:\n    with open('results.csv', 'w') as f:\n        f.write('method,metric,value\\n')\n",
        encoding="utf-8",
    )
    (orch.workspace_dir / "figures.py").write_text("def plot_results() -> None:\n    raise KeyError('grid_size')\n", encoding="utf-8")
    orch._refresh_experiment_after_code("experiment.py")
    assert "no row for the declared metric(s) expansions" in orch._last_experiment_error
    assert "grid_size" not in orch._last_experiment_error


def test_a_chapter_heading_without_its_number_is_the_chapter_of_its_place() -> None:
    text = "## Wprowadzenie\nA\n## 2. Literatura i luka badawcza\nB\n## Rozdział 3: Metoda\nC\n## Braki i ograniczenia realizacji\nD\n"
    assert {n: body.strip() for n, body in chapter_sections(text).items()} == {1: "A", 2: "B", 3: "C"}


def test_the_write_gate_numbers_a_planned_chapter_and_leaves_other_titles() -> None:
    assert _numbered_chapter_title("Wnioski", _CHAPTERS) == "Rozdział 5: Wnioski"
    assert _numbered_chapter_title("Rozdział 5: Wnioski", _CHAPTERS) == "Rozdział 5: Wnioski"
    assert _numbered_chapter_title("2. Literatura i luka badawcza", _CHAPTERS) == "Rozdział 2: Literatura i luka badawcza"
    assert _numbered_chapter_title("Analiza Stanu Wiedzy (SOTA)", _CHAPTERS, literature=True) == "Rozdział 2: Tło teoretyczne"
    assert _numbered_chapter_title("3.2 Formalizm", _CHAPTERS) == "3.2 Formalizm"  # a part of chapter 3
    assert _numbered_chapter_title("Dodatek", _CHAPTERS) == "Dodatek"


def test_every_number_of_a_list_constant_is_a_value_of_the_project(tmp_path: Path) -> None:
    (tmp_path / "metrics.py").write_text("TEST_WEIGHTS: list[float] = [1.5, 2.0]\nREPETITIONS: int = 20\n", encoding="utf-8")
    values = project_values(tmp_path, "metrics.py")
    assert values[1.5] == values[2.0] == ["\\ref_ast{metrics.py:TEST_WEIGHTS}"] and values[20.0] == ["\\ref_ast{metrics.py:REPETITIONS}"]


def test_a_chapter_is_judged_on_its_own_findings_while_another_chapter_waits(tmp_path: Path) -> None:
    """The filter for pointers to files of later tasks dropped every finding naming thesis.md, and every later chapter
    task targets thesis.md: typed values and template LaTeX were caught only at the defense."""
    orch = _orch(tmp_path)
    chapters = [{"index": 1, "title": "Wprowadzenie", "role": "introduction"}, {"index": 2, "title": "Wnioski", "role": "conclusions"}]
    with_plan(orch, {"metrics.py": "TEST_WEIGHTS: list[float] = [1.5, 5.0]\n"}, None, [], chapters)
    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8"))
    orch.blueprint_path.write_text(json.dumps({**blueprint, "parameters": "metrics.py"}), encoding="utf-8")
    (orch.workspace_dir / "metrics.py").write_text("TEST_WEIGHTS: list[float] = [1.5, 5.0]\n", encoding="utf-8")
    (orch.workspace_dir / "thesis.md").write_text("## Rozdział 1: Wprowadzenie\nBadano wagi 1.5 oraz 5.0.\n", encoding="utf-8")
    tasks = [
        {"task_id": "T1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "status": "IN_PROGRESS"},
        {"task_id": "T2", "target_node": "thesis.md#ch2", "assigned_agent": "seed_writer", "status": "TODO"},
    ]
    orch.task_queue_path.write_text(json.dumps(tasks), encoding="utf-8")
    report = orch._run_verification_step(tasks[0], include_docs=True)
    assert report["status"] == "FAIL" and "TYPED_PROJECT_NUMBER" in json.dumps(report)


def test_the_role_is_the_tasks_so_an_agent_created_by_evolution_writes_no_tests(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    module = "def value() -> int:\n    return 1\n"
    test = "from core import value\n\n\ndef test_value() -> None:\n    assert value() == 1\n"
    answer = {"files": [{"filename": "core.py", "content": module}, {"filename": "tests/test_core.py", "content": test}]}
    orch._materialize_workspace_artifact("core.py", answer, writer={"agent": "dyn_graph_optimization_specialist", "task_id": "T2"})
    assert (orch.workspace_dir / "core.py").is_file() and not (orch.workspace_dir / "tests" / "test_core.py").exists()
    # A tester split from the coder keeps its own task: the test is written.
    orch._materialize_workspace_artifact("tests/test_core.py", {"test_file": "tests/test_core.py", "test_code": test}, writer={"agent": "seed_coder_unit_testing", "task_id": "T3"})
    assert (orch.workspace_dir / "tests" / "test_core.py").is_file()


def test_the_coder_reads_the_error_at_the_end_of_a_chained_traceback(tmp_path: Path) -> None:
    (tmp_path / "figures.py").write_text("import pandas\n\n\ndef plot_results():\n    return wide['grid_size']\n", encoding="utf-8")
    library = "C:/venv/Lib/site-packages/pandas/core/indexes/base.py"
    traceback = (
        f'Traceback (most recent call last):\n  File "{library}", line 3816, in get_loc\n    return self._engine.get_loc(key)\n'
        "KeyError: 'grid_size'\n\nThe above exception was the direct cause of the following exception:\n\n"
        f'Traceback (most recent call last):\n  File "<string>", line 61, in <module>\n'
        f'  File "{(tmp_path / "figures.py").as_posix()}", line 5, in plot_results\n    return wide[\'grid_size\']\n'
        f'  File "{library}", line 4107, in __getitem__\n    indexer = self.columns.get_loc(key)\n' + "    x = 1\n" * 200 + "KeyError: 'grid_size'\n"
    )
    [finding] = repair_findings([traceback], tmp_path)
    assert (finding.file, finding.symbol, finding.line, finding.text) == ("figures.py", "plot_results", 5, "KeyError: 'grid_size'")


def test_a_pointer_broken_in_a_verified_chapter_sends_that_chapter_back_not_the_one_being_checked(tmp_path: Path) -> None:
    """The mock of 02: chapter 1 pointed at core.py before it existed (the check waited); chapters 3-6 then failed on
    it, four times each, and none of their writers could remove it."""
    from adk.hypergraph import load, save
    from adk.mocks.agents import METHOD_DIAGRAM
    from adk.orchestration.common import _RunState

    orch = _orch(tmp_path)
    chapters = [{"index": 1, "title": "Wprowadzenie", "role": "introduction"}, {"index": 2, "title": "Metoda", "role": "method"}]
    h = with_plan(orch, {"core.py": "def value() -> int:\n    return 1\n"}, None, [], chapters)
    h.vertices["thesis.md#ch1"].state = "verified"
    save(h, orch.hypergraph_path)
    (orch.workspace_dir / "core.py").write_text("def value() -> int:\n    return 1\n", encoding="utf-8")
    (orch.workspace_dir / "thesis.md").write_text(
        "## Rozdział 1: Wprowadzenie\nZob. \\ref_ast{core.py:no_such_symbol}.\n\n## Rozdział 2: Metoda\nZob. \\ref_ast{core.py:value}." + METHOD_DIAGRAM + "\n",
        encoding="utf-8",
    )
    tasks = [
        {"task_id": "T1", "target_node": "thesis.md#ch1", "assigned_agent": "seed_writer", "status": "DONE", "description": "Chapter 1 (Wprowadzenie) in thesis.md"},
        {"task_id": "T2", "target_node": "thesis.md#ch2", "assigned_agent": "seed_writer", "status": "IN_PROGRESS", "description": "Chapter 2 (Metoda) in thesis.md"},
    ]
    orch.task_queue_path.write_text(json.dumps(tasks), encoding="utf-8")
    report = orch._run_verification_step(tasks[1], include_docs=True)
    assert report["status"] == "PASS"
    orch.hypergraph = None
    assert load(orch.hypergraph_path).vertices["thesis.md#ch1"].state == "stale"
    tasks[1]["status"] = "DONE"
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=tasks)
    assert orch._requeue_stale_chapters(state) == ["T1"]
    assert tasks[0]["status"] == "TODO" and "no_such_symbol" in tasks[0]["description"]


def test_a_chapter_is_a_writers_file() -> None:
    """A chapter's repair aimed at `thesis.md#ch1` went to the coder: the anchor hid the document."""
    from adk.orchestration.common import _agent_for_path

    assert _agent_for_path("thesis.md#ch1") == "seed_writer" and _agent_for_path("core.py") == "seed_coder"


_NO_WINNER = "AttributeError: 'TicTacToeEnv' object has no attribute 'winner'"


def test_an_attribute_the_object_lacks_is_its_classs_module_fault(tmp_path: Path) -> None:
    """The mock of 01: `winner` set only on a win; the draw raised where it was read, and the reader was blamed (the
    experiment, then the test), never the module of the class."""
    from adk.orchestration.verification.attribution import _pytest_culprits, _traceback_culprit

    (tmp_path / "environment.py").write_text("class TicTacToeEnv:\n    winner: int\n", encoding="utf-8")
    (tmp_path / "experiment.py").write_text("def _play(env):\n    return env.winner\n", encoding="utf-8")
    run = (
        f'Traceback (most recent call last):\n  File "{(tmp_path / "experiment.py").as_posix()}", line 2, in _play\n'
        f"    return env.winner\n{_NO_WINNER}\n"
    )
    assert _traceback_culprit(run, tmp_path) == "environment.py"
    report = (
        "Pytest failure:\n___ test_draw ___\ntests/test_environment.py:17: in test_draw\n    assert env.winner == 0\n"
        f"E   {_NO_WINNER}\n"
    )
    assert _pytest_culprits(report) == [("tests/test_environment.py", True)]  # the code under test, not the test


def test_a_test_reading_an_undeclared_attribute_of_an_object_it_just_built_is_refused() -> None:
    """`QLearningAgent(0.5, 0.9, 0.1, 1)._q`: only objects first kept in a variable were followed."""
    import ast

    from adk.hypergraph.observe import _attributes_used

    test = "from qlearner import QLearningAgent\n\n\ndef test_it() -> None:\n    assert QLearningAgent(0.5, 0.9, 0.1, 1)._q == {}\n"
    assert _attributes_used(ast.parse(test), "tests/test_qlearner.py", {"qlearner": "qlearner.py"}) == [("qlearner.py", "QLearningAgent", "_q")]
