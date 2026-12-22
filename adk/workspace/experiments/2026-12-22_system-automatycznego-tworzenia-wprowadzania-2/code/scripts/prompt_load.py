"""Are the agents overloaded? Prompt size per agent and whether a longer prompt goes with a worse answer.

From events.jsonl (no adk/ import): every call's prompt size (LLM_CALL_START.prompt_chars), how its answer ended
(the call failed, was cut off, or did not stop on its own), and for the builders whether the answer was then rejected
or failed its verdict: a BUILDER_ANSWER_REJECTED / SPEC_WRITE_REJECTED, or a FAIL verdict naming the agent, is put
on that agent's last call. From agent_trace.jsonl: how much of the prompt is the agent's fixed instructions (the
system prompt) and how much is the task.

The last columns split each agent's calls at its median prompt size: if the failure share of the longer half is
clearly above the shorter half's, the prompt length goes with the failures (a sign of overload, not a proof).

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/prompt_load.py                    # the workspaces in adk/workspace/benchmarks
    .venv/Scripts/python.exe scripts/prompt_load.py --commits 14       # pooled over every benchmark commit
"""

from __future__ import annotations

import argparse
import json
import statistics
import sys
from collections import defaultdict
from dataclasses import dataclass
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from scorecard import BENCH, ROOT, Commit, Folder, Source, _git  # noqa: E402

BUILDERS = {"seed_coder", "seed_tester", "seed_writer"}


@dataclass
class Call:
    agent: str
    chars: int
    task: str | None
    ended: str = "?"  # ok / error / cut off / <done_reason>
    failed: bool = False  # the builder's answer was rejected or failed its verdict


def calls_of(src: Source, task: str) -> list[Call]:
    calls: dict[tuple[str, int], Call] = {}
    order: list[Call] = []
    last_of: dict[str, Call] = {}
    last_builder: Call | None = None
    for line in (src.read(f"{BENCH}/{task}/logs/events.jsonl") or "").splitlines():
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        kind = e.get("event")
        if kind == "LLM_CALL_START" and e.get("prompt_chars") is not None:
            c = Call(str(e.get("agent")), int(e["prompt_chars"]), e.get("task_id"))
            calls[(c.agent, int(e.get("step") or 0))] = c
            order.append(c)
        elif kind == "LLM_CALL_END":
            c = calls.get((str(e.get("agent")), int(e.get("step") or 0)))
            if c:
                c.ended = "ok" if e.get("ok") and e.get("done_reason") in ("stop", None) else ("error" if not e.get("ok") else str(e.get("done_reason")))
                last_of[c.agent] = c
                if c.agent in BUILDERS:
                    last_builder = c
        elif kind == "ANSWER_CUT_OFF":
            c = last_of.get(str(e.get("agent")))
            if c:
                c.ended = "cut off"
        elif kind in ("BUILDER_ANSWER_REJECTED", "SPEC_WRITE_REJECTED"):
            c = last_of.get(str(e.get("agent"))) if e.get("agent") else last_builder
            if c:
                c.failed = True
        elif kind == "VERDICT" and e.get("status") not in ("PASS", None) and e.get("failed_agent") in last_of:
            last_of[e["failed_agent"]].failed = True
    return order


def system_shares(src: Source, task: str) -> dict[str, list[float]]:
    shares: dict[str, list[float]] = defaultdict(list)
    for line in (src.read(f"{BENCH}/{task}/logs/agent_trace.jsonl") or "").splitlines():
        if '"phase": "answer"' not in line[:200]:
            continue
        try:
            e = json.loads(line)
        except json.JSONDecodeError:
            continue
        system = len(str(e.get("system_prompt") or ""))
        user = len(json.dumps(e.get("user_payload") or "", ensure_ascii=False))
        if system + user:
            shares[Path(str(e.get("agent_md", "")).replace("\\", "/")).stem].append(system / (system + user))
    return shares


def table(calls: list[Call], shares: dict[str, list[float]]) -> str:
    by_agent: dict[str, list[Call]] = defaultdict(list)
    for c in calls:
        by_agent[c.agent].append(c)
    head = (
        f"{'agent':<26} {'calls':>5} {'med kchar':>9} {'p90':>6} {'max':>6} {'system':>7} {'bad end':>8} {'failed':>7}"
        f" | {'failed: short half':>18} {'long half':>10}"
    )
    lines = [head]
    for agent, cs in sorted(by_agent.items(), key=lambda kv: -len(kv[1])):
        sizes = sorted(c.chars for c in cs)
        med = statistics.median(sizes)
        p90 = sizes[min(len(sizes) - 1, int(len(sizes) * 0.9))]
        bad = sum(c.ended not in ("ok", "?") for c in cs)
        share = f"{statistics.median(shares[agent]):.0%}" if shares.get(agent) else "-"
        failed = f"{sum(c.failed for c in cs) / len(cs):.0%}" if agent in BUILDERS else "-"
        split = ""
        if agent in BUILDERS and len(cs) >= 6:
            short = [c for c in cs if c.chars <= med]
            long_ = [c for c in cs if c.chars > med]
            if short and long_:
                a = sum(c.failed for c in short) / len(short)
                b = sum(c.failed for c in long_) / len(long_)
                split = f" | {a:>18.0%} {b:>10.0%}{'  <- longer fails more' if b - a >= 0.15 else ''}"
        lines.append(f"{agent:<26} {len(cs):>5} {med / 1000:>9.1f} {p90 / 1000:>6.1f} {sizes[-1] / 1000:>6.1f} {share:>7} {bad:>8} {failed:>7}{split}")
    return "\n".join(lines)


def main() -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    ap = argparse.ArgumentParser()
    ap.add_argument("--commits", type=int, default=0)
    ap.add_argument("--no-trace", action="store_true", help="skip agent_trace.jsonl (no system share)")
    args = ap.parse_args()
    calls: list[Call] = []
    shares: dict[str, list[float]] = defaultdict(list)
    sources: list[tuple[Source, str]] = []
    if args.commits:
        log = _git("log", "--format=%h %cs %s", "--grep=^benchmarks", "-n", str(args.commits)).splitlines()
        previous: dict[str, str | None] = {}
        for line in reversed(log):
            sha, date, *msg = line.split()
            src = Commit(sha, date)
            for task in src.tasks():
                blob = src.blob(f"{BENCH}/{task}/logs/events.jsonl")
                if blob is None or blob == previous.get(task):
                    continue
                previous[task] = blob
                sources.append((src, task))
    else:
        src = Folder(ROOT)
        sources = [(src, t) for t in src.tasks()]
    for src, task in sources:
        calls += calls_of(src, task)
        if not args.no_trace:
            for agent, s in system_shares(src, task).items():
                shares[agent] += s
    print(f"{len(sources)} runs, {len(calls)} calls; kchar = thousands of prompt characters (~3.5 per token)")
    print(table(calls, shares))


if __name__ == "__main__":
    main()
