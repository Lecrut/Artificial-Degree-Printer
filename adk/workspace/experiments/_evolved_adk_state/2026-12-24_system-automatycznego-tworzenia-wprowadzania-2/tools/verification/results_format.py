"""The shape of `results.csv` in one place (§LII): `method,metric,value` (+ `std_dev,n_runs`) and an optional `setting`.

An experiment that sweeps conditions (03 of 30.11: grid size x obstacle density) writes one row per method, metric and
setting (`setting` = `key=value;key=value`) and, for every method and metric, one row with an empty `setting`: the
aggregate over the settings. The results table, the comparisons and the metric checks read the aggregate rows only;
a pointer `method+metric` names the aggregate, `method+metric@setting` one setting. Without settings nothing changes."""

from __future__ import annotations

import csv
import math
import re
import statistics
from pathlib import Path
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


RESULTS_COLUMNS = ("method", "metric", "value", "std_dev", "n_runs", SETTING)
_REPETITION = re.compile(r"^(?:seed|run|rep|repetition|repeat|trial|fold|iteration|iter)s?(?:_?(?:id|idx|index|no|nr))?$", re.IGNORECASE)


def _number(text: Any) -> float | None:
    try:
        value = float(str(text).strip())
    except (TypeError, ValueError):
        return None
    return value if math.isfinite(value) else None


def _merged(rows: list[dict[str, Any]], method: str, metric: str, setting: str) -> dict[str, Any] | None:
    """One row for `rows`: value = mean, std_dev over the values, n_runs = the runs they stand for. None when a value
    is not a number (nothing to average: the contract's message stays)."""
    values = [_number(r.get("value")) for r in rows]
    if any(v is None for v in values):
        return None
    nums = [v for v in values if v is not None]
    runs = sum(int(n) if (n := _number(r.get("n_runs"))) else 1 for r in rows)
    return {"method": method, "metric": metric, "value": f"{statistics.fmean(nums):.10g}",
            "std_dev": f"{statistics.stdev(nums):.10g}" if len(nums) > 1 else "0", "n_runs": str(runs), SETTING: setting}


def normalize_results(path: Path) -> list[str]:
    """`results.csv` put into its contract by the harness, where the experiment's own rows say what to do (§LXXII):
    repetitions (a `seed`/`run` column, or the same method, metric and setting twice) averaged into one row; another
    extra column a condition the experiment varied (`size` -> `setting` `size=32`); the aggregate row of a pair that has
    settings added (the mean over its settings); `key:value` read as `key=value`. 02 of 13.12 failed 67 times on
    "several rows" / "no aggregate row": the experiment ran, and the model could not reshape its file. What it did, in
    words; nothing when the file keeps the contract already or cannot be read (no method/metric/value, a value that is
    not a number): then the contract's message goes to the coder as before."""
    if not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        reader = csv.DictReader(handle)
        columns = [c.strip() for c in reader.fieldnames or []]
        rows = [{str(k).strip(): v for k, v in r.items() if k is not None} for r in reader]
    if not rows or any(c not in columns for c in ("method", "metric", "value")):
        return []
    done: list[str] = []
    extra = [c for c in columns if c and c not in RESULTS_COLUMNS]  # an empty name: a trailing comma
    repetition = [c for c in extra if _REPETITION.match(c)]
    folded = [c for c in extra if c not in repetition]
    if repetition:
        done.append(f"the columns {', '.join(repetition)} are repetitions: averaged")
    if folded:
        done.append(f"the columns {', '.join(folded)} are conditions: moved into `setting`")
    if "" in columns:
        done.append("a column without a name dropped")
    groups: dict[tuple[str, str, str], list[dict[str, Any]]] = {}
    for r in rows:
        parts = [str(r.get(SETTING) or "").replace(":", "=")] + [f"{c}={str(r.get(c)).strip()}" for c in folded if str(r.get(c) or "").strip()]
        setting = canonical_setting(";".join(p for p in parts if p.strip()))
        key = (str(r.get("method") or "").strip(), str(r.get("metric") or "").strip(), setting)
        groups.setdefault(key, []).append(r)
    out: list[dict[str, Any]] = []
    repeated = 0
    for (method, metric, setting), members in groups.items():
        if len(members) == 1 and not extra and "" not in columns:
            out.append({**{c: members[0].get(c, "") for c in RESULTS_COLUMNS}, SETTING: setting})
            continue
        repeated += len(members) > 1
        merged = _merged(members, method, metric, setting)
        if merged is None:
            return []
        if len(members) == 1:  # a column folded or dropped, the row itself kept
            merged.update({k: members[0].get(k) or "" for k in ("std_dev", "n_runs")})
        out.append(merged)
    if repeated and not repetition:
        done.append(f"{repeated} method+metric+setting with several rows: averaged")
    keys = {(r["method"], r["metric"], r[SETTING]) for r in out}
    lacking = sorted({(m, k) for m, k, s in keys if s} - {(m, k) for m, k, s in keys if not s})
    for method, metric in lacking:
        merged = _merged([r for r in out if (r["method"], r["metric"]) == (method, metric) and r[SETTING]], method, metric, "")
        if merged is None:
            return []
        out.append(merged)
    if lacking:
        done.append(f"aggregate rows (mean over the settings) added for {len(lacking)} method+metric")
    if not done and all(":" not in str(r.get(SETTING) or "") for r in rows):
        return []
    done += ["settings written `key=value`"] if any(":" in str(r.get(SETTING) or "") for r in rows) else []
    used = [c for c in RESULTS_COLUMNS if c in ("method", "metric", "value") or any(str(r.get(c) or "").strip() for r in out)]
    with path.open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=used, extrasaction="ignore")
        writer.writeheader()
        writer.writerows(out)
    return done
