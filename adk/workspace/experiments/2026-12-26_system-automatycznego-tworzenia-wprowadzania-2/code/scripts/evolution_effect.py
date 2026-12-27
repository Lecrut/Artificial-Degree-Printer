"""Did evolution help? Per run: what layer 4 did, and whether each learned rule stopped the failure that triggered it.

For every AGENT_MUTATED the trigger is the failure shape (normalised `first_issue`) the mutated agent failed with
most often in the window before the rule; the rule "held" when that shape did not come back afterwards. For every
AGENT_SPLIT / AGENT_CREATED: calls and task results of the new agents after, beside the parent's before. Reads only
events.jsonl (no adk/ import); runs from git history with --commits.

Usage (repository root):
    python scripts/evolution_effect.py                      # working tree, every task
    python scripts/evolution_effect.py --commits 8          # the last 8 benchmark commits
"""
from __future__ import annotations

import argparse
import collections
import json
import re
import subprocess
from pathlib import Path

BENCH = "adk/workspace/benchmarks"
TASKS = ("01_rl_tictactoe", "02_ml_anomaly_detection", "03_graph_pathfinding", "04_federated_learning")
WINDOW_S = 20 * 60
_VOLATILE = re.compile(r"\d+(?:\.\d+)?|`[^`]*`|«[^»]*»|“[^”]*”")


def shape(issue: str) -> str:
    return _VOLATILE.sub("#", (issue or "").split(" -- ")[0] if " -- " in (issue or "") and "thesis.md" not in issue
                         else (issue or ""))[:70]


def _secs(ts: str) -> int:
    h, m, s = ts[11:19].split(":")
    return int(h) * 3600 + int(m) * 60 + int(s) + int(ts[8:10]) * 86400


def load(commit: str | None, task: str) -> list[dict]:
    rel = f"{BENCH}/{task}/logs/events.jsonl"
    if commit:
        raw = subprocess.run(["git", "show", f"{commit}:{rel}"], capture_output=True).stdout.decode("utf-8", "replace")
    else:
        p = Path(rel)
        raw = p.read_text(encoding="utf-8", errors="replace") if p.exists() else ""
    return [json.loads(line) for line in raw.splitlines() if line.strip()]


def task_results(events: list[dict], agents: set[str]) -> str:
    started = {e["task_id"]: e.get("agent") for e in events if e.get("event") == "TASK_START"}
    r = collections.Counter()
    for e in events:
        if e.get("event") in ("TASK_DONE", "TASK_FAILED") and started.get(e["task_id"]) in agents:
            r[e["event"]] += 1
            r["first_try"] += e["event"] == "TASK_DONE" and not e.get("repair_attempts")
    calls = sum(1 for e in events if e.get("event") == "LLM_CALL_START" and e.get("agent") in agents)
    return f"calls {calls}, done {r['TASK_DONE']} (first try {r['first_try']}), failed {r['TASK_FAILED']}"


def report(events: list[dict]) -> dict[str, int]:
    fails = [e for e in events if e.get("event") == "VERDICT" and e.get("status") == "FAIL"]
    arch = collections.Counter()
    for e in events:
        if e.get("event") == "LLM_CALL_START" and e.get("agent") == "evolution_architect":
            arch["calls"] += 1
    counts = collections.Counter(e.get("event") for e in events)
    print(f"  architect calls {arch['calls']}; mutated {counts['AGENT_MUTATED']}, rejected {counts['MUTATION_REJECTED']}, "
          f"split {counts['AGENT_SPLIT']}, created {counts['AGENT_CREATED']}, harness bugs {counts['HARNESS_BUG_REPORTED']}")
    held = 0
    mutations = [e for e in events if e.get("event") == "AGENT_MUTATED"]
    for m in mutations:
        d = m.get("details") or {}
        agent, t = d.get("agent"), _secs(m["ts"])
        own = [f for f in fails if f.get("failed_agent") == agent]
        before = collections.Counter(shape(f.get("first_issue")) for f in own if t - WINDOW_S <= _secs(f["ts"]) < t)
        if not before:
            print(f"   {m['ts'][11:16]} {agent}: no failure of its own in the {WINDOW_S // 60} min before (planning-stage rule)")
            continue
        trigger, n_before = before.most_common(1)[0]
        n_after = sum(1 for f in own if _secs(f["ts"]) > t and shape(f.get("first_issue")) == trigger)
        held += n_after == 0
        print(f"   {m['ts'][11:16]} {agent}: trigger x{n_before} -> after x{n_after} {'HELD' if n_after == 0 else 'came back'} | {trigger}")
    for s in (e for e in events if e.get("event") in ("AGENT_SPLIT", "AGENT_CREATED")):
        d = s.get("details") or {}
        kids = d.get("created_agents") or [d.get("agent_id")]
        t = s["ts"]
        print(f"   {t[11:16]} {s['event']} {d.get('archived_agent') or ''} -> {kids}")
        if d.get("archived_agent"):
            print(f"      parent before: {task_results([e for e in events if e['ts'] < t], {d['archived_agent']})}")
        for k in kids:
            print(f"      {k} after: {task_results([e for e in events if e['ts'] >= t], {k})}")
    return {"mutations": len(mutations), "held": held, "splits": counts["AGENT_SPLIT"] + counts["AGENT_CREATED"]}


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", type=int, default=0)
    args = ap.parse_args()
    commits = [None]
    if args.commits:
        log = subprocess.run(["git", "log", "--format=%h %s", "--grep=benchmarks", f"-{args.commits}"],
                             capture_output=True, text=True, encoding="utf-8").stdout.splitlines()
        commits = [line.split()[0] for line in reversed(log)]
    total = collections.Counter()
    for c in commits:
        for task in TASKS:
            events = load(c, task)
            if not events:
                continue
            print(f"## {c or 'working tree'} {task}")
            total.update(report(events))
    print(f"\nTOTAL: mutations {total['mutations']}, rule held against its trigger {total['held']}, "
          f"new agents (split/create) {total['splits']}")


if __name__ == "__main__":
    main()
