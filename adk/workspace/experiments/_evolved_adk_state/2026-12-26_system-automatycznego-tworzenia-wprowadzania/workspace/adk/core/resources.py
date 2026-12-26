"""What a run costs: the tokens and the model's time, by agent, by layer, by model, and by what fills the prompts.

Counted from `events.jsonl` (`LLM_CALL_START` has the characters of every payload field, `LLM_CALL_END` the tokens the
provider reported), never from the counters in memory: a resumed run starts those from zero, its log goes on. The runner
writes the result to `logs/resources.json` when a run ends; `scripts/resources.py` counts it at any moment."""

from __future__ import annotations

import json
from collections import defaultdict
from collections.abc import Iterable
from pathlib import Path
from typing import Any

RESOURCES_FILE = "resources.json"
INSTRUCTIONS = "(instrukcje agenta)"  # the system prompt and the envelope: what is not payload
TOP_FIELDS = 15
CHARS_PER_TOKEN = 3.5  # when no call of the run has a count to measure it on
TABLE_AGENTS = 12


def read_events(path: Path) -> list[dict[str, Any]]:
    """The records of an `events.jsonl`; a line cut off by a killed run is left out."""
    found = []
    for line in path.read_text(encoding="utf-8", errors="replace").splitlines() if path.is_file() else []:
        try:
            found.append(json.loads(line))
        except ValueError:
            continue
    return [e for e in found if isinstance(e, dict)]


def _row(calls: list[dict[str, Any]]) -> dict[str, Any]:
    sent, got = sum(c["prompt_tokens"] for c in calls), sum(c["completion_tokens"] for c in calls)
    return {
        "calls": len(calls), "failed": sum(not c["ok"] for c in calls), "prompt_tokens": sent, "completion_tokens": got,
        "total_tokens": sent + got, "biggest_prompt": max((c["prompt_tokens"] for c in calls), default=0),
        "model_s": round(sum(c["elapsed_s"] for c in calls), 1),
    }


def _grouped(calls: list[dict[str, Any]], key: str) -> dict[str, dict[str, Any]]:
    groups: dict[str, list[dict[str, Any]]] = defaultdict(list)
    for call in calls:
        groups[str(call.get(key) or "?")].append(call)
    rows = {name: _row(members) for name, members in groups.items()}
    return dict(sorted(rows.items(), key=lambda kv: -kv[1]["total_tokens"]))


def resources_of(events: Iterable[dict[str, Any]]) -> dict[str, Any]:
    """`{total, by_layer, by_agent, by_model, prompt_fields}`. `prompt_fields` shares the prompt tokens of every call out
    among its payload fields by their characters (an estimate). `uncounted`: calls without a token count (a failed
    one, a provider that gives none), left out of the token totals; `uncounted_prompt_estimate` says how much they sent."""
    started: dict[Any, dict[str, Any]] = {}
    calls: list[dict[str, Any]] = []
    for e in events:
        if e.get("event") == "LLM_CALL_START":
            started[e.get("step")] = e
        elif e.get("event") == "LLM_CALL_END":
            start = started.pop(e.get("step"), {})
            calls.append({
                **{k: start.get(k) for k in ("layer", "prompt_chars", "payload_chars")},
                "agent": e.get("agent"), "model": e.get("model"), "ok": bool(e.get("ok")), "elapsed_s": float(e.get("elapsed_s") or 0),
                **{k: int(e.get(k) or 0) for k in ("prompt_tokens", "completion_tokens")},
            })
    fields: dict[str, float] = defaultdict(float)
    for call in calls:
        chars, parts = call["prompt_chars"] or 0, call["payload_chars"] or {}
        if chars and call["prompt_tokens"]:
            whole = max(chars, sum(parts.values()))
            for name, size in {**parts, INSTRUCTIONS: whole - sum(parts.values())}.items():
                fields[name] += call["prompt_tokens"] * size / whole
    counted = [c for c in calls if c["prompt_tokens"] and c["prompt_chars"]]
    ratio = sum(c["prompt_chars"] for c in counted) / sum(c["prompt_tokens"] for c in counted) if counted else CHARS_PER_TOKEN
    uncounted = [c for c in calls if not c["prompt_tokens"]]
    top = sorted(fields.items(), key=lambda kv: -kv[1])[:TOP_FIELDS]
    return {
        "total": {**_row(calls), "uncounted": len(uncounted), "uncounted_prompt_estimate": round(sum(c["prompt_chars"] or 0 for c in uncounted) / ratio)},
        "by_layer": _grouped(calls, "layer"), "by_agent": _grouped(calls, "agent"), "by_model": _grouped(calls, "model"),
        "prompt_fields": {name: round(tokens) for name, tokens in top},
    }


def _n(value: int) -> str:
    return f"{value:,}".replace(",", " ")


def _table(rows: dict[str, dict[str, Any]], whole: int) -> list[str]:
    return [
        f"    {name[:30]:<30} {r['calls']:>5} {_n(r['prompt_tokens']):>12} {_n(r['completion_tokens']):>11} "
        f"{100 * r['total_tokens'] / whole if whole else 0:>5.1f}% {_n(r['biggest_prompt']):>10} {r['model_s'] / 60:>7.1f}"
        for name, r in rows.items()
    ]


def resources_text(found: dict[str, Any]) -> str:
    """The summary for a person: the totals, then the layers, the agents and the prompt fields that cost the most."""
    total = found["total"]
    whole = total["total_tokens"]
    lines = [
        f"  [ZASOBY] {_n(whole)} tokenów w {total['calls']} wywołaniach (prompty {_n(total['prompt_tokens'])}, odpowiedzi "
        f"{_n(total['completion_tokens'])}), czas modelu {total['model_s'] / 60:.0f} min, nieudane wywołania: {total['failed']}",
    ]
    if total["uncounted"]:
        lines.append(
            f"    {total['uncounted']} wywołań nie ma w logu liczby tokenów i nie wchodzi do sumy; ich prompty to około "
            f"{_n(total['uncounted_prompt_estimate'])} tokenów (szacunek ze znaków)."
        )
    head = f"    {'':<30} {'wyw.':>5} {'prompty':>12} {'odpowiedzi':>11} {'udział':>6} {'max prompt':>10} {'minuty':>7}"
    agents = dict(list(found["by_agent"].items())[:TABLE_AGENTS])
    lines += [head, *_table(found["by_layer"], whole), "    ---", *_table(agents, whole)]
    if found["prompt_fields"]:
        lines.append("    Co wypełnia prompty (szacunek ze znaków):")
        lines += [f"      {name[:34]:<34} {_n(tokens):>12} {100 * tokens / total['prompt_tokens']:>5.1f}%" for name, tokens in found["prompt_fields"].items()]
    return "\n".join(lines)
