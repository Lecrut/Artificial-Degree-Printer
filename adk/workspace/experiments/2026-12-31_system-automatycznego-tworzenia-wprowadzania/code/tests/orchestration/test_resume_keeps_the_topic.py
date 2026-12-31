"""A resumed run skips the interview; the author's answers (and decisions during the run) come back from
`state/user_prompt.md`, a state file every snapshot and resume carries (9.12: a resumed own thesis lost them)."""

from __future__ import annotations

from pathlib import Path

from adk.orchestration.run.snapshots import PROMPT_FILE, STATE_FILES
from adk.orchestrator import NeuroSymbolicOrchestrator
from tests.support.adk_sandbox import _clone_adk_env


def _orch(tmp_path: Path) -> NeuroSymbolicOrchestrator:
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), provider="mock")
    orch._plan_phase = lambda *_a, **_kw: {"stop": {"status": "planned"}}
    orch._resume_phase = lambda _label: {"stop": {"status": "resumed"}}
    return orch


def test_a_new_run_keeps_its_topic_in_state(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    orch.run(user_prompt="Temat\n\nDecisions of the thesis author: - metryka -> F1")
    assert PROMPT_FILE in STATE_FILES
    assert (orch.state_dir / PROMPT_FILE).read_text(encoding="utf-8").endswith("metryka -> F1")


def test_a_resumed_run_works_from_the_topic_with_the_answers(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    orch.state_dir.mkdir(parents=True, exist_ok=True)
    (orch.state_dir / PROMPT_FILE).write_text("Temat + odpowiedzi autora", encoding="utf-8")
    orch.run(user_prompt="Temat", resume="live")
    assert orch.current_user_prompt == "Temat + odpowiedzi autora"


def test_a_resume_of_an_older_run_without_the_file_uses_the_prompt_given(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    orch.run(user_prompt="Temat", resume="live")
    assert orch.current_user_prompt == "Temat"
