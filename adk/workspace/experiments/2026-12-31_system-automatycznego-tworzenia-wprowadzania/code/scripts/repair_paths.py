"""Does the repair loop repair? Every file's attempts in order, from what the run left on disk (no adk/ import).

For each file of a run the outcomes of its attempts are read from events.jsonl (verdicts, rejected writes, rejected
answers) and cut into episodes at each PASS. An episode is
  first try   -- passed at once,
  fixed       -- passed after n failures (progress: the error changed on the way; stuck: the same error repeated),
  never fixed -- the run ended on a failure,
and it oscillates when an error comes back after another one. From agent_trace.jsonl: how often a builder sent the
same answer for the same file again, word for word, after being told it failed (the feedback was ignored).

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/repair_paths.py                        # the workspaces in adk/workspace/benchmarks
    .venv/Scripts/python.exe scripts/repair_paths.py --commits 14           # every benchmark commit, rerun tasks only
    .venv/Scripts/python.exe scripts/repair_paths.py --detail 02            # each file's path in task 02 (local)
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scorecard import BENCH, ROOT, TARGET, Commit, Folder, Source, _code, _git  # noqa: E402

BUILDERS = ("seed_coder", "seed_tester", "seed_writer")


@dataclass
class Episode:
    file: str
    fails: list[str] = field(default_factory=list)
    passed: bool = False

    @property
    def kind(self) -> str:
        if self.passed and not self.fails:
            return "first try"
        return "fixed" if self.passed else "never fixed"

    @property
    def stuck(self) -> bool:
        """At least three failures in a row with the same error."""
        return any(self.fails[i] == self.fails[i + 1] == self.fails[i + 2] for i in range(len(self.fails) - 2))

    @property
    def oscillates(self) -> bool:
        seen: list[str] = []
        for code in self.fails:
            if seen and code != seen[-1] and code in seen:
                return True
            seen.append(code)
        return False


@dataclass
class Run:
    label: str
    task: str
    episodes: list[Episode] = field(default_factory=list)
    answers: int = 0
    identical: int = 0
    identical_by_agent: Counter = field(default_factory=Counter)


def _events(src: Source, task: str) -> list[dict]:
    out = []
    for line in (src.read(f"{BENCH}/{task}/logs/events.jsonl") or "").splitlines():
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def _outcomes(events: list[dict]) -> list[tuple[str, str]]:
    """(file, outcome) in order; outcome is PASS or the code of the failure."""
    node_of: dict[str, str] = {}
    out: list[tuple[str, str]] = []
    for e in events:
        kind = e.get("event")
        if kind == "TASK_START" and e.get("task_id"):
            node_of[e["task_id"]] = _node(e.get("node"))
        elif kind == "VERDICT":
            if e.get("status") == "PASS":
                out.append((_node(e.get("node")), "PASS"))
            else:
                first = (e.get("findings") or [e.get("first_issue") or ""])[0]
                node = _node(e.get("node"))
                out.append((node if "#" in node else e.get("failed_file") or node, _code(str(first))))
        elif kind == "SPEC_WRITE_REJECTED":
            for v in (e.get("violations") or [])[:1]:
                t = TARGET.search(str(v))
                out.append(((t.group(1) or t.group(2)).split("#")[0] if t else "?", "write: " + _code(str(v))))
        elif kind == "BUILDER_ANSWER_REJECTED":
            out.append((node_of.get(e.get("task_id", ""), "?"), "answer: " + _answer_code(str(e.get("error") or ""))))
    return [(f, o) for f, o in out if f]


def _answer_code(error: str) -> str:
    low = error.lower()
    for needle, label in (
        ("not valid json", "invalid JSON"),
        ("never defined or imported", "undefined names"),
        ("syntax", "syntax error"),
        ("cut off", "cut off"),
        ("nothing from this answer was saved", "not saved"),
    ):
        if needle in low:
            return label
    code = _code(error)
    return code if code != "(other)" else " ".join(error.split()[:5])


def _node(value: object) -> str:
    """A file, or a thesis chapter (`thesis.md#ch2`); a subsection counts as its chapter."""
    node = str(value or "")
    base, _, anchor = node.partition("#")
    return f"{base}#{anchor.split('.')[0]}" if anchor.startswith("ch") else base


def _episodes(outcomes: list[tuple[str, str]]) -> list[Episode]:
    open_: dict[str, Episode] = {}
    done: list[Episode] = []
    for file, outcome in outcomes:
        ep = open_.setdefault(file, Episode(file))
        if outcome == "PASS":
            ep.passed = True
            done.append(open_.pop(file))
        else:
            ep.fails.append(outcome)
    return done + [ep for ep in open_.values() if ep.fails]


def _answers(src: Source, task: str, run: Run) -> None:
    """Builders' answers per (agent, file): an answer equal to the previous one for that file ignored the feedback."""
    last: dict[tuple[str, str], str] = {}
    for line in (src.read(f"{BENCH}/{task}/logs/agent_trace.jsonl") or "").splitlines():
        if '"phase": "answer"' not in line[:200]:
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        agent = Path(str(e.get("agent_md", "")).replace("\\", "/")).stem
        if agent not in BUILDERS:
            continue
        run.answers += 1
        out = e.get("parsed_output")
        files = sorted(_files(out)) or ["?"]
        digest = hashlib.sha1(str(e.get("raw_response", "")).strip().encode("utf-8")).hexdigest()
        for f in files:
            if last.get((agent, f)) == digest:
                run.identical += 1
                run.identical_by_agent[agent] += 1
                break
        for f in files:
            last[(agent, f)] = digest


def _files(out: object) -> set[str]:
    found: set[str] = set()
    if isinstance(out, dict):
        for k, v in out.items():
            if k in ("file", "target_file", "path") and isinstance(v, str):
                found.add(v)
            else:
                found |= _files(v)
    elif isinstance(out, list):
        for v in out:
            found |= _files(v)
    return found


def analyse(src: Source, task: str, answers: bool = True) -> Run:
    run = Run(src.label, task, _episodes(_outcomes(_events(src, task))))
    if answers:
        _answers(src, task, run)
    return run


def summary(r: Run) -> str:
    eps = r.episodes
    kinds = Counter(e.kind for e in eps)
    n = len(eps) or 1
    to_fix = [len(e.fails) for e in eps if e.kind == "fixed"]
    failing = [e for e in eps if e.fails]
    return (
        f"{r.label:<14} {r.task[:2]}  episodes={len(eps):<3} first={kinds['first try'] / n:>4.0%} "
        f"fixed={kinds['fixed'] / n:>4.0%} never={kinds['never fixed'] / n:>4.0%}  "
        f"fails-to-fix med={statistics.median(to_fix) if to_fix else '-':<4} max={max(to_fix) if to_fix else '-':<3} "
        f"stuck={sum(e.stuck for e in failing):<3} oscill={sum(e.oscillates for e in failing):<3} "
        f"same-answer={r.identical}/{r.answers}"
    )


def detail(r: Run) -> str:
    lines = []
    for e in r.episodes:
        steps: list[str] = []
        for code in e.fails:
            if steps and steps[-1].split(" ×")[0] == code:
                head, _, k = steps[-1].partition(" ×")
                steps[-1] = f"{head} ×{int(k or 1) + 1}"
            else:
                steps.append(code)
        tail = "PASS" if e.passed else "END"
        lines.append(f"  [{e.kind:<11}] {e.file}: {' → '.join(steps + [tail])}")
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", type=int, default=0)
    ap.add_argument("--detail", help="task prefix (e.g. 02): print every file's path")
    ap.add_argument("--no-answers", action="store_true", help="skip agent_trace.jsonl (faster over commits)")
    args = ap.parse_args()

    runs: list[Run] = []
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
                runs.append(analyse(src, task, not args.no_answers))
    else:
        src = Folder(ROOT)
        runs = [analyse(src, t, not args.no_answers) for t in src.tasks() if not args.detail or t.startswith(args.detail)]

    for r in runs:
        print(summary(r))
        if args.detail:
            print(detail(r))

    all_eps = [e for r in runs for e in r.episodes]
    by_code: dict[str, Counter] = defaultdict(Counter)
    for e in all_eps:
        if e.fails:
            by_code[e.fails[0]][e.kind] += 1
    print("\nfirst failure of an episode -> how the episode ended (all runs)")
    print(f"{'first failure':<40} {'episodes':>8} {'fixed':>6} {'never':>6} {'stuck':>6}")
    stuck: Counter = Counter(e.fails[0] for e in all_eps if e.fails and e.stuck)
    for code, c in sorted(by_code.items(), key=lambda kv: -sum(kv[1].values()))[:25]:
        total = sum(c.values())
        print(f"{code[:40]:<40} {total:>8} {c['fixed'] / total:>6.0%} {c['never fixed'] / total:>6.0%} {stuck[code]:>6}")
    agents: Counter = sum((r.identical_by_agent for r in runs), Counter())
    if agents:
        print("\nsame answer sent again for the same file:", ", ".join(f"{a} {n}" for a, n in agents.most_common()))


if __name__ == "__main__":
    main()
