"""The final review of each benchmark task, round by round: how many findings, of which kind, and how many of them are
errors of the language (`language_error`, 13.12) and how many of those the harness dropped as empty (§LXX) — to
compare runs by numbers, not by reading the theses.

A round's findings are the `THESIS_REVIEWED` event of the task's `events.jsonl`: those still open from the round before,
and the new ones by who gave them (`source`: `thesis_reviewer` or `redteam_critic_guard`). Kind and source are logged
since 13.12; a finding of an older log has neither (`(bez rodzaju)`, `?`).

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/review_findings.py                     # the benchmarks in the workspace now
    .venv/Scripts/python.exe scripts/review_findings.py --ref b2a18f3       # a committed run ("benchmarks 12.12")
    .venv/Scripts/python.exe scripts/review_findings.py --ref b2a18f3 --ref HEAD   # two runs side by side
    .venv/Scripts/python.exe scripts/review_findings.py --examples 3        # also the first passages of each kind
"""

from __future__ import annotations

import argparse
import json
import re
import subprocess
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
BENCHMARKS = "adk/workspace/benchmarks"
LANGUAGE = "language_error"
NO_KIND = "(bez rodzaju)"
_SECTION = re.compile(r"\b(\d+\.\d+)\b")


def _events(text: str) -> list[dict]:
    return [json.loads(line) for line in text.splitlines() if line.strip()]


def _runs(ref: str | None) -> dict[str, list[dict]]:
    """task -> its events: from the workspace, or from the commit `ref`."""
    if ref is None:
        return {p.parent.parent.name: _events(p.read_text(encoding="utf-8")) for p in sorted((ROOT / BENCHMARKS).glob("*/logs/events.jsonl"))}
    names = subprocess.run(["git", "ls-tree", "-r", "--name-only", ref, BENCHMARKS], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    found: dict[str, list[dict]] = {}
    for name in sorted(n for n in names.splitlines() if re.fullmatch(rf"{BENCHMARKS}/[^/]+/logs/events\.jsonl", n)):
        text = subprocess.run(["git", "show", f"{ref}:{name}"], cwd=ROOT, capture_output=True, check=True).stdout.decode("utf-8")
        found[name.split("/")[-3]] = _events(text)
    return found


def _kind(finding: dict) -> str:
    if finding.get("blocking_kind"):
        return str(finding["blocking_kind"])
    return NO_KIND if finding.get("blocking") else "minor"


def report(label: str, runs: dict[str, list[dict]], examples: int) -> None:
    print(f"\n=== {label}")
    for task, events in runs.items():
        rounds = [e for e in events if e.get("event") == "THESIS_REVIEWED"]
        end = next((e for e in reversed(events) if e.get("event") in ("RUN_END", "RUN_STOPPED")), {})
        if not rounds:
            print(f"{task}: bez recenzji ({end.get('status') or end.get('reason', '?')[:60]})")
            continue
        print(f"{task}:")
        before: set = set()
        # Language findings the harness dropped as empty before each round's verdict (`LANGUAGE_FINDINGS_DROPPED`, §LXX).
        dropped, pending = [], Counter()
        for e in events:
            if e.get("event") == "LANGUAGE_FINDINGS_DROPPED":
                pending.update(f.get("dropped", "?") for f in e.get("findings") or [])
            elif e.get("event") == "THESIS_REVIEWED":
                dropped.append(pending)
                pending = Counter()
        for r, gone in zip(rounds, dropped):
            findings = r.get("findings") or []
            kinds = Counter(_kind(f) for f in findings)
            language = [f for f in findings if _kind(f) == LANGUAGE]
            sections = Counter(m.group(1) for f in language if (m := _SECTION.search(f.get("problem", ""))))
            verdict = "przyjęta" if r.get("accepted") else "odesłana"
            carried = sum(f.get("id") in before for f in findings)
            sources = Counter(f.get("source") or "?" for f in findings if f.get("id") not in before)
            print(f"  runda {r.get('round')}: {len(findings)} uwag ({verdict}), językowych {len(language)}"
                  f" | {', '.join(f'{k} {n}' for k, n in kinds.most_common())}")
            print(f"    z poprzedniej rundy {carried}, nowe: {', '.join(f'{k} {n}' for k, n in sources.most_common()) or '0'}")
            if gone:
                print(f"    językowe odrzucone przez harness: {sum(gone.values())} ({', '.join(f'{k} {n}' for k, n in gone.most_common())})")
            before = {f.get("id") for f in findings}
            if sections:
                print(f"    język wg podrozdziału: {', '.join(f'{s}: {n}' for s, n in sorted(sections.items()))}")
            for f in language[:examples]:
                print(f"    - {f.get('problem', '')[:200]}")
        stop = [e["event"] for e in events if e.get("event", "").startswith(("THESIS_REVIEW_NO_PROGRESS", "THESIS_ACCEPTED_OVER_REVIEW"))]
        if stop:
            print(f"  koniec recenzji: {', '.join(stop)}")


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    parser.add_argument("--ref", action="append", help="a commit of the benchmarks (repeat to compare runs)")
    parser.add_argument("--examples", type=int, default=0, help="language findings to print per round")
    args = parser.parse_args()
    sys.stdout.reconfigure(encoding="utf-8")
    for ref in args.ref or [None]:
        report(ref or "workspace", _runs(ref), args.examples)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
