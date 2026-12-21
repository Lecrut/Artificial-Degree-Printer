"""How loaded each agent was in a run: prompt sizes, failure share by size and mode, the largest inputs (§LXXIII).

Uses `events.jsonl` for outcomes (the same `call_outcomes` the Evolution Architect gets) and `llm_interactions.jsonl`
for what each call really carried (instructions vs each payload field), so it works on runs from before
`payload_chars` was logged.

    python scripts/agent_loads.py adk/workspace/benchmarks/04_federated_learning [more run dirs...]
"""

from __future__ import annotations

import json
import statistics
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from adk.orchestration.evolution.agent_load import call_outcomes, read_events  # noqa: E402


def _interactions(path: Path) -> list[dict]:
    out = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _size(v) -> int:
    return len(v) if isinstance(v, str) else len(json.dumps(v, ensure_ascii=False))


def report(run: Path) -> None:
    logs = run / "logs"
    events = read_events(logs / "events.jsonl")
    inter = _interactions(logs / "llm_interactions.jsonl")
    agents = sorted({str(e.get("agent")) for e in events if e.get("event") == "LLM_CALL_START"})
    print(f"\n=== {run.name} ===")
    print(f"{'agent':28} {'calls':>5} {'med kch':>7} {'max kch':>7} {'instr kch':>9} {'fail':>5} "
          f"{'short/long':>11} {'write/repair':>12}  largest inputs (median kch)")
    for a in agents:
        calls = call_outcomes(events, a)
        if not calls:
            continue
        mine = [i for i in inter if i.get("agent") == a]
        sizes = [c["prompt_chars"] for c in calls]
        instr = statistics.median(len(i.get("system_prompt") or "") for i in mine) if mine else 0
        fields: dict[str, list[int]] = {}
        for i in mine:
            for k, v in (i.get("user_payload") or {}).items():
                fields.setdefault(k, []).append(_size(v))
        top = sorted(((k, statistics.median(v)) for k, v in fields.items()), key=lambda kv: -kv[1])[:4]
        fail = sum(c["failed"] for c in calls) / len(calls)
        by = sorted(calls, key=lambda c: c["prompt_chars"])
        h = len(by) // 2
        halves = (f"{sum(c['failed'] for c in by[:h]) / h:.0%}/{sum(c['failed'] for c in by[h:]) / (len(by) - h):.0%}"
                  if len(by) >= 6 else "-")
        modes = []
        for m in ("write", "repair"):
            cs = [c for c in calls if c["mode"] == m]
            modes.append(f"{sum(c['failed'] for c in cs) / len(cs):.0%}({len(cs)})" if cs else "-")
        print(f"{a:28} {len(calls):5} {statistics.median(sizes) / 1000:7.1f} {max(sizes) / 1000:7.1f} "
              f"{instr / 1000:9.1f} {fail:5.0%} {halves:>11} {'/'.join(modes):>12}  "
              + ", ".join(f"{k} {v / 1000:.1f}" for k, v in top))


if __name__ == "__main__":
    for arg in sys.argv[1:]:
        report(Path(arg))
