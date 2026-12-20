"""How loaded an agent is, counted from the run's `events.jsonl`, for the Evolution Architect (§LXXIII).

13.12: 29 learned rules and no split in one benchmark. The architect saw the failures and the agent's prompt, never its
load: the writer read ~90k characters a call, the coder failed 55% of its shorter calls and 88% of its longer ones. A
rule makes every call longer; a split that gives each child only its own instructions and inputs makes them shorter.
These are facts, not a threshold: the architect decides.

A call failed when, before the agent's next call, its answer was rejected (BUILDER_ANSWER_REJECTED of the agent, a
SPEC_WRITE_REJECTED after it) or a verdict failed on it (VERDICT FAIL naming the agent). A call is a `repair` when it
answers a failure (a `_FIX` task, or a payload carrying the rejected answer), else a `write`."""

from __future__ import annotations

import json
import re
import statistics
from pathlib import Path
from typing import Any

from adk.tools.evolution.agent_mutator import LEARNED_HEADER

REPAIR_INPUTS = {"rejected_answer", "previous_rejected_answer", "previous_attempts"}
MIN_CALLS_FOR_HALVES = 6
SECTION = re.compile(r"^(#{2,3})\s+(.+?)\s*$", re.MULTILINE)


def read_events(path: Path) -> list[dict[str, Any]]:
    out: list[dict[str, Any]] = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []:
        try:
            out.append(json.loads(line))
        except json.JSONDecodeError:
            continue
    return out


def call_outcomes(events: list[dict[str, Any]], agent: str) -> list[dict[str, Any]]:
    """Each call of `agent`: its prompt size, payload field sizes, mode, and whether it failed."""
    calls: list[dict[str, Any]] = []
    open_call: dict[str, Any] | None = None  # the agent's call still waiting for its outcome
    last_any: str = ""
    for e in events:
        kind = e.get("event")
        if kind == "LLM_CALL_START":
            last_any = str(e.get("agent") or "")
            if last_any == agent:
                keys = set(e.get("payload_keys") or [])
                open_call = {
                    "prompt_chars": int(e.get("prompt_chars") or 0),
                    "payload_chars": dict(e.get("payload_chars") or {}),
                    "mode": "repair" if "_FIX" in str(e.get("task_id") or "") or keys & REPAIR_INPUTS else "write",
                    "failed": False,
                }
                calls.append(open_call)
        elif open_call is not None and (
            (kind == "BUILDER_ANSWER_REJECTED" and e.get("agent") == agent)
            or (kind == "SPEC_WRITE_REJECTED" and last_any == agent)
            or (kind == "VERDICT" and e.get("status") == "FAIL" and e.get("failed_agent") == agent)
        ):
            open_call["failed"] = True
    return calls


def _share(calls: list[dict[str, Any]]) -> float | None:
    return round(sum(c["failed"] for c in calls) / len(calls), 2) if calls else None


def instruction_sections(prompt: str) -> list[dict[str, Any]]:
    """The headed sections of an agent's prompt with their size: what a child of a split may leave out."""
    marks = list(SECTION.finditer(prompt))
    return [
        {"heading": m.group(2), "chars": (marks[i + 1].start() if i + 1 < len(marks) else len(prompt)) - m.start()}
        for i, m in enumerate(marks)
        if not m.group(0).startswith(LEARNED_HEADER)
    ]


def agent_load(events: list[dict[str, Any]], agent: str, prompt: str, learned_rules: list[str]) -> dict[str, Any]:
    """The load of `agent` in this run so far; {} before its first call."""
    calls = call_outcomes(events, agent)
    if not calls:
        return {}
    by_size = sorted(calls, key=lambda c: c["prompt_chars"])
    half = len(by_size) // 2
    fields: dict[str, list[int]] = {}
    for c in calls:
        for k, n in c["payload_chars"].items():
            fields.setdefault(k, []).append(int(n))
    load: dict[str, Any] = {
        "calls": len(calls),
        "median_prompt_chars": int(statistics.median(c["prompt_chars"] for c in calls)),
        "failed_share": _share(calls),
        "failed_share_by_mode": {m: _share(cs) for m in ("write", "repair") if (cs := [c for c in calls if c["mode"] == m])},
        "instructions_chars": len(prompt),
        "learned_rules": len(learned_rules),
        "learned_rules_chars": sum(len(r) for r in learned_rules),
        "instruction_sections": instruction_sections(prompt),
        # Median characters of each input the harness sends it, largest first.
        "inputs": dict(sorted(((k, int(statistics.median(v))) for k, v in fields.items()), key=lambda kv: -kv[1])),
    }
    if len(calls) >= MIN_CALLS_FOR_HALVES:
        load["failed_share_shorter_half"] = _share(by_size[:half])
        load["failed_share_longer_half"] = _share(by_size[half:])
    return load
