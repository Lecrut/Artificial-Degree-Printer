"""The `cabbage` provider: Ollama behind the university proxy, reached the way `proxy_test.py` checked it (`/api/chat`
with a Bearer key), answering in the shape of the local Ollama's. No network: the request is captured."""

from __future__ import annotations

import io
import json
from typing import Any

import pytest

from adk.core import connection
from adk.core.connection import CABBAGE_DEFAULT_MODEL, LLMConnectionManager


class _Answer(io.BytesIO):
    def __enter__(self) -> _Answer:
        return self

    def __exit__(self, *_: Any) -> None:
        return None


def test_cabbage_sends_a_chat_with_the_key_and_reads_the_message(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("CABBAGE_URL", "https://proxy.example/ollama_piat/")
    monkeypatch.setenv("CABBAGE_API_KEY", "secret")
    monkeypatch.delenv("CABBAGE_THINK", raising=False)
    sent: list[Any] = []
    reply = {"message": {"role": "assistant", "content": '{"status": "PASS"}'}, "prompt_eval_count": 120, "eval_count": 8, "done_reason": "stop"}

    def fake_urlopen(req: Any, **_kw: Any) -> _Answer:
        sent.append(req)
        return _Answer(json.dumps(reply).encode("utf-8"))

    monkeypatch.setattr(connection.urllib.request, "urlopen", fake_urlopen)
    conn = LLMConnectionManager(provider="cabbage")
    out = conn.call_cabbage(conn.resolve_model_name("cabbage", "LRM"), "all", system_prompt="rules", user_prompt="payload")
    req = sent[0]
    body = json.loads(req.data.decode("utf-8"))
    assert req.full_url == "https://proxy.example/ollama_piat/api/chat" and req.get_header("Authorization") == "Bearer secret"
    assert body["model"] == CABBAGE_DEFAULT_MODEL and body["format"] == "json" and body["think"] is False and body["stream"] is False
    assert body["messages"] == [{"role": "system", "content": "rules"}, {"role": "user", "content": "payload"}]
    assert (out["status"], out["raw_text"], out["total_tokens"]) == ("ok", '{"status": "PASS"}', 128)


def test_cabbage_is_chosen_only_when_asked_for(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.setenv("HARNESS_CABBAGE_SML_MODEL", "qwen3.8:8b")
    conn = LLMConnectionManager(provider="cabbage")
    assert conn.resolve_provider() == "cabbage"
    assert conn.resolve_model_name("cabbage", "SML") == "qwen3.8:8b" and conn.resolve_model_name("cabbage", "LRM") == CABBAGE_DEFAULT_MODEL


def test_an_agent_call_goes_to_the_proxy(monkeypatch: pytest.MonkeyPatch, tmp_path: Any) -> None:
    """`call_agent` dispatches the `cabbage` provider to `call_cabbage` and parses its JSON."""
    from adk.core import llm

    asked: list[str] = []

    def fake(*args: Any, **_kw: Any) -> dict[str, Any]:
        asked.append(args[1])  # (the manager, the model, the prompt)
        return {"status": "ok", "raw_text": '{"status": "PASS", "issues": []}', "prompt_tokens": 1, "completion_tokens": 1, "total_tokens": 2}

    monkeypatch.setattr(LLMConnectionManager, "call_cabbage", fake)
    monkeypatch.setattr(llm, "_CUSTOM_LLM_HANDLER", None)
    prompt = tmp_path / "plan_critic_guard.md"
    prompt.write_text("You are a critic. Answer JSON.", encoding="utf-8")
    result = llm.call_agent(prompt, {"plan": {}}, model_tier="LRM", provider="cabbage")
    assert asked == [CABBAGE_DEFAULT_MODEL] and result["output"]["status"] == "PASS"
