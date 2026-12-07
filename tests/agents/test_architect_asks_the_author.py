"""The architect's `HITL` (§LIX.2 pt 5): a contradiction no agent can settle is a question with options to the author; the
answer joins the topic every later agent reads. Without anyone to answer, the architect is told so and nothing waits."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adk.orchestrator import NeuroSymbolicOrchestrator
from tests.support.adk_sandbox import _clone_adk_env

_HITL = {"action": "HITL", "question": "Która metryka rozstrzyga tezę?", "options": ["F1", "Recall", "F1"], "rationale": "r"}


def _architect(tmp_path: Path, decision: dict[str, Any], author: Any = None):
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), provider="mock", ask_author=author)
    orch.current_user_prompt = "Temat"
    sent: list[dict[str, Any]] = []
    orch._call_agent = lambda _md, payload, **_kw: sent.append(payload) or {"status": "ok", "output": dict(decision)}
    res = orch._run_evolution_step({"failed_agent": "seed_coder", "validation_report": {}})
    events = [e["type"] for e in json.loads(orch.evolution_history_path.read_text(encoding="utf-8"))["events"]]
    return orch, res, sent[0], events


def test_the_answer_joins_the_topic(tmp_path: Path) -> None:
    asked: list[tuple] = []
    orch, res, payload, events = _architect(tmp_path, _HITL, lambda q, o, by, _ctx: asked.append((q, o, by)) or "Recall")
    assert payload["author_available"] is True and payload["user_prompt"] == "Temat"
    assert asked == [("Która metryka rozstrzyga tezę?", ["F1", "Recall"], "evolution_architect")]  # each option once
    assert res["answered"] is True and res["choice"] == "Recall"
    assert orch.current_user_prompt.startswith("Temat") and "Która metryka rozstrzyga tezę? -> Recall" in orch.current_user_prompt
    assert "HITL_ANSWERED" in events


def test_without_an_author_nothing_waits(tmp_path: Path) -> None:
    orch, res, payload, events = _architect(tmp_path, _HITL)
    assert payload["author_available"] is False and "user_prompt" not in payload
    assert res["answered"] is False and orch.current_user_prompt == "Temat" and "HITL_NO_AUTHOR" in events


def test_a_question_without_two_options_is_not_asked(tmp_path: Path) -> None:
    asked: list[str] = []
    orch, res, _payload, events = _architect(tmp_path, {**_HITL, "options": ["F1"]}, lambda q, *_a: asked.append(q) or "F1")
    assert asked == [] and res["answered"] is False and "HITL_UNUSABLE" in events


def test_an_answer_outside_the_options_is_no_answer(tmp_path: Path) -> None:
    orch, res, _payload, events = _architect(tmp_path, _HITL, lambda *_a: "Accuracy")
    assert res["answered"] is False and orch.current_user_prompt == "Temat" and "HITL_NO_AUTHOR" in events
