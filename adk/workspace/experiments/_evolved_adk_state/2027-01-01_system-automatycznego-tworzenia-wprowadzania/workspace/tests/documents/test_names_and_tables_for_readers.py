"""§LXXXI: tables that fit the page, words instead of the names of the code, a figure and its caption printed once."""

from __future__ import annotations

import json
from pathlib import Path

from adk.core.workspace_files import BLUEPRINT_FILE
from adk.orchestration.planning.spec import factor_problems
from adk.orchestration.verification.thesis_checks import names_of_code_findings
from adk.tools.building.experiment_runner import figure_problems
from adk.tools.building.thesis_layout import _inline_figures, _markdown_tables, _results_table
from adk.tools.verification.labels import labels_of
from adk.tools.verification.ref_compiler import compile_symbolic_references

_PARAMS = (
    'DEPTH_LEVELS: list[int] = [1, 2, 3]\nSMOKE_OVERRIDES: dict = {}\n'
    'LABELS: dict[str, str] = {"adk_harness": "System z weryfikacją", "repair_ratio": "Udział napraw"}\n'
)


def _rows(metrics: list[str]) -> list[dict[str, str]]:
    return [{"method": m, "metric": k, "value": "0.5", "std_dev": "0.1", "n_runs": "5"} for m in ("adk_harness", "rl") for k in metrics]


def test_a_plan_gives_every_metric_and_method_its_words() -> None:
    assert factor_problems(_PARAMS, names=["adk_harness", "repair_ratio"]) == []
    [problem] = factor_problems(_PARAMS, names=["repair_ratio", "test_coverage"])
    assert problem.startswith("NO_LABELS") and "test_coverage" in problem and "repair_ratio" not in problem.split("test_coverage")[0]
    [problem] = factor_problems(_PARAMS.replace("Udział napraw", "repair_ratio_mean"), names=["repair_ratio"])
    assert problem.startswith("NO_LABELS")  # another identifier is no word


def test_many_metrics_are_split_and_printed_with_their_words() -> None:
    labels = {"adk_harness": "System z weryfikacją", "m1": "Udział napraw"}
    table = _results_table(_rows([f"m{i}" for i in range(1, 10)]), False, labels)
    assert table.count("\\begin{tabular}") == 3 and table.count("\\caption{") == 1
    assert "System z weryfikacją" in table and "Udział napraw" in table and "adk" not in table
    only_declared = _results_table(_rows(["m1", "auxiliary"]), False, labels, declared=["m1"])
    assert "auxiliary" not in only_declared


def test_a_caption_above_a_blank_line_belongs_to_the_table_and_a_figure_is_printed_once() -> None:
    table = _markdown_tables("Tabela: Porównanie {#tab:p}\n\n| Metoda | Wada |\n|---|---|\n| adk_harness | brak |\n", "\\textwidth", {"adk_harness": "System"})
    assert "\\caption{Porównanie}" in table and "\\label{tab:p}" in table and "Tabela:" not in table and "System" in table
    placed: set[str] = set()
    first = _inline_figures("![A](figures/a.png)", ["figures/a.pdf"], "\\textwidth", placed)
    assert "\\includegraphics" in first and _inline_figures("![A](figures/a.png)", ["figures/a.pdf"], "\\textwidth", placed).strip() == ""


def test_the_prose_calls_a_method_by_its_words(tmp_path: Path) -> None:
    (tmp_path / "params.py").write_text(_PARAMS, encoding="utf-8")
    (tmp_path / "thesis.md").write_text("## 1. Wyniki\n\nMetoda adk_harness wygrała \\ref_csv{results.csv:adk_harness+repair_ratio:value}.\n", encoding="utf-8")
    blueprint = tmp_path / BLUEPRINT_FILE
    blueprint.parent.mkdir(parents=True, exist_ok=True)
    blueprint.write_text(json.dumps({"parameters": "params.py"}), encoding="utf-8")
    assert labels_of(tmp_path)["repair_ratio"] == "Udział napraw"
    [finding] = names_of_code_findings(tmp_path, "thesis.md#ch1", "params.py")
    assert "System z weryfikacją" in finding and "Udział napraw" not in finding  # inside a pointer the name is right
    (tmp_path / "thesis.md").write_text("## 1. Wyniki\n\nSystem z weryfikacją wygrał.\n", encoding="utf-8")
    assert names_of_code_findings(tmp_path, "thesis.md#ch1", "params.py") == []


def test_a_pointer_to_an_empty_cell_is_an_error(tmp_path: Path) -> None:
    (tmp_path / "results.csv").write_text("method,metric,value,std_dev,n_runs\na,score,,,5\n", encoding="utf-8")
    doc = tmp_path / "ch.md"
    doc.write_text("Wynik \\ref_csv{results.csv:a+score:value}.\n", encoding="utf-8")
    assert compile_symbolic_references(doc, tmp_path, write_compiled=False)["errors"]


def test_a_smoke_run_does_not_judge_what_a_chart_shows(tmp_path: Path) -> None:
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "figure_problems.json").write_text(
        json.dumps({"a.png": [{"kind": "empty", "detail": ""}], "b.png": [{"kind": "cut", "detail": ""}]}), encoding="utf-8"
    )
    assert set(figure_problems(tmp_path, smoke=True)) == {"b.png"} and set(figure_problems(tmp_path, smoke=False)) == {"a.png", "b.png"}
