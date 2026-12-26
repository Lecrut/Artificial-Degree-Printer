"""Is the harness getting better? A few numbers per run that compare across commits, and their trend.

scorecard.py says what each run left behind; by eye the table does not show whether later commits do better. This
script reduces every run to comparable numbers (no adk/ import, workspace files only, built on scorecard.score):

  ladder   -- how far the run got, one letter per stage reached (score = their count, 0..8):
              P plan built (H_BUILT)          C every code/entry/test vertex verified
              D the CSV holds the hypothesis's methods and metric      N no degenerate value in the CSV
              H hypothesis decided from the CSV                         W thesis compiled, no pointer left unresolved
              F PDF                                                     R the thesis reviewer accepted
  speed    -- active minutes to the plan, to the first experiment data, to the first full-thesis review;
  waste    -- first-try share (tasks done with no FAIL verdict and no rejected answer since their start; the
              harness's own `repair_attempts` is lowered by a test review and undercounts), rejected answers per 100
              LLM calls, verified vertices later undone (verified -> stale/failed/...) split into code and chapters
              (a chapter goes stale when the values it cites change: expected, not waste), LLM calls per verified vertex;
  thesis   -- prose words (without the harness's own gap list, pointers, and a repeated paragraph counted once),
              distinct citations, distinct figures, reviewer findings in its last round.

The trend block compares, per task, the mean of the last --recent runs with the runs before them, and counts how many
tasks moved the good way. Small samples: a move within the spread of the earlier runs is marked `~` (noise), `?` when there is one earlier run.

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/progress.py                 # every benchmark commit (default 20)
    .venv/Scripts/python.exe scripts/progress.py --commits 8 --recent 2
"""

from __future__ import annotations

import argparse
import json
import re
import statistics
import sys
from collections import defaultdict
from dataclasses import dataclass, field

from scorecard import BENCH, Commit, _git, _json, _time, score

LADDER = "PCDNHWFR"
UNDONE_FROM = "verified"
GAPS_HEADING = "## Braki i ograniczenia"  # the list the harness appends itself, not the writers' text
POINTER_CALL = re.compile(r"\\(?:ref_\w+|cite[a-z]*)\{[^}]*\}")
FIGURE_FILE = re.compile(r"figures/([\w.-]+\.(?:png|pdf|svg|jpe?g))")
FIGURE_POINTER = re.compile(r"\\ref_fig\{([^}:]+)")


@dataclass
class Run:
    label: str
    task: str
    ladder: str = ""
    m: dict[str, float | None] = field(default_factory=dict)


# Metric name -> (column header, True if higher is better, format).
METRICS: dict[str, tuple[str, bool, str]] = {
    "score": ("lad", True, "{:.0f}"),
    "min_plan": ("→plan", False, "{:.0f}"),
    "min_data": ("→data", False, "{:.0f}"),
    "min_review": ("→rev", False, "{:.0f}"),
    "first_try": ("1st%", True, "{:.0%}"),
    "rejected_per_100": ("rej", False, "{:.0f}"),
    "undone_code": ("undoC", False, "{:.0f}"),
    "undone_thesis": ("undoT", False, "{:.0f}"),
    "calls_per_verified": ("c/v", False, "{:.1f}"),
    "words": ("words", True, "{:.0f}"),
    "citations": ("cite", True, "{:.0f}"),
    "figures": ("fig", True, "{:.0f}"),
    "review_findings": ("revF", False, "{:.0f}"),
}


def measure(src: Commit, task: str) -> Run:
    card = score(src, task)
    o, states = card.outcome, card.process.get("_states", {})
    base = f"{BENCH}/{task}"
    graph = _json(src.read(f"{base}/evolved_adk/state/hypergraph.json") or src.read(f"{base}/state/hypergraph.json")) or {}
    kinds = {v: d.get("kind") for v, d in (graph.get("vertices") or {}).items() if isinstance(d, dict)}
    run = Run(src.label, task)
    ev = _event_metrics(src.read(f"{base}/logs/events.jsonl") or "")

    code = [states.get(v) for v, k in kinds.items() if k in ("code", "entry", "test")]
    decided = o["hypothesis"].startswith(("supported", "refuted"))
    in_csv = decided or o["hypothesis"] not in ("methods not in CSV", "metric not in CSV", "no hypothesis")
    thesis = src.read(f"{base}/thesis/thesis.md") or src.read(f"{base}/thesis.md") or ""
    compiled = src.read(f"{base}/thesis/thesis.compiled.md") or ""
    built = ev.pop("built")  # a run rejected at its plan keeps the previous run's files: they are not its stages
    stages = {
        "P": ev.pop("plan_built"),
        "C": bool(code) and all(s == "verified" for s in code),
        "D": o["csv"] and in_csv,
        "N": o["csv"] and not o["degenerate"],
        "H": decided,
        "W": bool(compiled) and not o["unresolved_pointers"],
        "F": o["pdf"],
        "R": ev.pop("accepted"),
    }
    stages.update({s: built and v for s, v in stages.items() if s not in "PC"})
    run.ladder = "".join(s if stages[s] else "." for s in LADDER)
    verified = sum(s == "verified" for s in states.values())
    calls = card.process.get("llm_calls") or 0
    run.m = {
        "score": float(sum(stages.values())),
        **ev,
        "calls_per_verified": calls / verified if verified else None,
        "words": float(_prose_words(thesis)) if thesis else None,
        "citations": float(len({k.strip() for g in re.findall(r"\\cite[a-z]*\{([^}]*)\}", thesis) for k in g.split(",")})) if thesis else None,
        "figures": float(len(set(FIGURE_FILE.findall(thesis)) | set(FIGURE_POINTER.findall(thesis)))) if thesis else None,
    }
    if calls and run.m.get("rejected_per_100") is not None:
        run.m["rejected_per_100"] = 100 * run.m["rejected_per_100"] / calls
    return run


def _prose_words(thesis: str) -> int:
    """Words the writers wrote: the harness's gap list cut off, pointers dropped, a repeated paragraph once."""
    text = POINTER_CALL.sub(" ", thesis.split(GAPS_HEADING, 1)[0])
    paragraphs = dict.fromkeys(p.strip() for p in re.split(r"\n\s*\n", text) if p.strip())
    return sum(len(re.findall(r"\w+", p)) for p in paragraphs)


def _event_metrics(text: str) -> dict:
    """Speed, waste and review numbers from events.jsonl; `plan_built`, `accepted` are popped into the ladder."""
    active, last, firsts = 0.0, None, {}
    done = first_try = rejected = 0
    undone = {"code": 0, "thesis": 0}
    clean = True  # no FAIL verdict and no rejected answer since the current task started
    state: dict[str, str] = {}
    review_findings, accepted, built = None, False, False
    for line in text.splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind, ts = e.get("event"), _time(e.get("ts"))
        if ts and last and 0 < (ts - last).total_seconds() < 600:
            active += (ts - last).total_seconds()  # as in scorecard: a long pause is an interruption, not work
        last = ts or last
        for name, trigger in (("min_plan", "H_BUILT"), ("min_data", "DATA_PRODUCED"), ("min_review", "THESIS_REVIEWED")):
            if kind == trigger and name not in firsts:
                firsts[name] = active / 60
        built = built or kind == "TASK_START"
        if kind == "TASK_START":
            clean = True
        elif kind == "TASK_DONE":
            done += 1
            first_try += clean
        elif kind == "TASK_FAILED":
            done += 1
        elif kind in ("BUILDER_ANSWER_REJECTED", "SPEC_WRITE_REJECTED"):
            rejected += 1
            clean = False
        elif kind == "VERDICT" and e.get("status") != "PASS" and not e.get("defense"):
            clean = False
        elif kind == "VERTEX_STATE":
            v, s = str(e.get("vertex")), str(e.get("state"))
            if state.get(v) == UNDONE_FROM and s != UNDONE_FROM:
                undone["thesis" if v.startswith("thesis.md") else "code"] += 1
            state[v] = s
        elif kind == "THESIS_REVIEWED":
            review_findings = float(len(e.get("findings") or []))
            accepted = accepted or bool(e.get("accepted"))
    return {
        "built": built,
        "plan_built": "min_plan" in firsts,
        "accepted": accepted,
        "min_plan": firsts.get("min_plan"),
        "min_data": firsts.get("min_data"),
        "min_review": firsts.get("min_review"),
        "first_try": first_try / done if done else None,
        "rejected_per_100": float(rejected) if text else None,  # turned into a rate in measure()
        "undone_code": float(undone["code"]) if text else None,
        "undone_thesis": float(undone["thesis"]) if text else None,
        "review_findings": review_findings,
    }


# --- reports ----------------------------------------------------------------------------------------------------------


def _cell(name: str, value: float | None) -> str:
    return "-" if value is None else METRICS[name][2].format(value)


def table(runs: list[Run]) -> str:
    head = f"{'run':<14} {'id':<3} {'ladder':<9}" + "".join(f"{h:>7}" for h, _, _ in METRICS.values())
    lines = [head]
    for task in sorted({r.task for r in runs}):
        for r in (r for r in runs if r.task == task):
            lines.append(f"{r.label:<14} {r.task[:2]:<3} {r.ladder:<9}" + "".join(f"{_cell(n, r.m.get(n)):>7}" for n in METRICS))
        lines.append("")
    return "\n".join(lines)


def trend(runs: list[Run], recent: int) -> str:
    """Per metric: per task, mean of the last `recent` runs against the earlier ones; how many tasks got better."""
    by_task: dict[str, list[Run]] = defaultdict(list)
    for r in runs:
        by_task[r.task].append(r)
    lines = [f"trend: last {recent} run(s) of each task vs its earlier runs  (+ better, - worse, ~ within earlier spread, ? one earlier run)", ""]
    lines.append(f"{'metric':<20} " + " ".join(f"{t[:2]:>18}" for t in sorted(by_task)) + "   verdict")
    for name, (_h, higher, _fmt) in METRICS.items():
        cells, better, worse = [], 0, 0
        for task in sorted(by_task):
            before = [v for r in by_task[task][:-recent] if (v := r.m.get(name)) is not None]
            after = [v for r in by_task[task][-recent:] if (v := r.m.get(name)) is not None]
            if not before or not after:
                cells.append(f"{'n/a':>18}")
                continue
            b, a = statistics.mean(before), statistics.mean(after)
            spread = statistics.pstdev(before) if len(before) > 1 else 0.0
            sign = "?" if len(before) < 2 else "~" if abs(a - b) <= spread or a == b else ("+" if (a > b) == higher else "-")
            better += sign == "+"
            worse += sign == "-"
            cells.append(f"{_cell(name, b):>7} → {_cell(name, a):>6} {sign}")
        verdict = "better" if better > worse else "worse" if worse > better else "flat"
        lines.append(f"{name:<20} " + " ".join(cells) + f"   {verdict} ({better}+/{worse}-)")
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", type=int, default=20, help="the last N benchmark commits (tasks rerun in each)")
    ap.add_argument("--recent", type=int, default=3, help="runs per task counted as 'now' in the trend")
    args = ap.parse_args()

    runs: list[Run] = []
    previous: dict[str, str | None] = {}
    log = _git("log", "--format=%h %cs %s", "--grep=^benchmarks", "-n", str(args.commits)).splitlines()
    for line in reversed(log):
        sha, date, *msg = line.split()
        src = Commit(sha, f"{date[5:]} {' '.join(msg[1:])}"[:14])
        for task in src.tasks():
            blob = src.blob(f"{BENCH}/{task}/logs/events.jsonl")
            if blob is None or blob == previous.get(task):
                continue  # not rerun in this commit
            previous[task] = blob
            runs.append(measure(src, task))
    print(f"ladder: {' '.join(LADDER)} = plan, code verified, data, non-degenerate, hypothesis, thesis compiled, PDF, review accepted")
    print("speed in active minutes; rej = rejected answers per 100 calls; undo = verified vertices undone; c/v = calls per verified vertex\n")
    print(table(runs))
    print(trend(runs, args.recent))


if __name__ == "__main__":
    main()
