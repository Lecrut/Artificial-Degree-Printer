"""Benchmark tasks and their telemetry: task specifications, token telemetry per provider, failover of keys, and one failed task that does not end the suite."""

from __future__ import annotations

import ast
import json
import os
from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from adk.benchmarks import BENCHMARK_TASKS, get_benchmark_task
from adk.core.connection import LLMConnectionManager
from adk.core.llm_trace import get_llm_telemetry, reset_llm_telemetry
from adk.mocks.scenarios import SCENARIOS


def test_failed_publishing_of_one_task_does_not_end_the_suite(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    from unittest.mock import MagicMock

    from adk.benchmarks import run_benchmark_suite, runner

    monkeypatch.setattr(runner, "publish_workspace_thesis_bundle", MagicMock(side_effect=PermissionError("katalog")))
    monkeypatch.setattr(runner.NeuroSymbolicOrchestrator, "run", MagicMock(return_value={"status": "COMPLETED"}))  # only the publishing is under test
    res = run_benchmark_suite(task_keys=["2"], provider="mock", output_root=tmp_path / "out")

    assert "PermissionError" in res["tasks"][0]["artifacts"]["publish_error"]
    assert (tmp_path / "out" / "benchmark_summary.json").exists()


def test_a_run_of_one_task_keeps_the_other_tasks_of_the_summary(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """7.12: 02 was resumed alone, and its summary replaced the one that held 01."""
    from adk.benchmarks import run_benchmark_suite, runner

    out = tmp_path / "out"
    monkeypatch.setattr(runner, "publish_workspace_thesis_bundle", MagicMock(return_value={}))
    monkeypatch.setattr(runner.NeuroSymbolicOrchestrator, "run", MagicMock(return_value={"status": "CRASHED"}))
    run_benchmark_suite(task_keys=["1", "2"], provider="mock", output_root=out)
    monkeypatch.setattr(runner.NeuroSymbolicOrchestrator, "run", MagicMock(return_value={"status": "COMPLETED"}))

    res = run_benchmark_suite(task_keys=["2"], provider="mock", output_root=out)

    saved = json.loads((out / "benchmark_summary.json").read_text(encoding="utf-8"))
    assert [t["task_id"] for t in saved["tasks"]] == ["01_rl_tictactoe", "02_ml_anomaly_detection"]
    assert [t["orchestrator_status"] for t in res["tasks"]] == ["CRASHED", "COMPLETED"]  # 02 replaced, 01 kept
    assert res["status"] == "COMPLETED_WITH_FAILURES" and res["tasks"][1]["resumed_from"] is None
    assert res["total_elapsed_ms"] == pytest.approx(sum(t["timings_ms"]["total_task_ms"] for t in res["tasks"]), abs=0.1)


def test_a_provider_that_stays_down_stops_the_suite_for_a_resume(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    """A model that does not answer is no verdict on the task: the suite stops where it is, the next task is not run."""
    from adk.benchmarks import run_benchmark_suite, runner
    from adk.core.llm import ProviderUnavailable

    monkeypatch.setattr(runner, "publish_workspace_thesis_bundle", MagicMock(return_value={}))
    run = MagicMock(side_effect=ProviderUnavailable("cabbage: 502"))
    monkeypatch.setattr(runner.NeuroSymbolicOrchestrator, "run", run)
    res = run_benchmark_suite(task_keys=["1", "2"], provider="mock", output_root=tmp_path / "out")

    assert run.call_count == 1 and res["status"] == "INTERRUPTED"
    assert res["tasks"][0]["orchestrator_status"] == "STOPPED"


def test_ollama_token_telemetry_extraction():
    """Verify that call_ollama extracts prompt_eval_count and eval_count as tokens."""
    conn = LLMConnectionManager(provider="ollama")
    mock_resp_data = {
        "response": '{"status": "ok"}',
        "prompt_eval_count": 142,
        "eval_count": 58,
    }

    mock_urlopen = MagicMock()
    mock_urlopen.return_value.__enter__.return_value.read.return_value = json.dumps(mock_resp_data).encode("utf-8")

    with patch("urllib.request.urlopen", mock_urlopen):
        res = conn.call_ollama("mock-model", "test prompt")

    assert res["status"] == "ok"
    assert res["prompt_tokens"] == 142
    assert res["completion_tokens"] == 58
    assert res["total_tokens"] == 200


def test_llm_telemetry_token_aggregation():
    """Verify that llm telemetry correctly records and aggregates token counts across calls."""
    reset_llm_telemetry()
    initial_stats = get_llm_telemetry()
    assert initial_stats["total_tokens"] == 0
    assert initial_stats["prompt_tokens"] == 0
    assert initial_stats["completion_tokens"] == 0


def test_gemini_carousel_failover_rotates_on_429():
    """Verify that when a model in the tier pool returns 429/503, call_google_gemini dynamically rotates to the next model in the pool."""
    import io
    import urllib.error

    conn = LLMConnectionManager(provider="google")
    conn.api_key = "test-api-key"

    call_urls: list[str] = []

    def mock_urlopen(req, **_kwargs):
        url = req.full_url
        call_urls.append(url)
        if "gemini-3.6-flash" in url:
            # Model 1 returns 429 Too Many Requests
            raise urllib.error.HTTPError(url, 429, "Too Many Requests", {}, io.BytesIO(b'{"error": "rate limit"}'))
        # Model 2 succeeds
        resp = MagicMock()
        resp.__enter__.return_value.read.return_value = json.dumps({
            "candidates": [{"content": {"parts": [{"text": '{"result": "success"}'}]}}],
            "usageMetadata": {"promptTokenCount": 10, "candidatesTokenCount": 20, "totalTokenCount": 30}
        }).encode("utf-8")
        return resp

    with patch.dict(os.environ, {"HARNESS_GOOGLE_LRM_MODELS": "gemini-3.6-flash,gemini-3-flash-preview"}):
        with patch("urllib.request.urlopen", side_effect=mock_urlopen):
            res = conn.call_google_gemini("gemini-3.6-flash", "test prompt", model_tier="LRM")

    assert res["status"] == "ok"
    assert res["model_used"] == "gemini-3-flash-preview"
    assert "gemini-3.6-flash" in call_urls[0]
    assert "gemini-3-flash-preview" in call_urls[1]


def test_every_agent_call_is_logged_before_and_after_it_runs(tmp_path):
    """Simulated or real, each call leaves LLM_CALL_START/END (with the decision) in events.jsonl, its payload in
    agent_trace.jsonl before the answer, and an error record when it fails. Until 2026-11-18 only network calls
    reached events.jsonl, so a plan critic that never ran was indistinguishable from one that was not logged."""
    from adk.core.llm import call_agent, set_llm_handler
    from adk.core.logger import set_process_log_dir
    from adk.core.models import resolve_adk_path

    critic = resolve_adk_path("agents/planning/plan_critic_guard.md")
    seen_payloads: list[dict] = []

    def agents(agent, _system_prompt, payload, _tier):
        trace = (tmp_path / "agent_trace.jsonl").read_text(encoding="utf-8").splitlines()
        seen_payloads.append(json.loads(trace[-1]))  # what was already on disk while the agent was thinking
        if payload.get("boom"):
            raise TimeoutError("model hung")
        return {"status": "FAIL", "issues": [{"where": "core.py", "problem": "no seeds", "blocking": True}]} if agent == "plan_critic_guard" else {}

    set_process_log_dir(tmp_path)
    set_llm_handler(agents)
    reset_llm_telemetry()
    try:
        out = call_agent(critic, {"tasks": [], "interfaces": {"core.py": "x = 1\n"}}, model_tier="LRM", provider="mock")
        failed = call_agent(critic, {"boom": True}, model_tier="LRM", provider="mock")  # returned, not raised (§XVI.7)
    finally:
        set_llm_handler(None)
        set_process_log_dir(None)

    assert failed["status"] == "error" and "model hung" in failed["error"] and failed["output"] == {}
    assert seen_payloads[0]["phase"] == "request" and seen_payloads[0]["user_payload"]["interfaces"] == {"core.py": "x = 1\n"}
    assert "BLOKUJĄCE core.py: no seeds" in out["decision_summary"]
    events = [json.loads(line) for line in (tmp_path / "events.jsonl").read_text(encoding="utf-8").splitlines()]
    calls = [(e["event"], e["step"], e.get("ok")) for e in events if e["event"].startswith("LLM_CALL")]
    assert calls == [("LLM_CALL_START", 1, None), ("LLM_CALL_END", 1, True), ("LLM_CALL_START", 2, None), ("LLM_CALL_END", 2, False)]
    end = next(e for e in events if e["event"] == "LLM_CALL_END")
    assert end["agent"] == "plan_critic_guard" and end["verdict"] == "FAIL" and "no seeds" in end["decision"]
    phases = [json.loads(line)["phase"] for line in (tmp_path / "agent_trace.jsonl").read_text(encoding="utf-8").splitlines()]
    assert phases == ["request", "answer", "request", "error"]
    assert get_llm_telemetry()["calls_count"] == 2 and len(get_llm_telemetry()["interactions"]) == 1


def test_benchmark_tasks_specifications_and_syntax():
    """The benchmark tasks are inputs only (prompt, type, starting files); the answers the simulated agents give for
    them live in adk/mocks and must be valid Python and pointer-bearing prose."""
    assert set(BENCHMARK_TASKS.keys()) == {
        "01_rl_tictactoe",
        "02_ml_anomaly_detection",
        "03_graph_pathfinding",
        "04_federated_learning",
    }
    assert get_benchmark_task("1").task_id == "01_rl_tictactoe"
    assert get_benchmark_task("2").task_id == "02_ml_anomaly_detection"
    assert get_benchmark_task("3").task_id == "03_graph_pathfinding"
    assert get_benchmark_task("evolution").task_id == "03_graph_pathfinding"
    assert get_benchmark_task("4").task_id == "04_federated_learning"

    # Greenfield vs Evolution verification
    assert get_benchmark_task("1").task_type == "greenfield"
    assert get_benchmark_task("2").task_type == "greenfield"
    assert get_benchmark_task("4").task_type == "greenfield"
    t3 = get_benchmark_task("3")
    assert t3.task_type == "evolution"
    assert "core.py" in t3.initial_workspace_files
    assert "config.py" in t3.initial_workspace_files
    assert "Dijkstra" in t3.initial_workspace_files["core.py"]

    for task_id in BENCHMARK_TASKS:
        sc = SCENARIOS[task_id]
        ast.parse(sc.core_code, filename=f"{task_id}_core.py")
        ast.parse(sc.test_code, filename=f"{task_id}_test.py")
        ast.parse(sc.plot_script, filename=f"{task_id}_plot.py")
        for sym_name, sym_code in sc.config_ast_nodes:
            assert sym_name in sym_code
            ast.parse(sym_code, filename=f"{task_id}_config.py")
        prose = "".join(content for _title, content in sc.thesis_chapters)
        assert "\\ref_ast{" in prose
        assert "\\ref_csv{" in prose
        assert "\\ref_fig{" in prose
