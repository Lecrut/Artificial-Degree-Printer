"""Which verification applies to a task: a task is judged on its own node, an intermediate task ignores what is still to come, the final defense checks everything with no model, and the red team reads in the review round (§LX)."""

from __future__ import annotations

import json
from pathlib import Path

from adk.mocks import code_fixtures as fx
from adk.mocks.scenarios import config_source
from adk.orchestration.common import _RunState
from adk.orchestrator import NeuroSymbolicOrchestrator
from tests.support.adk_sandbox import _clone_adk_env
from tests.support.failed_vertex_project import _planned
from tests.support.orchestrator_sandbox import _orch
from tests.support.phased_orchestrator import _setup_test_orchestrator
from tests.support.workspace_files import _write


def test_intermediate_task_ignores_pending_future_dependencies(tmp_path: Path) -> None:
    """Verify that intermediate tasks (is_final_gate=False) do not fail due to unmaterialized future task files."""
    orch = _setup_test_orchestrator(tmp_path)

    tasks = [
        {"task_id": "T1", "target_node": "thesis.md", "assigned_agent": "seed_writer", "status": "IN_PROGRESS"},
        {"task_id": "T2", "target_node": "config.py", "assigned_agent": "seed_coder", "status": "TODO"},
        {"task_id": "T3", "target_node": "core.py", "assigned_agent": "seed_coder", "status": "TODO"},
        {"task_id": "T4", "target_node": "results.csv", "assigned_agent": "seed_tester", "status": "TODO"},
        {"task_id": "T5", "target_node": "thesis.md", "assigned_agent": "seed_writer", "status": "TODO"},
    ]
    orch.task_queue_path.write_text(json.dumps(tasks), encoding="utf-8")

    doc_path = orch.workspace_dir / "thesis.md"
    doc_path.write_text(
        "# Wstęp\nParametr: \\ref_ast{config.py:ALPHA}, wynik: \\ref_csv{results.csv:accuracy}.\n",
        encoding="utf-8",
    )

    report = orch._run_verification_step(tasks[0], include_docs=True, is_final_gate=False)
    assert report["status"] == "PASS"

    val_data = json.loads(orch.validation_report_path.read_text(encoding="utf-8"))
    assert val_data["status"] == "PASS"
    assert set(val_data["supervisors"]) == {"code_auditor", "pointer_compiler", "metric_registration"}


def test_final_defense_gate_enforces_all_references_and_redteam(tmp_path: Path) -> None:
    """Verify that Gate 3 final defense (is_final_gate=True) strictly validates missing files and runs redteam."""
    orch = _setup_test_orchestrator(tmp_path)

    tasks = [
        {"task_id": "T1", "target_node": "thesis.md", "assigned_agent": "seed_writer", "status": "DONE"},
        {"task_id": "T2", "target_node": "config.py", "assigned_agent": "seed_coder", "status": "DONE"},
        {"task_id": "T3", "target_node": "core.py", "assigned_agent": "seed_coder", "status": "DONE"},
        {"task_id": "T4", "target_node": "results.csv", "assigned_agent": "seed_tester", "status": "DONE"},
        {"task_id": "T5", "target_node": "thesis.md", "assigned_agent": "seed_writer", "status": "DONE"},
    ]
    orch.task_queue_path.write_text(json.dumps(tasks), encoding="utf-8")

    doc_path = orch.workspace_dir / "thesis.md"
    doc_path.write_text("# Wstęp\nParametr: \\ref_ast{config.py:ALPHA}\n", encoding="utf-8")

    report = orch._run_verification_step(tasks[-1], include_docs=True, is_final_gate=True)
    assert report["status"] == "FAIL"

    val_data = json.loads(orch.validation_report_path.read_text(encoding="utf-8"))
    assert val_data["status"] == "FAIL"
    assert val_data["supervisors"]["pointer_compiler"]["status"] == "FAIL"


def test_the_defense_calls_no_model(tmp_path: Path):
    """§LX.2 pt 5: the defense is what the harness proves; 03 of 1.12 called the red team 15 times at ~120k tokens while
    one typed number failed every defense (§LIII S9). It reads in the review round now."""
    orch, _h = _planned(tmp_path)
    orch.include_docs = False
    (orch.workspace_dir / "config.py").write_text(config_source(fx.TICTACTOE_CONFIG_AST_NODES), encoding="utf-8")
    (orch.workspace_dir / "core.py").write_text(fx.TICTACTOE_CORE_CODE, encoding="utf-8")
    called: list[str] = []
    orch._call_agent = lambda md, *_a, **_k: called.append(Path(md).name) or {"status": "ok", "output": {"status": "PASS", "issues": []}}
    report = orch._run_verification_step({"task_id": "FINAL", "target_node": "core.py"}, include_docs=False, is_final_gate=True)
    assert report["status"] == "PASS" and called == []
    assert report["supervisors"]["metric_registration"] == {"status": "PASS", "issues": []}


def test_gate_3_does_not_send_a_missing_pdf_back_to_the_writer(tmp_path: Path):
    """A missing thesis.pdf is the publisher's job. Gate 3 must not fail the thesis over it."""
    import shutil

    from adk.orchestrator import NeuroSymbolicOrchestrator

    src_adk = Path(__file__).resolve().parent.parent.parent / "adk"
    dst_adk = tmp_path / "adk"
    shutil.copytree(src_adk / "state", dst_adk / "state")
    shutil.copytree(src_adk / "agents", dst_adk / "agents")
    shutil.copytree(src_adk / "tools", dst_adk / "tools")
    ws = dst_adk / "workspace"
    ws.mkdir(parents=True, exist_ok=True)

    # Seed valid code and test
    (ws / "config.py").write_text("ALPHA = 0.1\n", encoding="utf-8")
    (ws / "core.py").write_text("import config\n\n\ndef run():\n    return config.ALPHA\n", encoding="utf-8")
    (ws / "test_core.py").write_text("def test_ok(): assert True\n", encoding="utf-8")
    (ws / "results.csv").write_text("method,score\nbaseline,0.5\nproposed,0.9\n", encoding="utf-8")
    (ws / "references.bib").write_text("@article{key1, author={Author}, title={Title}, year={2024}}\n", encoding="utf-8")
    (ws / "thesis.md").write_text(
        "## Rozdział 1: Wstęp\nCel \\ref_ast{config.py:ALPHA}.\n"
        "## Rozdział 2: SOTA\nPrzegląd \\cite{key1}.\n"
        "## Rozdział 3: Architektura\nModel.\n"
        "## Rozdział 4: Implementacja\nKod.\n"
        "## Rozdział 5: Wyniki\nWyniki \\ref_csv{results.csv:score}.\n"
        "## Rozdział 6: Podsumowanie\nWnioski.\n",
        encoding="utf-8",
    )

    orch = NeuroSymbolicOrchestrator(adk_root=dst_adk, enable_layer4=False, include_docs=True, provider="mock")
    defense_task = {"task_id": "GATE_3_DEFENSE", "target_node": "thesis.md", "assigned_agent": "seed_writer"}

    report = orch._run_verification_step(defense_task, include_docs=True, is_final_gate=True)
    assert report["status"] == "PASS"
    all_issues = " ".join(report.get("issues", []))
    assert "thesis.pdf" not in all_issues.lower()


def test_mock_queue_does_not_compile_pdf(tmp_path: Path):
    from adk.orchestrator import NeuroSymbolicOrchestrator

    orch = NeuroSymbolicOrchestrator(adk_root=tmp_path, enable_layer4=False, provider="mock")
    assert orch._pdf_failure_report() is None


def test_a_chapter_is_compiled_on_its_own_with_the_other_chapters_headings_only(tmp_path: Path, monkeypatch) -> None:
    """B3 (audit of 7.12): a stray `$` after a pointer in 01 passed every pattern; only the final PDF failed."""
    orch = NeuroSymbolicOrchestrator(adk_root=tmp_path, enable_layer4=False, include_docs=True, provider="mock")
    orch.workspace_dir.mkdir(parents=True, exist_ok=True)
    (orch.workspace_dir / "thesis.md").write_text(
        "# Praca\n\n## Rozdział 1: Wstęp\nTekst pierwszy.\n\n## Rozdział 2: Wyniki\nWartość 0.95$ bez pary.\n\n## Wnioski\nKoniec.\n",
        encoding="utf-8",
    )
    assert orch._chapter_compile_findings(2) == []  # the suite skips LaTeX
    monkeypatch.delenv("HARNESS_SKIP_PDF", raising=False)
    seen: list[str] = []

    def compile_thesis(workspace: Path):
        text = (workspace / "thesis.md").read_text(encoding="utf-8")
        seen.append(text)
        if "$" not in text:
            return None
        return ("The LaTeX error 'Missing $ inserted' is in thesis.md#ch2 (Chapter 2).", "! Missing $ inserted.")

    orch._compile_thesis = compile_thesis
    [finding] = orch._chapter_compile_findings(2)
    assert finding.startswith("CHAPTER_DOES_NOT_COMPILE thesis.md#ch2") and "Missing $ inserted" in finding and finding.chapter == 2
    skeleton = "# Praca\n\n## Rozdział 1: Wstęp\n\n## Rozdział 2: Wyniki\n\n## Wnioski\n\n"
    assert seen == [skeleton, "# Praca\n\n## Rozdział 1: Wstęp\n\n## Rozdział 2: Wyniki\nWartość 0.95$ bez pary.\n\n## Wnioski\n\n"]
    assert orch._chapter_compile_findings(7) == [] and len(seen) == 2  # no such chapter: nothing to compile
    orch._compile_thesis = lambda _w: ("a broken template", "! Undefined control sequence.")
    assert orch._chapter_compile_findings(2) == []  # the headings alone fail: no chapter is to blame, the PDF gate is
    orch._compile_thesis = lambda _w: None
    assert orch._chapter_compile_findings(3) == []  # `## Wnioski` is chapter 3 by its place


def test_edge_scoped_verification_skips_the_pointer_compiler_for_v1(tmp_path: Path):
    adk_dir = _clone_adk_env(tmp_path)
    orch = NeuroSymbolicOrchestrator(adk_root=adk_dir, enable_layer4=True, include_docs=True, provider="mock")

    # Prepare workspace where results.csv is older than config.py; editing v1 should NOT fail on stale_csv_files
    ws = adk_dir / "workspace"
    (ws / "config.py").write_text("ALPHA: float = 0.2\n", encoding="utf-8")
    (ws / "results.csv").write_text("method,win_rate\nbaseline,0.5\nproposed,0.8\n", encoding="utf-8")

    v1_task = {
        "task_id": "T1",
        "description": "Edit config.py parameters",
        "target_node": "config.py",
        "assigned_agent": "seed_coder",
        "status": "IN_PROGRESS",
    }
    report_v1 = orch._run_verification_step(v1_task, include_docs=True, is_final_gate=False)
    assert report_v1["status"] == "PASS"
    assert report_v1["supervisors"]["pointer_compiler"]["status"] == "SKIPPED_OUT_OF_EDGE_SCOPE"
    assert report_v1["supervisors"]["metric_registration"]["status"] == "PASS"


def test_a_task_passes_despite_a_broken_file_it_does_not_own(tmp_path: Path) -> None:
    """2026-11-13: T7-T9 had correct modules and were FAILED because of three broken siblings."""
    orch = _orch(tmp_path)
    ws = orch.workspace_dir
    _write(ws, "src/__init__.py", "")
    _write(ws, "src/q_learner.py", "class QLearner:\n    def act(self) -> int:\n        return 0\n")
    _write(ws, "src/tictoc_env.py", "def broken(:\n")

    report = orch._run_verification_step(
        {"task_id": "T7", "target_node": "src/q_learner.py", "assigned_agent": "seed_coder"}, include_docs=False
    )

    assert report["status"] == "PASS", report
    assert any("tictoc_env.py" in w and "Outside the task's scope" in w for w in report.get("warnings", []))


def test_writer_task_is_not_judged_on_code(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    ws = orch.workspace_dir
    _write(ws, "core.py", "def broken(:\n")
    _write(ws, "thesis.md", "# Wstęp\nTekst bez wskaźników.\n")

    report = orch._run_verification_step(
        {"task_id": "T15", "target_node": "thesis.md", "assigned_agent": "seed_writer"}, include_docs=True
    )

    assert report["status"] == "PASS", report


def test_cross_role_writes_are_logged(tmp_path: Path) -> None:
    """A tester writing a module is logged (R6). A coder writing a test is skipped outright (N2, 2026-11-15;
    see tests/test_run_1115_fixes.py)."""
    orch = _orch(tmp_path)
    orch._materialize_workspace_artifact(
        "test_game.py",
        {"files": [
            {"filename": "test_game.py", "content": "def test_x() -> None:\n    pass\n"},
            {"filename": "game.py", "content": "X = 1\n"},
        ]},
        writer={"agent": "seed_tester", "task_id": "T10"},
    )

    events = json.loads(orch.evolution_history_path.read_text(encoding="utf-8"))["events"]
    kinds = {e["type"]: e for e in events}
    assert kinds["CROSS_ROLE_WRITE"]["files"] == ["game.py"]


def test_the_red_team_sees_the_hypothesis_status_and_what_the_review_settled(tmp_path: Path) -> None:
    """§LIX.2 pt 4: the red team checks code, results and text agree; what the code computed of the hypothesis and what
    the final reviewer already settled are given, not reopened. It reads in the review round, after the reviewer (§LX)."""
    import shutil

    from adk.orchestrator import NeuroSymbolicOrchestrator
    from adk.tools.verification.hypothesis import CONFIRMED

    src_adk = Path(__file__).resolve().parent.parent.parent / "adk"
    dst_adk = tmp_path / "adk"
    for part in ("state", "agents", "tools"):
        shutil.copytree(src_adk / part, dst_adk / part)
    ws = dst_adk / "workspace"
    ws.mkdir(parents=True, exist_ok=True)
    (ws / "config.py").write_text("ALPHA = 0.1\n", encoding="utf-8")
    (ws / "results.csv").write_text("method,metric,value,std_dev,n_runs\nbaseline,score,0.5,0.01,5\nproposed,score,0.9,0.01,5\n", encoding="utf-8")
    (ws / "thesis.md").write_text("## Rozdział 1: Wstęp\nCel \\ref_ast{config.py:ALPHA}.\n", encoding="utf-8")
    orch = NeuroSymbolicOrchestrator(adk_root=dst_adk, enable_layer4=False, include_docs=True, provider="mock")
    hypothesis = {"method": "proposed", "baseline": "baseline", "metric": "score", "better": "higher"}
    orch.blueprint_path.write_text(json.dumps({"hypothesis": hypothesis, "metrics": ["score"]}), encoding="utf-8")
    orch._review_settled = ["Rozdział 1 nie podaje celu."]
    sent: dict[str, dict] = {}
    orch._call_agent = lambda md, payload, **_kw: sent.setdefault(Path(md).stem, payload) and None or {"status": "ok", "output": {"findings": []}}
    assert orch._review_thesis(_RunState(user_prompt="", max_retries=1, multi_cycle_waves=False)) is False
    assert list(sent) == ["thesis_reviewer", "redteam_critic_guard"]
    payload = sent["redteam_critic_guard"]
    assert payload["hypothesis_status"]["status"] == CONFIRMED and payload["settled"] == ["Rozdział 1 nie podaje celu."]
    assert {"code_files", "csv_files", "compiled_docs", "declared_metrics", "metric_registration_findings"} <= set(payload)
    assert "Cel" in payload["compiled_docs"]["thesis.md"]
