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
    chunks = [
        {"message": {"role": "assistant", "content": '{"status": '}, "done": False},
        {"message": {"role": "assistant", "content": '"PASS"}'}, "done": True, "prompt_eval_count": 120, "eval_count": 8, "done_reason": "stop"},
    ]

    def fake_urlopen(req: Any, **_kw: Any) -> _Answer:
        sent.append(req)
        return _Answer(("\n".join(json.dumps(c) for c in chunks) + "\n").encode("utf-8"))

    monkeypatch.setattr(connection.urllib.request, "urlopen", fake_urlopen)
    conn = LLMConnectionManager(provider="cabbage")
    out = conn.call_cabbage(conn.resolve_model_name("cabbage", "LRM"), "all", system_prompt="rules", user_prompt="payload")
    req = sent[0]
    body = json.loads(req.data.decode("utf-8"))
    assert req.full_url == "https://proxy.example/ollama_piat/api/chat" and req.get_header("Authorization") == "Bearer secret"
    assert "application/x-ndjson" in (req.get_header("Accept") or "")
    assert body["model"] == CABBAGE_DEFAULT_MODEL and body["format"] == "json" and body["think"] is False and body["stream"] is True
    assert body["messages"] == [{"role": "system", "content": "rules"}, {"role": "user", "content": "payload"}]
    assert (out["status"], out["raw_text"], out["total_tokens"]) == ("ok", '{"status": "PASS"}', 128)


def test_cabbage_handles_proxy_errors_missing_key_and_500_fallback(monkeypatch: pytest.MonkeyPatch) -> None:
    import urllib.error

    monkeypatch.setenv("CABBAGE_API_KEY", "")
    conn = LLMConnectionManager(provider="cabbage")
    with pytest.raises(RuntimeError, match="CABBAGE_API_KEY"):
        conn.call_cabbage(CABBAGE_DEFAULT_MODEL, "hi")

    monkeypatch.setenv("CABBAGE_API_KEY", "secret")
    monkeypatch.setattr(connection.urllib.request, "urlopen", lambda *_a, **_kw: _Answer(b'{"error": "upstream down"}\n'))
    with pytest.raises(OSError, match="upstream down"):
        conn.call_cabbage(CABBAGE_DEFAULT_MODEL, "hi")

    calls: list[dict[str, Any]] = []

    def flaky_urlopen(req: Any, **_kw: Any) -> _Answer:
        payload = json.loads(req.data.decode("utf-8"))
        calls.append(payload)
        if "options" in payload:
            raise urllib.error.HTTPError(req.full_url, 500, "Server Error", {}, _Answer(b"ctx overflow"))
        return _Answer(b'{"message": {"content": "{\\"ok\\": true}"}, "done": true, "done_reason": "stop"}\n')

    monkeypatch.setattr(connection.urllib.request, "urlopen", flaky_urlopen)
    out = conn.call_cabbage(CABBAGE_DEFAULT_MODEL, "hi")
    assert len(calls) == 2 and "options" not in calls[1]
    assert out["raw_text"] == '{"ok": true}' and out["completion_tokens"] == 1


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


def _flaky_cabbage(monkeypatch: pytest.MonkeyPatch, failures: list[BaseException]) -> list[float]:
    """call_cabbage raises the given failures in turn, then answers; returns the waits the retry slept."""
    from adk.core import llm

    monkeypatch.setenv("CABBAGE_API_KEY", "secret")
    waits: list[float] = []
    monkeypatch.setattr(llm, "_sleep", waits.append)
    monkeypatch.setattr(llm, "_CUSTOM_LLM_HANDLER", None)  # the suite installs simulated agents
    pending = list(failures)

    def call(_self: Any, *_a: Any, **_kw: Any) -> dict[str, Any]:
        if pending:
            raise pending.pop(0)
        return {"status": "ok", "raw_text": '{"verdict": "ACCEPT", "findings": []}'}

    monkeypatch.setattr(LLMConnectionManager, "call_cabbage", call)
    return waits


def test_a_provider_that_fails_for_a_while_is_waited_for(monkeypatch: pytest.MonkeyPatch) -> None:
    """02 of 6.12: seven 502s within 14 s, each read as an empty answer."""
    import urllib.error

    from adk.core.llm import call_agent
    from adk.core.models import resolve_adk_path

    bad_gateway = urllib.error.HTTPError("https://proxy", 502, "Bad Gateway", {}, None)  # type: ignore[arg-type]
    waits = _flaky_cabbage(monkeypatch, [bad_gateway, urllib.error.URLError(ConnectionRefusedError())])
    out = call_agent(resolve_adk_path("agents/verification/thesis_reviewer.md"), {}, "LRM", "cabbage")
    assert out["status"] == "ok" and out["output"]["verdict"] == "ACCEPT" and waits == [15, 30]


def test_a_provider_that_stays_down_stops_the_run_and_a_slow_model_does_not(monkeypatch: pytest.MonkeyPatch) -> None:
    import urllib.error

    from adk.core import llm
    from adk.core.models import resolve_adk_path

    reviewer = resolve_adk_path("agents/verification/thesis_reviewer.md")
    down = [urllib.error.HTTPError("https://proxy", 503, "Unavailable", {}, None) for _ in range(len(llm.PROVIDER_RETRY_WAITS_S) + 1)]  # type: ignore[arg-type]
    waits = _flaky_cabbage(monkeypatch, down)
    with pytest.raises(llm.ProviderUnavailable):
        llm.call_agent(reviewer, {}, "LRM", "cabbage")
    assert waits == list(llm.PROVIDER_RETRY_WAITS_S)

    waits = _flaky_cabbage(monkeypatch, [TimeoutError("slow")])
    slow = llm.call_agent(reviewer, {}, "LRM", "cabbage")
    assert slow["status"] == "error" and waits == []  # one failed call, not an outage


def test_a_prompt_over_the_window_is_kept_in_the_runs_history(monkeypatch: pytest.MonkeyPatch) -> None:
    """The warning went only to the console: 5 in 01 and 20 in 02 of 7.12, none in `events.jsonl` or the viewer."""
    from adk.core import llm
    from adk.core.logger import get_process_logger
    from adk.core.models import resolve_adk_path

    _flaky_cabbage(monkeypatch, [])
    reviewer = resolve_adk_path("agents/verification/thesis_reviewer.md")
    events = get_process_logger().events_path
    before = len(events.read_text(encoding="utf-8").splitlines()) if events.is_file() else 0
    monkeypatch.setenv("CABBAGE_NUM_CTX", "100000")
    llm.call_agent(reviewer, {"thesis": "short"}, "LRM", "cabbage")
    monkeypatch.setenv("CABBAGE_NUM_CTX", "100")
    monkeypatch.setenv("CABBAGE_NUM_PREDICT", "10")
    llm.call_agent(reviewer, {"thesis": "short"}, "LRM", "cabbage")
    new = [json.loads(line) for line in events.read_text(encoding="utf-8").splitlines()[before:]]
    starts = [e["step"] for e in new if e["event"] == "LLM_CALL_START"]
    [overflow] = [e for e in new if e["event"] == "CONTEXT_OVERFLOW"]  # the first call fits its window
    assert overflow["step"] == starts[1] and overflow["agent"] == "thesis_reviewer" and overflow["num_ctx"] == 100
    assert overflow["est_tokens"] > 90 and overflow["num_predict"] == 10


def test_a_prompt_over_the_window_is_reported_only_when_the_model_read_less(monkeypatch: pytest.MonkeyPatch) -> None:
    """10.12: 28-62 `CONTEXT_OVERFLOW` per task, yet the cabbage server read 141k tokens at `num_ctx` 32768 (§LXVII.5)."""
    from adk.core import llm
    from adk.core.logger import get_process_logger
    from adk.core.models import resolve_adk_path

    _flaky_cabbage(monkeypatch, [])
    read: list[int] = []
    monkeypatch.setattr(LLMConnectionManager, "call_cabbage", lambda *_a, **_kw: {
        "status": "ok", "raw_text": '{"verdict": "ACCEPT", "findings": []}', "prompt_tokens": read.pop(0)})
    monkeypatch.setenv("CABBAGE_NUM_CTX", "100")
    monkeypatch.setenv("CABBAGE_NUM_PREDICT", "10")
    reviewer = resolve_adk_path("agents/verification/thesis_reviewer.md")
    events = get_process_logger().events_path
    before = len(events.read_text(encoding="utf-8").splitlines()) if events.is_file() else 0
    read += [10**6, 50]  # the whole prompt, then a cut one
    llm.call_agent(reviewer, {"thesis": "short"}, "LRM", "cabbage")
    llm.call_agent(reviewer, {"thesis": "short"}, "LRM", "cabbage")
    new = [json.loads(line) for line in events.read_text(encoding="utf-8").splitlines()[before:]]
    starts = [e["step"] for e in new if e["event"] == "LLM_CALL_START"]
    [overflow] = [e for e in new if e["event"] == "CONTEXT_OVERFLOW"]
    assert overflow["step"] == starts[1] and overflow["read_tokens"] == 50
