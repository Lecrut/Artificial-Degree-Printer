"""The final gate fails and keeps failing (§LVII.7): 02 of 4.12 passed its defense, its PDF never compiled, and three
generations of `*_PDF` repairs passed on a check weaker than the compilation (§LVII.2). The failure is routed (§LX):
a PDF error with no chapter is one task on the whole thesis, which passes only when the PDF compiles (G2), and the run
ends with the failure listed as a gap.

The real `_pdf_failure_report` runs, only the LaTeX build is made to fail. With its messages reworded so they name no
PDF, LaTeX or tectonic, the failure is still the PDF's: the routing reads its kind, not its words (§LVII.10)."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from adk.orchestration import agent_texts as texts
from adk.orchestrator import NeuroSymbolicOrchestrator

_REWORDED = {"PDF_FAILED": "Dokument się nie złożył", "NO_TECTONIC_LOG": "brak dziennika składu"}


@pytest.mark.parametrize("wording", ["as_written", "reworded"])
def test_a_pdf_that_never_compiles_is_routed_and_ends_as_a_gap(
    tmp_path: Path, monkeypatch: pytest.MonkeyPatch, wording: str
) -> None:
    from adk.mocks import install_simulated_agents
    from adk.tools.building import thesis_publisher
    from tests.support.adk_sandbox import _clone_adk_env

    if wording == "reworded":
        for name, text in _REWORDED.items():
            monkeypatch.setattr(texts, name, text)
    failure = texts.PDF_FAILED
    install_simulated_agents()
    orch = NeuroSymbolicOrchestrator(adk_root=_clone_adk_env(tmp_path), enable_layer4=False, provider="mock")
    monkeypatch.delenv("HARNESS_SKIP_PDF")  # the real check of the PDF runs ...
    compiled: list[Path] = []
    monkeypatch.setattr(thesis_publisher, "compile_latex_to_pdf", lambda tex, *_a, **_k: compiled.append(tex) and False)  # ... and fails
    seen = len(orch.logger.events_path.read_text(encoding="utf-8").splitlines()) if orch.logger.events_path.exists() else 0

    result = orch.run("Zbuduj moduł walidacji parametrów")

    events = [json.loads(line) for line in orch.logger.events_path.read_text(encoding="utf-8").splitlines()[seen:]]
    rebuilt = [e for e in events if e["event"] == "FINDINGS_ROUTED"]
    assert result["status"] == "COMPLETED_WITH_GAPS" and result["reason"] == "QUEUE_REBUILD_EXHAUSTED"
    assert rebuilt and [e["generation"] for e in rebuilt] == list(range(1, len(rebuilt) + 1))
    # every generation gave the failure to a task checked by compiling, never to a writer's task that passes without it
    by_id = {t.get("task_id"): t for t in result["tasks"]}
    assert all(e["task_ids"] and all(by_id[t].get("compile_pdf") for t in e["task_ids"]) for e in rebuilt)
    pdf_tasks = [by_id[t] for e in rebuilt for t in e["task_ids"]]
    # G2: a PDF repair is checked by compiling, so with a PDF that never compiles none of them passes
    assert pdf_tasks and all(t.get("compile_pdf") and t["status"] != "DONE" for t in pdf_tasks)
    assert len(compiled) > len(rebuilt)  # every generation compiled again, the repairs as well
    assert any(failure in json.dumps(g, ensure_ascii=False) for g in result["gaps"])
