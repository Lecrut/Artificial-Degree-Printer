"""After a failed defense or PDF build (§LX): the findings routed where every finding goes — a module's to the re-plan,
a chapter's to its writer — oscillating failures stop the run, an exhausted budget lists every gap."""

from __future__ import annotations

import json
from pathlib import Path

from adk.hypergraph import save
from adk.orchestration.common import _RunState
from adk.orchestrator import NeuroSymbolicOrchestrator
from adk.tools.verification.findings import PDF, Finding
from tests.support.adk_sandbox import _clone_adk_env
from tests.support.planned_projects import with_plan
from tests.support.run_loop_fixtures import _RUFF_F841, _orch_with_workspace

_CHAPTERS = [{"index": 1, "title": "Wstęp", "focus": "cel"}, {"index": 2, "title": "Wyniki", "focus": "wyniki"}]


def _state() -> _RunState:
    return _RunState(user_prompt="", max_retries=2, multi_cycle_waves=False)


def test_rebuild_queue_detects_oscillating_failures(tmp_path: Path):
    adk_dir = _clone_adk_env(tmp_path)
    orch = NeuroSymbolicOrchestrator(adk_root=adk_dir, provider="mock")
    audits = iter(
        [
            {"pytest_status": "FAIL", "pytest_errors": [_RUFF_F841.format(name="width", line=19)]},
            {"pytest_status": "FAIL", "pytest_errors": ["FAILED test_core.py::test_draw - AssertionError"]},
            {"pytest_status": "FAIL", "pytest_errors": [_RUFF_F841.format(name="plot_df", line=17)]},
            {"pytest_status": "FAIL", "pytest_errors": [_RUFF_F841.format(name="bars", line=24)]},
        ]
    )
    orch._audit_factual_state = lambda _report: next(audits)
    state = _state()
    assert orch._next_generation(state, {}) is None
    assert orch._next_generation(state, {}) is None
    # The third audit repeats the first one under another variable name (A -> B -> A), but a repeat stops the run
    # only from the third generation on (2026-11-24: runs close to done were cut off too early).
    assert orch._next_generation(state, {}) is None
    assert orch._next_generation(state, {})["status"] == "COMPLETED_WITH_GAPS"


def test_exhausted_budget_delivers_work_with_listed_gaps(tmp_path: Path):
    orch = _orch_with_workspace(tmp_path, {"thesis.md": "## Rozdział 1: Wstęp\n\nTekst.\n"})
    orch._audit_factual_state = lambda _report: {
        "pytest_status": "FAIL",
        "pytest_errors": ["FAILED test_core.py::test_draw - AssertionError"],
        "chapters_missing": [6],
        "trigger_issues": ["Wskaźnik remisów 12,6% opisano jako wysoki."],
    }
    state = _state()
    state.generation = 4
    stop = orch._next_generation(state, {"status": "FAIL"})
    assert stop["status"] == "COMPLETED_WITH_GAPS"
    kinds = {g["kind"] for g in stop["gaps"]}
    assert {"kod", "rozdział", "ustalenie weryfikacji"} <= kinds

    thesis = (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    assert "Braki i ograniczenia realizacji" in thesis
    assert "Brak rozdziału 6" in thesis
    report = json.loads(orch.validation_report_path.read_text(encoding="utf-8"))
    assert len(report["gaps"]) == len(stop["gaps"])
    hitl = json.loads(orch.hitl_flag_path.read_text(encoding="utf-8")) if orch.hitl_flag_path.exists() else {}
    assert hitl.get("current_gate") != "GATE_QUEUE_REBUILD_EXHAUSTED"


def test_a_pdf_error_goes_to_its_chapter_and_its_repair_passes_only_when_the_pdf_compiles(tmp_path: Path):
    """04 of 5.12: `Q1_PDF` aimed at the whole thesis for an error of chapter 2. 02 of 4.12 (G2): three `*_PDF` repairs
    passed on the chapter checks while LaTeX failed on the same line."""
    orch = _orch_with_workspace(tmp_path, {"thesis.md": "## Rozdział 1: Wstęp\n\nTekst.\n\n## Rozdział 2: Wyniki\n\nTekst.\n"})
    with_plan(orch, {}, chapters=_CHAPTERS)
    state = _state()
    error = Finding("PDF compilation failed. The LaTeX error 'Undefined control sequence' is in thesis.md#ch2 (Chapter 2)", kind=PDF, file="thesis.md")
    added = orch._route_audit(state, {"pytest_status": "PASS", "csv_columns": ["method"], "trigger_issues": [error]}, 1)

    assert added == []  # no task on the whole thesis: the chapter's writer gets it
    assert orch._project_h().vertices["thesis.md#ch2"].state == "stale"
    assert orch._requeue_stale_chapters(state)
    [task] = state.tasks
    assert task["target_node"] == "thesis.md" and task["task_id"].endswith("_ch2") and task["compile_pdf"] is True
    assert "Undefined control sequence" in task["description"]

    orch._pdf_failure_report = lambda: {"status": "FAIL", "issues": ["PDF compilation failed. Undefined control sequence \\ndla"]}
    failed = orch._run_verification_step(dict(task), include_docs=False)
    assert failed["status"] == "FAIL" and "\\ndla" in json.dumps(failed)

    orch._pdf_failure_report = lambda: None
    assert orch._run_verification_step(dict(task), include_docs=False)["status"] == "PASS"


def test_the_findings_of_a_failed_defense_go_to_the_module_the_chapter_or_the_whole_thesis(tmp_path: Path):
    """§LX: a module's finding fails it for the re-plan, a chapter's sends that chapter back, a missing chapter gets its
    task, and only what no chapter holds is one task on the whole thesis."""
    orch = _orch_with_workspace(tmp_path, {"plot_results.py": "X = 1\n", "thesis.md": "## Rozdział 1: Wstęp\n\nTekst.\n"})
    h = with_plan(orch, {"plot_results.py": '"""Plots."""\nX: int = 1\n'}, chapters=_CHAPTERS)
    h.vertices["plot_results.py"].state = "verified"
    save(h, orch.hypergraph_path)
    state = _state()
    added = orch._route_audit(
        state,
        {
            "pytest_status": "PASS",
            "csv_columns": ["method", "metric", "value"],
            "chapters_missing": [2],
            "trigger_issues": [
                "W pliku plot_results.py warunek if 'unstack' jest zawsze prawdziwy.",
                "TYPED_PROJECT_NUMBER [thesis.md, Chapter 1]: these numbers are values of the project typed into the text: 0.5",
                "Brak liczb w zdaniach o wynikach.",
            ],
        },
        2,
    )
    h = orch._project_h()
    assert h.vertices["plot_results.py"].state == "failed"
    assert "unstack" in json.dumps(h.vertices["plot_results.py"].history)
    assert h.vertices["thesis.md#ch1"].state == "stale" and "TYPED_PROJECT_NUMBER" in " ".join(h.vertices["thesis.md#ch1"].history[-1]["issues"])
    assert added == ["Q2_CH2", "Q2_THESIS"]
    by_id = {t["task_id"]: t for t in state.tasks}
    assert by_id["Q2_CH2"]["target_node"] == "thesis.md#ch2" and "Wyniki" in by_id["Q2_CH2"]["description"]
    assert "[K1] Brak liczb" in by_id["Q2_THESIS"]["description"] and "[K2]" not in by_id["Q2_THESIS"]["description"]
    assert by_id["Q2_THESIS"]["assigned_agent"] == "seed_writer"
