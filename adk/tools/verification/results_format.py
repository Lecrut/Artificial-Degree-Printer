"""The shape of `results.csv` in one place (§LII): `method,metric,value` (+ `std_dev,n_runs`) and an optional `setting`.

An experiment that sweeps conditions (03 of 30.11: grid size x obstacle density) writes one row per method, metric and
setting (`setting` = `key=value;key=value`) and, for every method and metric, one row with an empty `setting`: the
aggregate over the settings. The results table, the comparisons and the metric checks read the aggregate rows only;
a pointer `method+metric` names the aggregate, `method+metric@setting` one setting. Without settings nothing changes."""

from __future__ import annotations

from typing import Any

SETTING = "setting"


def canonical_setting(text: Any) -> str:
    """`density=0.2; size=32` -> `density=0.2;size=32`: the parts trimmed and sorted, so a pointer matches however
    the experiment ordered them."""
    parts = [p.strip() for p in str(text or "").split(";") if p.strip()]
    return ";".join(sorted("=".join(s.strip() for s in p.split("=", 1)) for p in parts))


def is_aggregate(row: dict[str, Any]) -> bool:
    return not str(row.get(SETTING) or "").strip()


def aggregate_rows(rows: list[dict[str, Any]]) -> list[dict[str, Any]]:
    return [r for r in rows if is_aggregate(r)]


def row_key(row: dict[str, Any]) -> str:
    """The pointer target of a tidy row: `method+metric`, or `method+metric@setting` for one setting."""
    key = f"{str(row.get('method') or '').strip()}+{str(row.get('metric') or '').strip()}"
    setting = canonical_setting(row.get(SETTING))
    return f"{key}@{setting}" if setting else key


def split_selector(selector: str) -> tuple[str, str]:
    """`astar+cost@size=32` -> (`astar+cost`, `size=32`); without `@` the setting is empty (the aggregate)."""
    head, _, setting = selector.partition("@")
    return head.strip(), canonical_setting(setting)
