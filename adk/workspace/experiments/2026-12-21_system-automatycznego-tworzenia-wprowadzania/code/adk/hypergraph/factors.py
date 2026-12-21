"""The design of the experiment (§LXXIII.7): its factors and their levels, read from the parameters module in H.

A factor is a module-level constant of the parameters module named `<KEY>_LEVELS`, a literal list of the levels the
experiment sweeps (`EPSILON_LEVELS = [0.0, 0.05, 0.1, 0.3, 1.0]`). Its rows in `results.csv` carry `key=level` in
`setting` (`epsilon=0.05`). The planner chooses the levels and the critics judge them; code checks only what code can
count: a factor exists, it has `MIN_LEVELS` distinct levels, every level was measured, and the results differ. The
words for the models are in `agent_texts`."""

from __future__ import annotations

import ast
import math
from typing import Any

from adk.hypergraph.model import Hypergraph

SUFFIX = "_LEVELS"
SMOKE = "SMOKE_OVERRIDES"  # {constant: smaller value} the smoke run applies (`experiment_runner`)
MIN_LEVELS = 3


def design_factors(source: str) -> dict[str, list[Any]]:
    """`{key: [levels]}` of every `<KEY>_LEVELS = [literal, ...]` at the top level of `source`."""
    try:
        tree = ast.parse(source or "")
    except SyntaxError:
        return {}
    factors: dict[str, list[Any]] = {}
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
        if not isinstance(target, ast.Name) or not target.id.endswith(SUFFIX) or node.value is None:
            continue
        try:
            value = ast.literal_eval(node.value)
        except ValueError:
            continue
        if isinstance(value, (list, tuple)):
            factors[target.id.removesuffix(SUFFIX).lower()] = list(value)
    return factors


def smoke_override_problems(source: str) -> tuple[bool, list[str]]:
    """(whether `SMOKE_OVERRIDES` is declared, the names it overrides that are not constants of the module or are
    levels of a factor: a smoke run measures every level, on a smaller workload)."""
    try:
        tree = ast.parse(source or "")
    except SyntaxError:
        return False, []
    constants, overrides = set(), None
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else (node.targets[0] if isinstance(node, ast.Assign) else None)
        if not isinstance(target, ast.Name):
            continue
        constants.add(target.id)
        if target.id == SMOKE and node.value is not None:
            try:
                overrides = ast.literal_eval(node.value)
            except ValueError:
                overrides = {}
    if not isinstance(overrides, dict):
        return False, []
    return True, [str(k) for k in overrides if k not in constants or str(k) == SMOKE or str(k).endswith(SUFFIX)]


def distinct_levels(levels: list[Any]) -> int:
    return len(set(map(_canonical, levels)))


def factors_of(h: Hypergraph) -> dict[str, list[Any]]:
    """The factors of the planned experiment: the levels in σ of the parameters module R:run names."""
    run = h.edges.get("R:run")
    parameters = str((run.spec if run else {}).get("parameters") or "")
    edge = h.edges.get(f"I:{parameters}")
    return design_factors(str(edge.spec.get("interface") or "")) if edge else {}


def _canonical(level: Any) -> str:
    """One spelling per level: `0.10`, `0.1` and `1e-1` are one level; `True` stays a word."""
    if isinstance(level, (int, float)) and not isinstance(level, bool):
        return repr(float(level)) if math.isfinite(float(level)) else str(level)
    try:
        return repr(float(str(level).strip()))
    except ValueError:
        return str(level).strip()


def _factor_name(name: str) -> str:
    """One spelling per factor name: `TASK_SIZES_LEVELS` gives `task_sizes`, and the code labels its rows with the
    plan's `TASK_SIZE_FACTOR = 'task_size'`; both are one factor (2026-12-20: every level was measured, the check
    found none, and a literal `task_sizes` would have broken the rule that settings come from the parameters)."""
    name = name.strip().lower()
    if name.endswith("ies"):
        return name[:-3] + "y"
    return name[:-1] if name.endswith("s") and not name.endswith("ss") else name


def _setting_values(rows: list[dict[str, Any]], key: str) -> dict[str, list[dict[str, Any]]]:
    """The rows of each level of `key` that appear in `setting`."""
    found: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        for part in str(row.get("setting") or "").split(";"):
            name, _, value = part.partition("=")
            if _factor_name(name) == _factor_name(key):
                found.setdefault(_canonical(value), []).append(row)
    return found


def missing_levels(factors: dict[str, list[Any]], rows: list[dict[str, Any]]) -> dict[str, list[Any]]:
    """The planned levels no row of `results.csv` measured, by factor."""
    missing = {}
    for key, levels in factors.items():
        measured = _setting_values(rows, key)
        if absent := [lv for lv in levels if _canonical(lv) not in measured]:
            missing[key] = absent
    return missing


def _value(row: dict[str, Any]) -> float | None:
    try:
        value = float(str(row.get("value")).strip())
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def flat_results(factors: dict[str, list[Any]], rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    """Measurements that cannot show a difference: a metric on which every method has the same value with no spread,
    or a metric that is the same at every level of a factor. These are facts of the design (levels, resolution,
    threshold), so they go to the planner with the numbers, not to the coder."""
    found: list[dict[str, Any]] = []
    by_metric: dict[str, dict[str, tuple[float | None, float]]] = {}
    for r in rows:
        if not str(r.get("setting") or "").strip():
            std = _value({"value": r.get("std_dev")}) if str(r.get("std_dev") or "").strip() else 0.0
            by_metric.setdefault(str(r.get("metric") or "").strip(), {})[str(r.get("method") or "").strip()] = (_value(r), std or 0.0)
    for metric, methods in by_metric.items():
        values = {v for v, _ in methods.values()}
        if len(methods) >= 2 and len(values) == 1 and None not in values and all(s == 0 for _, s in methods.values()):
            found.append({"metric": metric, "value": values.pop(), "methods": sorted(methods)})
    for key, levels in factors.items():
        measured = _setting_values(rows, key)
        for metric in sorted({str(r.get("metric") or "").strip() for rs in measured.values() for r in rs}):
            values = {v for rs in measured.values() for r in rs if str(r.get("metric") or "").strip() == metric and (v := _value(r)) is not None}
            if len(measured) >= 2 and len(values) == 1:
                found.append({"metric": metric, "value": values.pop(), "factor": key, "levels": levels})
    return found
