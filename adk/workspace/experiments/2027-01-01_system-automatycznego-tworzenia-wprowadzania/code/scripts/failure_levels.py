"""Where do the runs fail? Every failure of a run, by level and by agent, from events.jsonl only (no adk/ import).

A failure is a rejected answer (BUILDER_ANSWER_REJECTED, SPEC_WRITE_REJECTED), a FAIL verdict, a failed experiment
run (DATA_FAILED) or a rejected plan (PLAN_REJECTED). Each is put on one level by its message:

  answer    -- the model's answer itself: invalid JSON, cut off, names never defined, not saved
  contract  -- the harness's own rules on a written file: interface/API, magic numbers, audit, stubs
  test      -- a test fails, a type error (mypy)
  runtime   -- the code raises when run (traceback)
  csv       -- results.csv has a shape the harness does not take
  pointer   -- a thesis pointer (\\ref_ast / \\ref_csv / \\ref_fig) that does not resolve or is refused
  text      -- other thesis checks (script, language, structure, author request)
  plan      -- the plan rejected before building
  other

Per level: how many failures, on how many files, how many repeated the failure before it on the same file word for
word (stuck), and how many files ended verified. The question it answers: is a run losing its calls on the model's
work (test, runtime) or on our own rules (contract, csv, pointer)?

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/failure_levels.py                   # the workspaces in adk/workspace/benchmarks
    .venv/Scripts/python.exe scripts/failure_levels.py --commits 10      # every benchmark commit, rerun tasks only
    .venv/Scripts/python.exe scripts/failure_levels.py --examples 3      # the most frequent messages of each level
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scorecard import BENCH, ROOT, Commit, Folder, Source, _git  # noqa: E402

LEVELS = ("answer", "contract", "test", "runtime", "csv", "pointer", "text", "plan", "other")
_RULES = [
    ("csv", r"results\.csv has|results\.csv (?:is|lacks|misses)|no aggregate row"),
    ("pointer", r"\\ref_(?:ast|csv|fig|lit)|POINTER|pointer"),
    ("runtime", r"Traceback|raises |RuntimeError|Exception:"),
    ("answer", r"invalid JSON|cut off|CUT_OFF|never defined or imported|nothing from this answer was saved|not saved|"
               r"answer break|empty answer|no JSON"),
    ("test", r"^tests/|test_\w+\.py|TYPE_ERROR|assert|pytest"),
    ("contract", r"API_MISSING|SIGNATURE|MAGIC_NUMBER|NOT_IMPLEMENTED|CODE_AUDIT|STUB|interface|declares|outline promises|"
                 r"UNDECLARED|IMPORT|contract|spec"),
    ("text", r"thesis|Chapter|section|AUTHOR_|Letters of another script|heading|language|words"),
]
_RULES_RE = [(level, re.compile(rx, re.IGNORECASE | re.MULTILINE)) for level, rx in _RULES]
_NUM = re.compile(r"\d+")


def level_of(message: str) -> str:
    return next((level for level, rx in _RULES_RE if rx.search(message)), "other")


def _shape(message: str) -> str:
    return _NUM.sub("#", " ".join(message.split()))[:90]


def _events(src: Source, task: str) -> list[dict]:
    out = []
    for line in (src.read(f"{BENCH}/{task}/logs/events.jsonl") or "").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def failures(events: list[dict]) -> tuple[list[tuple[str, str, str, str]], dict[str, str]]:
    """((level, agent, file, message) per failure, in order; the last state of each file)."""
    out: list[tuple[str, str, str, str]] = []
    agent_of_task: dict[str, str] = {}
    node_of_task: dict[str, str] = {}
    last_task = ""
    states: dict[str, str] = {}
    for e in events:
        kind, task = e.get("event"), str(e.get("task_id") or "")
        if kind == "TASK_START":
            last_task = task
            agent_of_task[task] = str(e.get("agent") or e.get("assigned_agent") or "")
            node_of_task[task] = str(e.get("node") or e.get("target_node") or "")
        elif kind == "VERTEX_STATE":
            states[str(e.get("vertex") or e.get("node") or "")] = str(e.get("state") or "")
        elif kind == "VERDICT" and e.get("status") == "FAIL":
            msg = str(e.get("first_issue") or "")
            out.append((level_of(msg), str(e.get("failed_agent") or agent_of_task.get(task, "")), str(e.get("failed_file") or e.get("node") or ""), msg))
        elif kind == "BUILDER_ANSWER_REJECTED":
            msg = str(e.get("error") or "")
            out.append((level_of(msg), str(e.get("agent") or ""), node_of_task.get(task, ""), msg))
        elif kind == "SPEC_WRITE_REJECTED":
            msg = "; ".join(map(str, e.get("violations") or []))
            out.append(("contract", agent_of_task.get(last_task, ""), node_of_task.get(last_task, ""), msg))
        elif kind == "DATA_FAILED":
            msg = str(e.get("error") or "")
            out.append(("csv" if level_of(msg) == "csv" else "runtime", "seed_coder", "results.csv", msg))
        elif kind == "PLAN_REJECTED":
            msg = "; ".join(map(str, e.get("violations") or []))
            out.append(("plan", "planner", "plan", msg))
    return out, states


def report(label: str, found: list[tuple[str, str, str, str]], states: dict[str, str], calls: int, examples: int) -> str:
    lines = [f"\n== {label}: {len(found)} failures, {calls} LLM calls"]
    by_level: dict[str, list[tuple[str, str, str, str]]] = defaultdict(list)
    for f in found:
        by_level[f[0]].append(f)
    last_on_file: dict[str, str] = {}
    stuck: Counter = Counter()
    for level, _agent, file, msg in found:
        if last_on_file.get(file) == _shape(msg):
            stuck[level] += 1
        last_on_file[file] = _shape(msg)
    lines.append(f"  {'level':9} {'fails':>5} {'share':>6} {'files':>5} {'stuck':>5} {'files verified':>14}   agents")
    for level in LEVELS:
        rows = by_level.get(level)
        if not rows:
            continue
        files = {r[2] for r in rows}
        verified = sum(1 for f in files if any(states.get(v) == "verified" for v in states if v == f or v.startswith(f + "#")))
        agents = Counter(r[1] or "?" for r in rows).most_common(3)
        lines.append(
            f"  {level:9} {len(rows):5} {len(rows) / max(len(found), 1):6.0%} {len(files):5} {stuck[level]:5} "
            f"{verified:6}/{len(files):<7}   " + ", ".join(f"{a} {n}" for a, n in agents)
        )
        for shape, n in Counter(_shape(r[3]) for r in rows).most_common(examples):
            lines.append(f"      x{n:<3} {shape}")
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", type=int, default=0)
    ap.add_argument("--examples", type=int, default=2)
    args = ap.parse_args()

    runs: list[tuple[str, list[dict]]] = []
    if args.commits:
        log = _git("log", "--format=%h %cs %s", "--grep=^benchmarks", "-n", str(args.commits)).splitlines()
        previous: dict[str, str | None] = {}
        for line in reversed(log):
            sha, date, *msg = line.split()
            src = Commit(sha, f"{date[5:]} {' '.join(msg[1:])}"[:14])
            for task in src.tasks():
                blob = src.blob(f"{BENCH}/{task}/logs/events.jsonl")
                if blob is None or blob == previous.get(task):
                    continue
                previous[task] = blob
                runs.append((f"{date[5:]} {task}", _events(src, task)))
    else:
        src = Folder(ROOT)
        runs = [(f"local {t}", _events(src, t)) for t in src.tasks()]

    totals: Counter = Counter()
    trend: list[str] = []
    for label, events in runs:
        found, states = failures(events)
        calls = sum(1 for e in events if e.get("event") == "LLM_CALL_END")
        print(report(label, found, states, calls, args.examples))
        per = Counter(f[0] for f in found)
        totals.update(per)
        trend.append(f"  {label:34} {calls:5} " + " ".join(f"{per.get(lv, 0):6}" for lv in LEVELS))

    print("\n== failures by level, run by run")
    print(f"  {'run':34} {'calls':>5} " + " ".join(f"{lv:>6}" for lv in LEVELS))
    print("\n".join(trend))
    total = sum(totals.values())
    print(f"  {'all':34} {'':5} " + " ".join(f"{totals.get(lv, 0) / max(total, 1):6.0%}" for lv in LEVELS))


if __name__ == "__main__":
    main()
