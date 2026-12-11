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
