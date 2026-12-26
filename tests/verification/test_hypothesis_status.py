"""F6 (§LVII.6): the hypothesis of the plan gets its status from `results.csv`, by code."""

from __future__ import annotations

from pathlib import Path

from adk.tools.verification.hypothesis import CONFIRMED, REFUTED, UNDECIDED, hypothesis_problems, hypothesis_status

_H = {"method": "committee", "baseline": "zscore", "metric": "f1", "better": "higher"}


def _results(tmp_path: Path, rows: str) -> Path:
    path = tmp_path / "results.csv"
    path.write_text("method,metric,value,std_dev,n_runs,setting\n" + rows, encoding="utf-8")
    return path


def test_the_status_follows_the_difference_and_its_spread(tmp_path: Path) -> None:
    better = _results(tmp_path, "committee,f1,0.80,0.02,10,\nzscore,f1,0.70,0.02,10,\ncommittee,f1,0.1,0,1,size=8\n")
    assert hypothesis_status(_H, better)["status"] == CONFIRMED  # the row with a setting is not the aggregate
    assert hypothesis_status({**_H, "better": "lower"}, better)["status"] == REFUTED
    close = _results(tmp_path, "committee,f1,0.71,0.05,10,\nzscore,f1,0.70,0.05,10,\n")
    status = hypothesis_status(_H, close)
    assert status["status"] == UNDECIDED and "within the spread" in status["why"]
    # without n_runs the spread is the combined standard deviation: 0.1 apart with sd 0.08 each is within it
    no_runs = _results(tmp_path, "committee,f1,0.80,0.08,,\nzscore,f1,0.70,0.08,,\n")
    assert hypothesis_status(_H, no_runs)["status"] == UNDECIDED


def test_a_missing_row_leaves_it_undecided_and_no_hypothesis_gives_no_status(tmp_path: Path) -> None:
    only_ours = _results(tmp_path, "committee,f1,0.80,0.02,10,\n")
    assert "`zscore`" in hypothesis_status(_H, only_ours)["why"]
    assert hypothesis_status(None, only_ours) is None and hypothesis_status(_H, tmp_path / "none.csv") is None


def test_a_planned_hypothesis_names_a_declared_metric_and_a_direction() -> None:
    assert hypothesis_problems(None, ["f1"]) == [] and hypothesis_problems(_H, ["f1"]) == []
    found = hypothesis_problems({**_H, "metric": "auc", "better": "more"}, ["f1"])
    assert any("not one of `metrics`" in p for p in found) and any("`better`" in p for p in found)


def test_nan_and_infinite_results_are_listed_for_the_red_team(tmp_path):
    from adk.tools.verification.hypothesis import non_finite_rows

    results = tmp_path / "results.csv"
    results.write_text(
        "method,metric,value,std_dev,n_runs,setting\n"
        "fedavg,final_loss,inf,,9,alpha=0.1\nfedprox,final_loss,0.72,0.06,9,alpha=0.1\nfedavg,recall,nan,,9,\n",
        encoding="utf-8",
    )
    assert [(r["method"], r["value"]) for r in non_finite_rows(results)] == [("fedavg", "inf"), ("fedavg", "nan")]
    assert non_finite_rows(tmp_path / "missing.csv") == []


def test_a_claim_is_not_confirmed_against_a_constant_or_with_a_metric_nobody_measured(tmp_path: Path) -> None:
    """24.12: a score of at most 1 was "confirmed" to stay below a threshold of 5 typed in the code (§LXXIX)."""
    rows = "committee,f1,0.80,0.02,10,\nzscore,f1,0.70,0.02,10,\ncommittee,repairs,0,0,10,\nzscore,repairs,0,0,10,\n"
    path = _results(tmp_path, rows)
    assert hypothesis_status(_H, path, ["f1"])["status"] == CONFIRMED
    for metrics, reason in ((["f1", "recall"], "has no value"), (["f1", "repairs"], "is 0 for every method")):
        status = hypothesis_status(_H, path, metrics)
        assert status["status"] == UNDECIDED and reason in status["why"]
    (tmp_path / "parameters.py").write_text("THRESHOLD = 0.7\n", encoding="utf-8")
    one = _results(tmp_path, "committee,f1,0.80,0.02,10,\nzscore,f1,0.70,0,10,\n")
    status = hypothesis_status(_H, one, ["f1"])
    assert status["status"] == UNDECIDED and "constant of the code" in status["why"]
