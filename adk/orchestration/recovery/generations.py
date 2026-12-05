"""Recovery: queues rebuilt from the factual audit, and delivery with listed gaps."""

from __future__ import annotations


import re
from pathlib import Path
from typing import Any

from adk.orchestration import agent_texts as texts
from adk.core.models import read_json_state, write_json_state
from adk.tools.building import (
    edit_document_section,
)
from adk.orchestration.common import (
    GAPS_SECTION_TITLE,
    _clip_log,
    _is_document,
    _plain_text,
    THESIS_FILE,
    _RunState,
    _agent_for_path,
)
from adk.orchestration.verification.failure_kinds import _collect_report_issues, _issue_signature
from adk.tools.verification.findings import PDF, POINTER, kind_of


_POINTER_FINDING = re.compile(
    r"\\ref_|pointer|symbolic tag|^(?:Symbol|Row selector|Column|Figure reference|Citation key) '[^']*' not found in", re.I
)


def _is_pointer_finding(finding: str) -> bool:
    """A finding of the pointer compiler (`ref_compiler`): it concerns the thesis, whatever file it names. A finding
    that kept its fields says so itself (F3); plain text (after JSON) is recognised by its wording."""
    if (kind := kind_of(finding)) is not None:
        return kind == POINTER
    return bool(_POINTER_FINDING.search(finding.strip()))


def _is_pdf_failure(finding: str) -> bool:
    """A failure of the PDF build: it gets a `*_PDF` task, which passes only when the PDF compiles (G2). Read from
    the finding's kind (F3); by its wording only for plain text, because a reworded message turned a PDF failure into
    a writer's task that passed without compiling (§LVII.10)."""
    if (kind := kind_of(finding)) is not None:
        return kind == PDF
    return any(token in finding.lower() for token in ("pdf", "tectonic", "latex"))


class RecoveryMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _pointer_fix_is_writers(self, report: dict[str, Any], target_file: str) -> bool:
        """A repair of a thesis whose findings are all pointer findings, aimed at a code file while the results exist:
        the pointer is the writer's (it picks a target from 'may_cite'), the producer is fine. 2026-11-24 (01): the
        planner sent `Column 'q_learning+win_rate' not found` to experiment.py, the coder broke it and the results
        were lost. Without results the producer is the right place, so that case stays with the planner."""
        issues = _collect_report_issues(report)
        return bool(
            issues
            and _is_document(str(report.get("failed_file") or ""))
            and not _is_document(target_file)
            and (self.workspace_dir / "results.csv").is_file()
            and all(_is_pointer_finding(i if isinstance(i, str) else str(i)) for i in issues)
        )

    def _tasks_from_audit(self, audit: dict[str, Any], generation: int) -> list[dict[str, Any]]:
        """Turn the factual audit into the only tasks still worth doing."""
        prefix = f"Q{generation}"
        tasks: list[dict[str, Any]] = []
        by_file: dict[str, list[str]] = {}
        if audit.get("pytest_status") != "PASS" or audit.get("pytest_errors"):
            py_errs = audit.get("pytest_errors") or []
            # One task per file named in the diagnostics: the repair goes to the file that failed, not to a file
            # guessed from a substring of the message.
            unlocated: list[str] = []
            for err in py_errs:
                paths = self._workspace_paths_in(err)
                for rel in paths:
                    by_file.setdefault(self._repair_target(rel), []).append(err)
                if not paths:
                    unlocated.append(err)
            for idx, (rel, errs) in enumerate(by_file.items(), 1):
                tasks.append(
                    {
                        "task_id": f"{prefix}_FIX{idx}",
                        "description": texts.fix_file_task(rel, errs),
                        "target_node": rel,
                        "assigned_agent": _agent_for_path(rel),
                        "status": "TODO",
                    }
                )
            if unlocated or not by_file:
                detail = "; ".join(unlocated) or texts.PYTEST_FAILS
                tasks.append(
                    {
                        "task_id": f"{prefix}_CODE",
                        "description": texts.fix_code_task(detail),
                        "target_node": self._entry_file() or THESIS_FILE,
                        "assigned_agent": "seed_coder",
                        "status": "TODO",
                    }
                )
        elif not audit.get("csv_columns"):
            # Results are produced by running the experiment; a missing file is a defect of the producing code.
            tasks.append(
                {
                    "task_id": f"{prefix}_RESULTS",
                    "description": texts.RESULTS_TASK,
                    "target_node": self._entry_file() or THESIS_FILE,
                    "assigned_agent": "seed_coder",
                    "status": "TODO",
                }
            )
        for number in audit.get("chapters_missing") or []:
            tasks.append(
                {
                    "task_id": f"{prefix}_CH{number}",
                    "description": texts.write_chapter_task(number),
                    "target_node": THESIS_FILE,
                    "assigned_agent": "seed_writer",
                    "status": "TODO",
                }
            )
        # Every critic finding becomes work: findings that name a workspace file go to that file, the rest
        # (claims, numbers, contradictions in the text) go to the writer, each with its own id. Findings that
        # still stand when the budget runs out are listed as gaps (see _finalize_with_gaps), never dropped.
        handled = {err for errs in by_file.values() for err in errs}
        # While the code fails or has written no results, a pointer to results cannot resolve whatever the writer
        # does: such findings wait for green code and stay listed as gaps meanwhile (U9, 2026-11-15: every
        # generation Q1-Q4 gave the writer CRITIC + REFS on \ref_csv while results.csv did not exist).
        code_red = audit.get("pytest_status") != "PASS" or bool(audit.get("pytest_errors")) or not audit.get("csv_columns")

        def _waits_for_results(text: str) -> bool:
            return code_red and ("ref_csv" in text or "csv" in text.lower())

        h = self._project_h()
        known_files = sorted({f for v in (h.vertices if h else {}) for f in h.files_of(v) if f.endswith(".py")})
        content_findings: list[str] = []
        for issue in audit.get("trigger_issues") or []:
            text = str(issue)
            if text in handled or _waits_for_results(text) or _is_pdf_failure(issue if isinstance(issue, str) else text):
                continue
            named = [p for p in known_files if re.search(rf"(?<![\w/]){re.escape(Path(p).name)}\b", text)]
            # A finding about a pointer in the thesis names the code file the pointer aims at, but the pointer is
            # the writer's (N bag): on 2026-11-16 "Symbol 'CONFIG' not found in 'config.py'" went to the coder (X6).
            if named and not _is_pointer_finding(issue if isinstance(issue, str) else text):
                target = self._repair_target(named[0])
                tasks.append(
                    {
                        "task_id": f"{prefix}_FIX_{Path(target).stem}_{len(tasks) + 1}",
                        "description": texts.fix_finding_task(target, text),
                        "target_node": target,
                        "assigned_agent": _agent_for_path(target),
                        "status": "TODO",
                    }
                )
            else:
                content_findings.append(text)
        # Broken pointers and critic findings on the same thesis are one task, not two (REFS was always BLOCKED
        # behind a failed CRITIC on the same file).
        content_findings += [
            str(err) for err in audit.get("symbolic_errors") or [] if not _waits_for_results(str(err)) and str(err) not in content_findings
        ]
        if content_findings:
            numbered = "\n".join(f"[K{i}] {finding}" for i, finding in enumerate(content_findings, 1))
            tasks.append(
                {
                    "task_id": f"{prefix}_CRITIC",
                    "description": texts.critic_task(numbered),
                    "target_node": THESIS_FILE,
                    "assigned_agent": "seed_writer",
                    "status": "TODO",
                }
            )

        pdf_failures = [str(i) for i in audit.get("trigger_issues") or [] if _is_pdf_failure(i if isinstance(i, str) else str(i))]
        if pdf_failures:
            trigger_raw = " ".join(pdf_failures)
            # §XLII.3.3: the chapter the LaTeX error is in, when the PDF report located it, and the error as written.
            located = re.search(r"thesis\.md#ch(\d+)", trigger_raw)
            tasks.append(
                {
                    "task_id": f"{prefix}_PDF",
                    "description": texts.pdf_task(_clip_log(trigger_raw)),
                    "target_node": f"{THESIS_FILE}#ch{located.group(1)}" if located else THESIS_FILE,
                    "assigned_agent": "seed_writer",
                    "status": "TODO",
                    "compile_pdf": True,  # its verification compiles the PDF (G2)
                }
            )
        if not tasks:
            detail = "; ".join(audit.get("trigger_issues") or []) or texts.FINAL_GATE_FAILED
            tasks.append(
                {
                    "task_id": f"{prefix}_CLOSE",
                    "description": texts.close_task(detail),
                    "target_node": THESIS_FILE,
                    "assigned_agent": "seed_writer",
                    "status": "TODO",
                }
            )
        return tasks

    def _finalize_with_gaps(self, audit: dict[str, Any], report: dict[str, Any]) -> dict[str, Any]:
        """Close an exhausted run: list every unresolved finding, write it into the thesis, try to build the PDF.

        The gap section is generated from data, not by a model, so it cannot hide or soften what is missing.
        """
        gaps: list[dict[str, str]] = []
        seen: set[str] = set()

        def _add(kind: str, detail: str) -> None:
            text = str(detail).strip()
            if text and text not in seen:
                seen.add(text)
                gaps.append({"kind": kind, "detail": text})

        for err in audit.get("pytest_errors") or []:
            _add("kod", err)
        for number in audit.get("chapters_missing") or []:
            _add("rozdział", f"Brak rozdziału {number}.")
        for err in audit.get("symbolic_errors") or []:
            _add("wskaźnik", err)
        for issue in audit.get("trigger_issues") or []:
            _add("ustalenie weryfikacji", issue)
        for finding in audit.get("review_blocking") or []:  # F5: what the reviewer still found blocking at the end
            _add("recenzja", f"{finding.get('where') or 'eksperyment'}: {finding.get('problem')} Poprawka: {finding.get('fix')}")
        h = self._project_h()
        for vertex in sorted(v for v, x in (h.vertices.items() if h is not None else []) if x.kind == "chapter" and x.state == "stale"):
            _add("rozdział", texts.chapter_left_stale(vertex))  # written against earlier results, never rewritten (§LIII S6)
        queue = read_json_state(self.task_queue_path) if self.task_queue_path.exists() else []
        for task in queue if isinstance(queue, list) else []:
            if isinstance(task, dict) and task.get("status") == "FAILED":
                _add("zadanie", f"{task.get('task_id')} ({task.get('status')}): {task.get('description', '')}")
            if isinstance(task, dict) and task.get("harness_bug"):
                bug = task["harness_bug"]
                kind = "naprawa bez postępu" if bug.get("source") == "agent" else "błąd harnessu"
                _add(kind, f"{task.get('task_id')}: {bug.get('reason', '')} Pliki: {bug.get('files_in_error') or bug.get('file')}")

        thesis_md = self.workspace_dir / "thesis.md"
        if self.include_docs and thesis_md.exists() and gaps:
            lines = [
                "Poniższa lista została wygenerowana automatycznie z raportu weryfikacji, a nie przez model językowy. "
                "Wymienia ustalenia, których nie udało się usunąć w budżecie napraw.",
                "",
            ]
            lines += [f"{i}. [{g['kind']}] {_plain_text(g['detail'])}" for i, g in enumerate(gaps, 1)]
            edit_document_section(thesis_md, GAPS_SECTION_TITLE, "\n".join(lines))

        pdf_failure = self._pdf_failure_report()
        if pdf_failure is not None:
            _add("pdf", "; ".join(pdf_failure.get("issues") or ["Kompilacja PDF nie powiodła się."]))

        closed = dict(report)
        closed["gaps"] = gaps
        closed["summary"] = f"Zakończono z brakami: {len(gaps)} nierozwiązanych ustaleń."
        write_json_state(self.validation_report_path, closed)
        print(f"  [KONIEC Z BRAKAMI] {len(gaps)} nierozwiązanych ustaleń zapisano w pracy i w raporcie.", flush=True)
        return {"gaps": gaps, "pdf_ok": pdf_failure is None}

    def _rebuild_queue(self, report: dict[str, Any], generation: int, seen_signatures: list[str]) -> dict[str, Any]:
        """After 3 failed repairs, drop the old queue and return a new one, or a terminal payload.

        `seen_signatures` holds every audit signature of this run (appended here), so an A -> B -> A
        oscillation is recognised as a repeat, not only an immediate A -> A.
        """
        audit = self._audit_factual_state(report)
        signature = _issue_signature(
            {
                "issues": audit.get("pytest_errors", [])
                + [f"missing-chapter-{n}" for n in audit.get("chapters_missing", [])]
                + audit.get("symbolic_errors", [])
                + audit.get("trigger_issues", [])
            }
        )
        print(
            f"\n  [AUDYT STANU] pytest={audit.get('pytest_status')}, "
            f"brak rozdziałów={audit.get('chapters_missing')}, "
            f"błędy symboliczne={len(audit.get('symbolic_errors') or [])}",
            flush=True,
        )
        repeated = signature in seen_signatures
        seen_signatures.append(signature)
        if (repeated and generation >= 3) or generation >= 4:
            if repeated:
                reason = "AUDYT PLIKOW SIE NIE ZMIENIL PO WIELOKROTNYCH PROBACH."
            else:
                reason = "WYCZERPANO CZTERY PRZEBUDOWY KOLEJKI."
            # Exhaustion delivers the work with its gaps listed, instead of pausing with no artifact at all.
            self._shout_problem_stop(f"{reason} KONCZE PRACE Z JAWNA LISTA BRAKOW.")
            closing = self._finalize_with_gaps(audit, report)
            return {
                "stop": {
                    "status": "COMPLETED_WITH_GAPS",
                    "reason": "QUEUE_REBUILD_EXHAUSTED",
                    "audit": audit,
                    "gaps": closing["gaps"],
                    "pdf_ok": closing["pdf_ok"],
                }
            }
        tasks = self._tasks_from_audit(audit, generation + 1)
        write_json_state(self.task_queue_path, tasks)
        print(
            f"  [NOWA KOLEJKA {generation + 1}/4] {len(tasks)} zadań z audytu, stara kolejka przerwana.",
            flush=True,
        )
        self._record_evolution_event(
            {"type": "QUEUE_REBUILT", "generation": generation + 1, "task_ids": [t["task_id"] for t in tasks]}
        )
        return {"tasks": tasks, "signature": signature}

    def _next_generation(self, state: _RunState, report: dict[str, Any]) -> dict[str, Any] | None:
        """Replace the queue with one built from the factual audit; the terminal payload when the budget is spent."""
        if self._requeue_stale_chapters(state):  # chapters stale on new results first, also before the end (§LIII S6)
            return None
        rebuilt = self._rebuild_queue(report, state.generation, state.seen_audit)
        if "stop" in rebuilt:
            stop = rebuilt["stop"]
            stop.update(state.outcome(validation_report={**report, "gaps": stop.get("gaps", [])}))
            return stop
        state.tasks = rebuilt["tasks"] + self._carry_over(state.tasks)
        state.generation += 1
        return None
