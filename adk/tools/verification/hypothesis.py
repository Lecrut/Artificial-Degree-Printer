"""F6 (§LVII.6): the directional hypothesis of the plan is settled by code from `results.csv`, not by the writer.

The blueprint keeps two kinds of fields. The task constants (`TASK_CONSTANTS`: the topic, the claim, the compared
methods, the metrics) never change once planned, a redesign included, unless the author asks for it in words the
designer quotes (`redesign_rules.asked_by_author`): the question is theirs. The hypothesis (`hypothesis`: the proposed method,
the baseline, the metric that decides, which direction is better) gets a status after the experiment: `potwierdzona`,
`obalona` or `nierozstrzygnięta`. "The hypothesis did not hold" is a valid result of a thesis; reframing the question to
fit the results is not."""

from __future__ import annotations

import csv
import math
from pathlib import Path
from typing import Any

from adk.tools.verification.literal_numbers import project_values

TASK_CONSTANTS = ("thesis_title", "thesis_statement", "baseline_comparison", "baseline_source", "metrics", "hypothesis")
CONFIRMED, REFUTED, UNDECIDED = "potwierdzona", "obalona", "nierozstrzygnięta"
DIRECTIONS = ("higher", "lower")
_SIGNIFICANCE = 2.0  # standard errors of the difference (with `n_runs`); without it, the combined standard deviation


def hypothesis_problems(hypothesis: Any, metrics: list[str]) -> list[str]:
    """What is wrong with the planned hypothesis (none when it is absent: older plans have none)."""
    if hypothesis is None:
        return []
    if not isinstance(hypothesis, dict):
        return ["[academic_blueprint.hypothesis] must be an object {method, baseline, metric, better}"]
    found = [f"[academic_blueprint.hypothesis] `{k}` is empty" for k in ("method", "baseline", "metric") if not str(hypothesis.get(k) or "").strip()]
    if hypothesis.get("metric") and hypothesis["metric"] not in metrics:
        found.append(f"[academic_blueprint.hypothesis] metric `{hypothesis['metric']}` is not one of `metrics` {metrics}")
    if hypothesis.get("better") not in DIRECTIONS:
        found.append("[academic_blueprint.hypothesis] `better` is `higher` or `lower`")
    return found


def hypothesis_methods(hypothesis: Any) -> list[str]:
    """The methods the hypothesis compares (`method`, `baseline`): the method names the plan declares, as `metrics`
    declares the metrics (B4, 7.12)."""
    if not isinstance(hypothesis, dict):
        return []
    return list(dict.fromkeys(name for k in ("method", "baseline") if (name := str(hypothesis.get(k) or "").strip())))


def changed_constants(old: dict[str, Any], new: dict[str, Any]) -> list[str]:
    """The task constants a revised blueprint changed (whitespace aside)."""
    def norm(value: Any) -> Any:
        return " ".join(value.split()) if isinstance(value, str) else value
    return [k for k in TASK_CONSTANTS if k in old and norm(old.get(k)) != norm(new.get(k))]


def _aggregate(rows: list[dict[str, str]], method: str, metric: str) -> dict[str, str] | None:
    return next((r for r in rows if r.get("method") == method and r.get("metric") == metric and not (r.get("setting") or "").strip()), None)


def _number(value: Any) -> float | None:
    try:
        number = float(str(value).strip())
    except ValueError:
        return None
    return number if math.isfinite(number) else None


NON_FINITE_LISTED = 20


def non_finite_rows(results: Path) -> list[dict[str, str]]:
    """The rows of `results` whose value is NaN or infinite: a divergence the thesis has to explain, or a defect of the
    code; the red team judges which (04 of 12.12: FedAvg's `final_loss` was `inf` and nobody was asked)."""
    if not results.is_file():
        return []
    with results.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    found = []
    for r in rows:
        try:
            finite = math.isfinite(float(str(r.get("value")).strip()))
        except ValueError:
            continue  # not a number at all: the results format check reports it
        if not finite:
            found.append({k: str(r.get(k) or "") for k in ("method", "metric", "setting", "value")})
    return found[:NON_FINITE_LISTED]


def _not_settled(rows: list[dict[str, str]], baseline: str, metric: str, value: float, metrics: list[str], workspace: Path) -> str:
    """Why a difference in the right direction still confirms nothing (empty: it does). 24.12: a score that cannot exceed
    1 was "confirmed" to be below a threshold of 5 the plan had typed as a constant, while the second metric of the
    claim had no value and the third was 0 in every run."""
    of_baseline = [r for r in rows if r.get("method") == baseline]
    constants = [s for s in project_values(workspace).get(value, []) if s.startswith("\\ref_ast")]
    if constants and all(r.get("metric") == metric and not (r.get("setting") or "").strip() for r in of_baseline):
        return f"`{baseline}` is no measured method: its only value {value:g} is a constant of the code"
    for name in metrics:
        values = [n for r in rows if r.get("metric") == name and not (r.get("setting") or "").strip() and (n := _number(r.get("value"))) is not None]
        if not values:
            return f"the declared metric `{name}` has no value in results.csv"
        if not any(values) and not any(_number(r.get("std_dev")) for r in rows if r.get("metric") == name):
            return f"the declared metric `{name}` is 0 for every method: it measured nothing"
    return ""


def hypothesis_status(hypothesis: Any, results: Path, metrics: list[str] | None = None) -> dict[str, Any] | None:
    """The status of the hypothesis on `results` (aggregate rows), or None without a hypothesis or results. It is
    confirmed only against a measured baseline and with every declared metric (`metrics`) measured."""
    if not isinstance(hypothesis, dict) or hypothesis_problems(hypothesis, [str(hypothesis.get("metric"))]) or not results.is_file():
        return None
    with results.open(encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    method, baseline, metric = (str(hypothesis[k]) for k in ("method", "baseline", "metric"))
    ours, theirs = _aggregate(rows, method, metric), _aggregate(rows, baseline, metric)
    status = {"hypothesis": hypothesis}
    a, b = _number((ours or {}).get("value")), _number((theirs or {}).get("value"))
    if a is None or b is None:
        missing = method if a is None else baseline
        return {**status, "status": UNDECIDED, "why": f"results.csv has no aggregate value of `{metric}` for `{missing}`"}
    gain = (a - b) if hypothesis["better"] == "higher" else (b - a)
    sa, sb = (_number((r or {}).get("std_dev")) or 0.0 for r in (ours, theirs))
    na, nb = (_number((r or {}).get("n_runs")) or 0.0 for r in (ours, theirs))
    spread = _SIGNIFICANCE * math.sqrt(sa**2 / na + sb**2 / nb) if na >= 1 and nb >= 1 else math.sqrt(sa**2 + sb**2)
    verdict = UNDECIDED if abs(gain) <= spread else CONFIRMED if gain > 0 else REFUTED
    why = (
        f"`{metric}`: {method} {a:g} vs {baseline} {b:g} ({hypothesis['better']} is better); "
        f"difference {abs(a - b):g} {'within' if verdict == UNDECIDED else 'beyond'} the spread {spread:g}"
    )
    if verdict == CONFIRMED and (open_question := _not_settled(rows, baseline, metric, b, metrics or [], results.parent)):
        return {**status, "status": UNDECIDED, "why": f"{why}; but {open_question}"}
    return {**status, "status": verdict, "why": why}
