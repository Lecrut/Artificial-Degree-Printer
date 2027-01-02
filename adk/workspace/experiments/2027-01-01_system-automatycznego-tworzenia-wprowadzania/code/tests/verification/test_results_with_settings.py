"""Results of an experiment that varies conditions (§LII): rows per `setting` beside the aggregate row of each method
and metric. 03 of 30.11 swept grid size and density; the contract had no place for it, so the coder put the setting into
every method's name (`astar_w1.0_size16_dens0.2`): 72 "methods", dead pointers, 2322 comparisons, a figure with 60 labels."""

from __future__ import annotations

import csv
from pathlib import Path

from adk.orchestration.building.builder import _results_format_problem
from adk.orchestration.building.context import _results_targets
from adk.orchestration.building.writer_context import results_view
from adk.orchestration.common import _declared_vs_measured_metrics, _result_rows
from adk.tools.building.thesis_layout import _results_table
from adk.tools.verification.ref_compiler import compile_symbolic_references

SWEEP = (
    "method,metric,value,std_dev,n_runs,setting\n"
    "dijkstra,expansions,800,40,24,\n"
    "astar_w1.5,expansions,60,9,24,\n"
    "dijkstra,expansions,300,10,12,size=16;density=0.2\n"
    "dijkstra,expansions,1300,20,12,size=32;density=0.2\n"
    "astar_w1.5,expansions,20,3,12,size=16;density=0.2\n"
    "astar_w1.5,expansions,100,8,12,size=32;density=0.2\n"
)


def _results(tmp_path: Path, text: str) -> Path:
    path = tmp_path / "results.csv"
    path.write_text(text, encoding="utf-8")
    return path


def test_settings_with_their_aggregate_rows_keep_the_contract_and_the_old_shapes_are_refused(tmp_path: Path) -> None:
    assert _results_format_problem(_results(tmp_path, SWEEP)) == ""
    assert _results_format_problem(_results(tmp_path, "method,metric,value\ndijkstra,expansions,800\n")) == ""  # no settings

    no_aggregate = SWEEP.replace("dijkstra,expansions,800,40,24,\n", "")
    assert "no aggregate row (empty setting) for dijkstra+expansions" in _results_format_problem(_results(tmp_path, no_aggregate))
    # 03 of 30.11, first attempt: the conditions as columns. The refusal says where they go.
    columns = "method,metric,value,grid_size,density\ndijkstra,expansions,300,16,0.2\ndijkstra,expansions,1300,32,0.2\n"
    refused = _results_format_problem(_results(tmp_path, columns))
    assert "columns outside the contract: grid_size, density" in refused and "goes into `setting`" in refused
    assert "never part of the method's name" in refused  # the old refusal told the coder to name the method after it
    assert "not `key=value" in _results_format_problem(_results(tmp_path, SWEEP.replace("size=16;density=0.2\n", "16/0.2\n")))


def test_a_pointer_without_a_setting_is_the_aggregate_and_with_one_its_row_in_any_order(tmp_path: Path) -> None:
    _results(tmp_path, SWEEP)
    doc = tmp_path / "ch.md"
    doc.write_text(
        "Razem \\ref_csv{results.csv:dijkstra+expansions:value}; mała siatka \\ref_csv{results.csv:dijkstra+expansions@size=16;density=0.2:value}; "
        "duża \\ref_csv{results.csv:dijkstra+expansions@density=0.2;size=32:value}.\n",
        encoding="utf-8",
    )
    comp = compile_symbolic_references(doc, tmp_path, write_compiled=False)
    assert comp["status"] == "PASS", comp["errors"]
    assert "Razem 800; mała siatka 300; duża 1300." in comp["compiled_text"]

    doc.write_text("\\ref_csv{results.csv:dijkstra+expansions@size=64;density=0.2:value}\n", encoding="utf-8")
    [error] = compile_symbolic_references(doc, tmp_path, write_compiled=False)["errors"]
    assert "Closest rows now: dijkstra+expansions@density=0.2;size=16" in error or "dijkstra+expansions@density=0.2;size=32" in error


def test_a_method_named_as_a_setting_is_shown_its_own_rows(tmp_path: Path) -> None:
    """01 of 15.12: `q_learning+win_rate@strategy=fixed_epsilon`, where `fixed_epsilon` is a method of the results; the
    advice named only `q_learning+win_rate@episode=…` rows, and the writer tried the same selector again and again."""
    _results(tmp_path, "method,metric,value,std_dev,n_runs,setting\nfixed_epsilon,win_rate,0.84,0.02,5,episode=200\n"
                       "q_learning,win_rate,0.9,0.01,5,episode=800\nq_learning,win_rate,0.88,0.01,5,episode=600\n")
    doc = tmp_path / "ch.md"
    doc.write_text("\\ref_csv{results.csv:q_learning+win_rate@strategy=fixed_epsilon:value}\n", encoding="utf-8")
    [error] = compile_symbolic_references(doc, tmp_path, write_compiled=False)["errors"]
    assert "Closest rows now: fixed_epsilon+win_rate@episode=200, q_learning+win_rate@episode=" in error


def test_the_table_the_comparisons_and_the_metric_checks_read_the_aggregates(tmp_path: Path) -> None:
    _results(tmp_path, SWEEP)
    view = results_view(tmp_path, ["results.csv"])["results"]
    assert [(c["higher"], c["lower"]) for c in view["comparisons"]] == [("dijkstra", "astar_w1.5")]  # no method vs itself
    assert {r.get("setting") for r in view["rows"]} == {None, "density=0.2;size=16", "density=0.2;size=32"}
    table = _results_table(list(csv.DictReader(SWEEP.splitlines())), english=True)
    assert "800" in table and "1300" not in table
    assert [r["value"] for r in _result_rows(tmp_path)] == ["800", "60"]
    assert _declared_vs_measured_metrics(["expansions"], tmp_path) == []
    _columns, rows = _results_targets(tmp_path, ["results.csv"])
    assert "results.csv:dijkstra+expansions:value" in rows and "results.csv:astar_w1.5+expansions@density=0.2;size=32:value" in rows


def test_many_settings_are_offered_by_their_parts_and_a_target_built_from_them_compiles(tmp_path: Path, monkeypatch) -> None:
    """03 of 10.12: 561 settings, every row in `may_cite` (3366 targets, 333k characters of the writer's prompt, §LXVII.4)."""
    from adk.orchestration.building import context

    _results(tmp_path, SWEEP)
    _columns, rows = _results_targets(tmp_path, ["results.csv"])
    assert context._compact_setting_rows(rows) == (rows, {})  # few settings: every row, as before
    monkeypatch.setattr(context, "SETTING_ROWS_LISTED", 2)
    listed, settings = context._compact_setting_rows(rows)
    assert listed == ["results.csv:dijkstra+expansions:value", "results.csv:astar_w1.5+expansions:value"]
    assert settings == {"density": ["0.2"], "size": ["16", "32"]}
    doc = tmp_path / "thesis.md"
    doc.write_text("\\ref_csv{results.csv:astar_w1.5+expansions@size=32;density=0.2:value}\n", encoding="utf-8")
    assert compile_symbolic_references(doc, tmp_path, write_compiled=False)["errors"] == []


def _rows(path: Path) -> list[dict[str, str]]:
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def test_the_harness_averages_repetitions_and_adds_the_aggregate_rows(tmp_path: Path) -> None:
    """02 of 13.12: 47x "several rows", 20x "no aggregate row"; the experiment had run, the coder could not reshape it."""
    from adk.tools.verification.results_format import normalize_results

    per_seed = (
        "method,metric,value,seed\n"
        "rss,f1,0.5,1\nrss,f1,0.7,2\n"
        "zscore,f1,0.2,1\nzscore,f1,0.4,2\n"
    )
    path = _results(tmp_path, per_seed)
    done = normalize_results(path)
    assert done == ["the columns seed are repetitions: averaged"]
    assert _results_format_problem(path) == ""
    rows = {r["method"]: r for r in _rows(path)}
    assert rows["rss"]["value"] == "0.6" and rows["rss"]["n_runs"] == "2" and float(rows["rss"]["std_dev"]) > 0.14
    assert "seed" not in rows["rss"]

    # The same pair twice without a column that says why, settings without their aggregate, a condition as a column.
    mixed = (
        "method,metric,value,setting,size\n"
        "astar,cost,10,density:0.1,16\nastar,cost,14,density:0.1,16\n"
        "astar,cost,30,density:0.1,32\n"
    )
    path = _results(tmp_path, mixed)
    done = normalize_results(path)
    assert any("conditions" in d for d in done) and any("aggregate rows" in d for d in done)
    assert _results_format_problem(path) == ""
    rows = {r["setting"]: r for r in _rows(path)}
    assert rows["density=0.1;size=16"]["value"] == "12" and rows["density=0.1;size=32"]["value"] == "30"
    assert rows[""]["value"] == "21" and rows[""]["n_runs"] == "3"  # the mean over the settings, the runs behind it


def test_a_file_that_keeps_the_contract_or_cannot_be_read_is_left_as_it_is(tmp_path: Path) -> None:
    from adk.tools.verification.results_format import normalize_results

    path = _results(tmp_path, SWEEP)
    assert normalize_results(path) == [] and path.read_text(encoding="utf-8") == SWEEP
    for text in ("method,value\nrss,0.5\n", "method,metric,value\nrss,f1,n/a\nrss,f1,0.5\n"):
        path = _results(tmp_path, text)
        assert normalize_results(path) == [] and path.read_text(encoding="utf-8") == text
    assert "several rows" in _results_format_problem(path)  # the coder still hears the contract


def test_every_run_of_the_experiment_leaves_the_contracts_shape(tmp_path: Path) -> None:
    from adk.tools.building.experiment_runner import execute_workspace_experiment

    (tmp_path / "exp.py").write_text(
        "def run():\n    open('results.csv', 'w').write('method,metric,value,run\\nm,f1,1,0\\nm,f1,3,1\\n')\n", encoding="utf-8"
    )
    result = execute_workspace_experiment(tmp_path, entrypoint="exp.py:run")
    assert result["ok"] and result["normalized"]
    assert _rows(tmp_path / "results.csv")[0]["value"] == "2"
