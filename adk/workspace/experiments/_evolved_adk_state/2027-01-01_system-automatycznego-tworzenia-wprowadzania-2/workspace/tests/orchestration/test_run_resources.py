"""What a run cost (23.12): tokens and time counted from `events.jsonl`, so a resumed run counts its past as well."""

from __future__ import annotations

import json
from pathlib import Path

from adk.core.resources import INSTRUCTIONS, read_events, resources_of, resources_text


def _call(step: int, agent: str, layer: str, sent: int, got: int, ok: bool = True) -> list[dict]:
    return [
        {"event": "LLM_CALL_START", "step": step, "agent": agent, "layer": layer, "prompt_chars": 400, "payload_chars": {"outline": 300}},
        {"event": "LLM_CALL_END", "step": step, "agent": agent, "model": "m", "ok": ok, "elapsed_s": 30, "prompt_tokens": sent, "completion_tokens": got},
    ]


def test_the_tokens_are_counted_by_agent_layer_and_by_what_fills_the_prompt(tmp_path: Path) -> None:
    events = [*_call(1, "plan_outline", "planning", 100, 10), *_call(2, "seed_coder", "building", 40, 60), *_call(3, "seed_coder", "building", 0, 0, ok=False)]
    log = tmp_path / "events.jsonl"
    log.write_text("\n".join(map(json.dumps, events)) + '\n{"event": "LLM_CA', encoding="utf-8")  # killed while writing
    found = resources_of(read_events(log))
    total = found["total"]
    assert (total["calls"], total["failed"], total["prompt_tokens"], total["completion_tokens"], total["total_tokens"], total["model_s"]) == (3, 1, 140, 70, 210, 90)
    assert (total["uncounted"], total["uncounted_prompt_estimate"]) == (1, 70)  # 400 characters at this run's 800 / 140
    assert list(found["by_agent"]) == ["plan_outline", "seed_coder"] and found["by_layer"]["building"]["total_tokens"] == 100
    assert found["prompt_fields"] == {"outline": 105, INSTRUCTIONS: 35}
    text = resources_text(found)
    assert "210 tokenów w 3 wywołaniach" in text and "plan_outline" in text and "nie wchodzi do sumy" in text


def test_a_run_without_a_call_has_an_empty_summary(tmp_path: Path) -> None:
    found = resources_of(read_events(tmp_path / "missing.jsonl"))
    assert found["total"]["calls"] == 0 and "0 tokenów" in resources_text(found)
