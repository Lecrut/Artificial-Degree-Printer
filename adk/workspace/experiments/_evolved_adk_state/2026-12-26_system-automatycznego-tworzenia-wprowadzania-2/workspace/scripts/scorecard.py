"""Score benchmark runs from what they left on disk, independently of the harness's own verdicts.

The harness grades itself (`verified`, `COMPLETED`); 02 of 7.12 was COMPLETED with F1 = 0. This script imports nothing
from adk/ and reads only workspace files, so a change to the harness cannot change how its output is judged.

Three levels per run:
  1. outcome  -- PDF present, results.csv present, the hypothesis's methods in it (exactly / only after normalising),
                 degenerate values, the hypothesis decided from the CSV here (not the harness's word), pointers left
                 unresolved in the compiled thesis;
  2. process  -- status, replans, LLM calls, minutes, vertex states, longest streak of FAIL verdicts on one file;
  3. rules    -- per rule code (MAGIC_NUMBER, NOT_IMPLEMENTED, ...): firings, targets, how many targets ended verified.

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/scorecard.py                       # the workspaces in adk/workspace/benchmarks
    .venv/Scripts/python.exe scripts/scorecard.py --commits 14          # every benchmark commit, rerun tasks only
    .venv/Scripts/python.exe scripts/scorecard.py --commits 14 --rules  # plus the rule table over all of them
    .venv/Scripts/python.exe scripts/scorecard.py --json out.json       # the cards as JSON
"""

from __future__ import annotations

import argparse
import csv
import io
import json
import math
import re
import subprocess
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BENCH = "adk/workspace/benchmarks"
RULE = re.compile(r"(?:^| -- )([A-Z][A-Z0-9_]{2,})(?=[ :\[]|$)")  # `RULE [file]: ...` or `file -- RULE: ...`
EXCEPTION = re.compile(r"\b([A-Z]\w*(?:Error|Exception))\b")
TARGET = re.compile(r"\[([^\]\s]+\.\w+(?:#[\w.]+)?)\]|^([\w./]+\.\w+(?:#[\w.]+)?) -- ")
POINTER = re.compile(r"\\ref_\w+\{")


# --- sources: a local folder or a commit, read the same way ------------------------------------------------------------


class Source:
    def read(self, rel: str) -> str | None: ...
    def exists(self, rel: str) -> bool: ...
    def tasks(self) -> list[str]: ...
    def blob(self, rel: str) -> str | None: ...


class Folder(Source):
    def __init__(self, root: Path) -> None:
        self.root, self.label = root, "local"

    def read(self, rel: str) -> str | None:
        p = self.root / rel
        return p.read_text(encoding="utf-8", errors="replace") if p.is_file() else None

    def exists(self, rel: str) -> bool:
        p = self.root / rel
        return p.is_file() and p.stat().st_size > 0

    def tasks(self) -> list[str]:
        return sorted(p.name for p in (self.root / BENCH).iterdir() if p.is_dir() and p.name[:2].isdigit())

    def blob(self, rel: str) -> str | None:
        return None


class Commit(Source):
    def __init__(self, sha: str, label: str) -> None:
        self.sha, self.label = sha, label
        out = _git("ls-tree", "-r", "-l", sha, BENCH)
        self.files: dict[str, tuple[str, int]] = {}
        for line in out.splitlines():
            meta, path = line.split("\t", 1)
            _mode, _kind, blob, size = meta.split()
            self.files[path] = (blob, int(size) if size.isdigit() else 0)

    def read(self, rel: str) -> str | None:
        if rel not in self.files:
            return None
        return _git("show", f"{self.sha}:{rel}")

    def exists(self, rel: str) -> bool:
        return self.files.get(rel, ("", 0))[1] > 0

    def tasks(self) -> list[str]:
        return sorted({p.split("/")[3] for p in self.files if p.count("/") > 3 and p.split("/")[3][:2].isdigit()})

    def blob(self, rel: str) -> str | None:
        return self.files.get(rel, (None, 0))[0]


def _git(*args: str) -> str:
    return subprocess.run(["git", *args], cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="replace").stdout


# --- one run ----------------------------------------------------------------------------------------------------------


@dataclass
class Card:
    label: str
    task: str
    outcome: dict = field(default_factory=dict)
    process: dict = field(default_factory=dict)
    rules: list = field(default_factory=list)  # (rule, target) per firing, in order


def _norm(name: str) -> str:
    """`RandomSubspaceEnsemble`, `random_subspace_ensemble` and `random-subspace` compare alike."""
    return re.sub(r"[^a-z0-9]", "", name.lower())


def _results(text: str) -> dict[str, dict[str, float]]:
    """method -> metric -> value, from the long (method, metric, value) or the wide (method, m1, m2, ...) form."""
    rows = list(csv.DictReader(io.StringIO(text)))
    table: dict[str, dict[str, float]] = defaultdict(dict)
    for r in rows:
        method = (r.get("method") or "").strip()
        if not method:
            continue
        if "metric" in r and "value" in r:
            if (r.get("setting") or "").strip():
                continue  # a sweep row; the comparison is on the default setting
            table[method][r["metric"].strip()] = _num(r["value"])
        else:
            for k, v in r.items():
                if k and k != "method" and _num(v) is not None:
                    table[method][k.strip()] = _num(v)
    return {m: {k: v for k, v in d.items() if v is not None} for m, d in table.items()}


def _num(v: object) -> float | None:
    try:
        return float(str(v).strip())
    except ValueError:
        return None


def _match(name: str, methods: list[str]) -> tuple[str | None, bool]:
    if name in methods:
        return name, True
    by_norm = [m for m in methods if _norm(m) == _norm(name) or (_norm(m) and _norm(m) in _norm(name))]
    return (by_norm[0] if len(by_norm) == 1 else None), False


def _degenerate(table: dict[str, dict[str, float]]) -> list[str]:
    out = []
    metrics = sorted({k for d in table.values() for k in d})
    for metric in metrics:
        values = {m: d[metric] for m, d in table.items() if metric in d}
        if any(math.isnan(v) or math.isinf(v) for v in values.values()):
            out.append(f"{metric}: NaN/inf")
        zero = [m for m, v in values.items() if v == 0]
        if zero and len(zero) < len(values):
            out.append(f"{metric}=0 for {','.join(zero)} only")
        if len(values) > 1 and len(set(values.values())) == 1:
            out.append(f"{metric}: same value for every method")
    return out


def score(src: Source, task: str) -> Card:
    base = f"{BENCH}/{task}"
    card = Card(src.label, task)
    o, p = card.outcome, card.process

    blueprint = _json(src.read(f"{base}/academic_blueprint.json")) or {}
    hyp = blueprint.get("hypothesis") if isinstance(blueprint.get("hypothesis"), dict) else {}
    o["pdf"] = src.exists(f"{base}/thesis/thesis.pdf") or src.exists(f"{base}/thesis.pdf")
    csv_text = src.read(f"{base}/results/results.csv") or src.read(f"{base}/results.csv")
    o["csv"] = bool(csv_text)
    table = _results(csv_text) if csv_text else {}
    o["methods_in_csv"] = sorted(table)
    o["degenerate"] = _degenerate(table)

    decided = "no hypothesis"
    if hyp:
        method, exact_m = _match(str(hyp.get("method", "")), list(table))
        baseline, exact_b = _match(str(hyp.get("baseline", "")), list(table))
        o["names_exact"] = bool(method and baseline and exact_m and exact_b)
        metric, better = str(hyp.get("metric", "")), str(hyp.get("better", "higher"))
        if not (method and baseline):
            decided = "methods not in CSV"
        elif metric not in table[method] or metric not in table[baseline]:
            decided = "metric not in CSV"
        else:
            a, b = table[method][metric], table[baseline][metric]
            wins = a > b if better == "higher" else a < b
            decided = f"{'supported' if wins else 'refuted'} ({metric} {a:.3g} vs {b:.3g})"
    o["hypothesis"] = decided

    compiled = src.read(f"{base}/thesis/thesis.compiled.md") or ""
    thesis = src.read(f"{base}/thesis/thesis.md") or src.read(f"{base}/thesis.md") or ""
    o["thesis_words"] = len(re.findall(r"\w+", thesis))
    o["chapters"] = len(re.findall(r"(?m)^## ", thesis))
    o["unresolved_pointers"] = len(POINTER.findall(compiled)) + compiled.count("??")

    summary = _json(src.read(f"{BENCH}/benchmark_summary.json")) or {}
    entry = next((t for t in summary.get("tasks", []) if isinstance(t, dict) and t.get("task_id") == task), {})
    p["status"] = entry.get("orchestrator_status") or "?"
    p["replans"] = entry.get("replan_count")
    tele = entry.get("llm_telemetry") or {}
    p["llm_calls"] = tele.get("total_calls") or tele.get("calls")

    graph = _json(src.read(f"{base}/evolved_adk/state/hypergraph.json") or src.read(f"{base}/state/hypergraph.json")) or {}
    states = {v: d.get("state") for v, d in (graph.get("vertices") or {}).items() if isinstance(d, dict)}
    p["vertices"] = dict(Counter(states.values()))
    p["verified_share"] = round(sum(s == "verified" for s in states.values()) / len(states), 2) if states else None

    _events(src.read(f"{base}/logs/events.jsonl") or "", card, states)
    return card


def _json(text: str | None) -> dict | None:
    try:
        return json.loads(text) if text else None
    except json.JSONDecodeError:
        return None


def _events(text: str, card: Card, states: dict[str, str | None]) -> None:
    p = card.process
    streak: dict[str, int] = defaultdict(int)
    longest, loops, calls, active, last = 0, 0, 0, 0.0, None
    for line in text.splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind, ts = e.get("event"), _time(e.get("ts"))
        if ts and last and 0 < (ts - last).total_seconds() < 600:
            active += (ts - last).total_seconds()  # a pause over 10 minutes is an interrupted run, not work
        last = ts or last
        if kind == "LLM_CALL_END":
            calls += 1
        if kind == "VERDICT" and e.get("failed_file"):
            f = e["failed_file"]
            if e.get("status") == "PASS":
                streak[f] = 0
            else:
                streak[f] += 1
                longest = max(longest, streak[f])
                loops += streak[f] == 3
        elif kind == "VERDICT" and e.get("status") == "PASS":
            streak[str(e.get("node", "")).split("#")[0]] = 0
        for text_ in _violations(e):
            t = TARGET.search(text_)
            target = (t.group(1) or t.group(2)) if t else str(e.get("module") or e.get("node") or e.get("failed_file") or "?")
            card.rules.append((_code(text_), target, kind))
    p["llm_calls"] = p.get("llm_calls") or calls
    p["minutes"] = round(active / 60)
    p["longest_fail_streak"] = longest
    p["loops_3plus"] = loops
    card.process["_states"] = states


def _code(text: str) -> str:
    """The rule's code; a finding without one is named by what failed (a test's assert, an exception, a timeout)."""
    if m := RULE.search(text):
        return m.group(1)
    for needle, label in _BUCKETS:
        if needle in text:
            return label
    if found := EXCEPTION.findall(text):
        return f"(raises {found[-1]})"  # in a traceback the last one is what was raised
    if "assert" in text or "Pytest failure" in text:
        return "(test fails)"
    if re.search(r"thesis\.md|LaTeX|math mode", text):
        return "(thesis text)"
    return "(other)"


_BUCKETS = [
    ("\\ref_", "(pointer unresolved)"),
    ("experiment exceeded", "(experiment timeout)"),
    ("hung and was stopped", "(test hangs)"),
    ("No results exist yet", "(no results yet)"),
    ("did not produce results.csv", "(experiment writes no results)"),
    ("has no row for the declared metric", "(experiment writes no results)"),
    ("exactly 0 in every run", "(metric measures nothing)"),
    ("Import contract violation", "(import of an undefined name)"),
]


def _violations(e: dict) -> list[str]:
    kind = e.get("event")
    if kind == "SPEC_WRITE_REJECTED":
        return [str(v) for v in e.get("violations") or []]
    if kind in ("PLAN_MODULE_CHECKED", "PLAN_OUTLINE_CHECKED"):
        return [str(v) for v in e.get("problems") or []]
    if kind == "PLAN_CHECKED":
        return [str(v) for v in (e.get("blockers") or {}).get("code") or []]
    if kind == "VERDICT" and e.get("status") != "PASS":
        return [str(v) for v in e.get("findings") or []][:1] or [str(e.get("first_issue") or "")]
    return []


def _time(ts: object):
    from datetime import datetime

    try:
        return datetime.fromisoformat(str(ts).replace("Z", "+00:00"))
    except ValueError:
        return None


# --- reports ----------------------------------------------------------------------------------------------------------


def row(c: Card) -> str:
    o, p = c.outcome, c.process
    flags = []
    if not o["pdf"]:
        flags.append("no PDF")
    if not o["csv"]:
        flags.append("no CSV")
    if o.get("names_exact") is False:
        flags.append("method names differ")
    flags += o["degenerate"][:2]
    if o["unresolved_pointers"]:
        flags.append(f"{o['unresolved_pointers']} unresolved refs")
    return (
        f"{c.label:<14} {c.task[:2]}  {p['status'][:20]:<20} r{p['replans'] if p['replans'] is not None else '?':<3} "
        f"{p.get('minutes') or '?':>4}m {p['llm_calls'] or '?':>4}c  ver={p['verified_share'] if p['verified_share'] is not None else '?':<4} "
        f"streak={p['longest_fail_streak']:<2} loops={p['loops_3plus']:<2} | {o['hypothesis'][:40]:<40} | {'; '.join(flags)}"
    )


def rule_table(cards: list[Card]) -> str:
    fired: Counter = Counter()
    targets: dict[str, set] = defaultdict(set)
    ended_ok: dict[str, set] = defaultdict(set)
    runs: dict[str, set] = defaultdict(set)
    worst: Counter = Counter()
    for c in cards:
        states = c.process.get("_states", {})
        per_target = Counter((r, t) for r, t, _ in c.rules)
        for (rule, target), n in per_target.items():
            key = (c.label, c.task, target)
            fired[rule] += n
            targets[rule].add(key)
            runs[rule].add((c.label, c.task))
            worst[rule] = max(worst[rule], n)
            if states.get(target) == "verified" or states.get(target.split("#")[0]) == "verified":
                ended_ok[rule].add(key)
    lines = [f"{'rule':<32} {'fired':>6} {'runs':>5} {'targets':>8} {'ended verified':>15} {'max on one':>11}"]
    for rule, n in fired.most_common():
        t = len(targets[rule])
        lines.append(f"{rule:<32} {n:>6} {len(runs[rule]):>5} {t:>8} {len(ended_ok[rule]):>8} ({len(ended_ok[rule]) / t:>4.0%}) {worst[rule]:>11}")
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", type=int, default=0, help="score the last N benchmark commits (tasks rerun in each)")
    ap.add_argument("--rules", action="store_true", help="print the rule table over every scored run")
    ap.add_argument("--json", type=Path, help="write the cards to this file")
    args = ap.parse_args()

    cards: list[Card] = []
    if args.commits:
        log = _git("log", "--format=%h %cs %s", "--grep=^benchmarks", "-n", str(args.commits)).splitlines()
        previous: dict[str, str | None] = {}
        for line in reversed(log):
            sha, date, *msg = line.split()
            src = Commit(sha, f"{date[5:]} {' '.join(msg[1:])}"[:14])
            for task in src.tasks():
                blob = src.blob(f"{BENCH}/{task}/logs/events.jsonl")
                if blob is None or blob == previous.get(task):
                    continue  # not rerun in this commit
                previous[task] = blob
                cards.append(score(src, task))
    else:
        src = Folder(ROOT)
        cards = [score(src, t) for t in src.tasks()]

    print("run            id  status               replans time calls verified  FAIL streak | hypothesis (from CSV) | flags")
    for c in cards:
        print(row(c))
    if args.rules:
        print()
        print(rule_table(cards))
    if args.json:
        args.json.write_text(
            json.dumps([{"run": c.label, "task": c.task, "outcome": c.outcome, "process": {k: v for k, v in c.process.items() if k != "_states"}} for c in cards], ensure_ascii=False, indent=1),
            encoding="utf-8",
        )


if __name__ == "__main__":
    main()
