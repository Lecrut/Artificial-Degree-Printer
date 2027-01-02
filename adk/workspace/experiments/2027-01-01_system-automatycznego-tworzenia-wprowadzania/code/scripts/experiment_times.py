"""How long the experiment runs take against their limits (§LXXIII.7): to tune `EXPERIMENT_TIMEOUT_S`
(`adk/tools/building/experiment_runner.py`; the smoke limit is a fifth of it).

Reads every `logs/experiment_times.jsonl` under the given run dirs (one line per run: mode smoke/full/plots,
seconds, limit_s, outcome ok/error/timeout) and prints per run and mode: the count, median, 90th percentile and
largest duration, the largest as a share of the limit, and the timeouts.

    python scripts/experiment_times.py adk/workspace/benchmarks [more dirs...]
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path


def _runs(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _report(name: str, runs: list[dict]) -> None:
    print(f"\n{name}")
    for mode in ("smoke", "full", "plots"):
        rows = [r for r in runs if r.get("mode") == mode]
        if not rows:
            continue
        seconds = sorted(float(r.get("seconds") or 0) for r in rows)
        limit = max(int(r.get("limit_s") or 0) for r in rows) or 1
        p90 = seconds[min(len(seconds) - 1, int(0.9 * len(seconds)))]
        timeouts = sum(r.get("outcome") == "timeout" for r in rows)
        print(
            f"  {mode:<5} n={len(rows):<3} median={statistics.median(seconds):7.1f}s  p90={p90:7.1f}s  "
            f"max={seconds[-1]:7.1f}s ({seconds[-1] / limit:4.0%} of {limit}s)  timeouts={timeouts}"
        )


def main(dirs: list[str]) -> None:
    files = sorted({p for d in dirs for p in Path(d).rglob("experiment_times.jsonl")})
    if not files:
        print("No experiment_times.jsonl found (runs before §LXXIII.7 did not record times).")
        return
    every: list[dict] = []
    for path in files:
        runs = _runs(path)
        every += runs
        _report(str(path.parent.parent), runs)
    full = [float(r["seconds"]) for r in every if r.get("mode") == "full" and r.get("outcome") == "ok"]
    if full:
        print(f"\nFull runs that finished: largest {max(full):.0f}s. A limit of about {1.5 * max(full):.0f}s leaves a 50% margin.")


if __name__ == "__main__":
    main(sys.argv[1:] or ["adk/workspace/benchmarks"])
