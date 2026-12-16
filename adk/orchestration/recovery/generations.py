"""Recovery after a failed defense or PDF build: its findings routed where every other finding goes (§LX), the
generation count that bounds it, and delivery with listed gaps."""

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
    _plain_text,
    THESIS_FILE,
    _RunState,
    _agent_for_path,
)
from adk.orchestration.planning import task_templates as templates
from adk.orchestration.verification.document_audit import _chapter_of_pointer
from adk.orchestration.verification.failure_kinds import _issue_signature
from adk.tools.verification.findings import MISSING_CHAPTER, PDF, POINTER, Finding, kind_of


_POINTER_FINDING = re.compile(
    r"\\ref_|pointer|symbolic tag|^(?:Symbol|Row selector|Column|Figure reference|Citation key) '[^']*' not found in", re.I
)


def _is_pointer_finding(finding: str) -> bool:
    """A finding of the pointer compiler (`ref_compiler`): it concerns the thesis, whatever file it names. A finding
    that kept its fields says so itself (F3); plain text (after JSON) is recognised by its wording."""
    if (kind := kind_of(finding)) is not None:
        return kind == POINTER
    return bool(_POINTER_FINDING.search(finding.strip()))


_CHAPTER_NAMED = re.compile(r"thesis\.md#ch(\d+)|\bChapter (\d+)\b")


def _is_pdf_failure(finding: str) -> bool:
    """A failure of the PDF build: the task that repairs it passes only when the PDF compiles (G2). Read from the
    finding's kind (F3); by its wording only for plain text, because a reworded message turned a PDF failure into a
    writer's task that passed without compiling (§LVII.10)."""
    if (kind := kind_of(finding)) is not None:
        return kind == PDF
    return any(token in finding.lower() for token in ("pdf", "tectonic", "latex"))


class RecoveryMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _chapter_of_finding(self, finding: str) -> int | None:
        """The chapter a finding is about: its own field, the chapter holding the pointer it starts with, or the
        chapter its text names (`thesis.md#ch2`, `Chapter 2`)."""
        if isinstance(finding, Finding) and finding.chapter is not None:
            return finding.chapter
        if (number := _chapter_of_pointer(self.workspace_dir, finding)) is not None:
            return number
        named = _CHAPTER_NAMED.search(str(finding))
        return int(named.group(1) or named.group(2)) if named else None

    def _route_audit(self, state: _RunState, audit: dict[str, Any], generation: int) -> list[str]:
        """§LX: the findings of a failed defense or PDF build go where every other finding goes. A module's fault fails
        its vertex with the errors in its history, and the re-plan takes it; a chapter's sends that chapter back to its
        writer (`schedule._requeue_stale_chapters`); a missing chapter gets its own task. Only what no chapter holds is
        one task on the whole thesis. Before, the defense and the audit made tasks of their own, their targets guessed
        from the text: 01 of 5.12 gave the whole thesis.md with every finding to one writer call, which was cut off, and
        `Q1_PDF` of 04 aimed at the whole thesis for an error of chapter 2. Returns the ids of the tasks it added."""
        prefix = f"Q{generation}"
        h = self._project_h()
        modules: dict[str, list[str]] = {}
        tests_fail = audit.get("pytest_status") != "PASS" or bool(audit.get("pytest_errors"))
        if tests_fail:
            for err in audit.get("pytest_errors") or [texts.PYTEST_FAILS]:
                # The file the diagnostic names, else the experiment: a derived artifact through its producer.
                for rel in self._workspace_paths_in(err) or [self._entry_file() or ""]:
                    if rel:
                        modules.setdefault(self._repair_target(rel), []).append(err)
        elif not audit.get("csv_columns") and (entry := self._entry_file()):
            modules.setdefault(entry, []).append(texts.RESULTS_TASK)  # results are a defect of the producing code
        handled = {err for errs in modules.values() for err in errs}
        # While the code fails or has written no results, a pointer to results cannot resolve whatever the writer
        # does: such findings wait for green code (U9, 2026-11-15: Q1-Q4 gave the writer `\ref_csv` before results.csv).
        code_red = tests_fail or not audit.get("csv_columns")

        def _waits_for_results(text: str) -> bool:
            return code_red and ("ref_csv" in text or "csv" in text.lower())

        known_files = sorted({f for v in (h.vertices if h else {}) for f in h.files_of(v) if f.endswith(".py")})
        text_findings: list[str] = []
        for issue in audit.get("trigger_issues") or []:
            text = str(issue)
            if text in handled or kind_of(issue) == MISSING_CHAPTER or _waits_for_results(text):
                continue  # a missing chapter is read from the thesis below
            named = [p for p in known_files if re.search(rf"(?<![\w/]){re.escape(Path(p).name)}\b", text)]
            # A finding about a pointer in the thesis names the code file the pointer aims at, but the pointer is the
            # writer's (N bag): on 2026-11-16 "Symbol 'CONFIG' not found in 'config.py'" went to the coder (X6).
            # §XLII.3.6: a finding about code alone ("remove the unused ERROR_COLOR from plots.py") is the module's.
            if named and not _is_pointer_finding(issue) and not _is_pdf_failure(issue):
                modules.setdefault(self._repair_target(named[0]), []).append(text)
            else:
                text_findings.append(issue)
        text_findings += [
            e for e in audit.get("symbolic_errors") or [] if not _waits_for_results(str(e)) and str(e) not in map(str, text_findings)
        ]

        added: list[str] = []
        for module, errs in modules.items():
            task_id = f"{prefix}_{Path(module).stem}"
            self._remember_verdict(h.owner_of(module) if h is not None else None, task_id, errs)
            if self._mark_failed({"failed_file": module, "issues": errs}, {"task_id": task_id, "target_node": module}) is None:
                # Outside H (or no plan to re-plan from): its author gets the errors as a task of its own.
                state.tasks.append({"task_id": task_id, "target_node": module, "assigned_agent": _agent_for_path(module),
                                    "status": "TODO", "description": texts.fix_file_task(module, errs)})
                added.append(task_id)

        missing = [int(n) for n in audit.get("chapters_missing") or []]
        titles = self._planned_chapter_titles()
        for number in missing:
            task_id = f"{prefix}_CH{number}"
            state.tasks.append({
                "task_id": task_id, "target_node": f"{THESIS_FILE}#ch{number}", "assigned_agent": "seed_writer", "status": "TODO",
                "description": templates.titled_chapter_task(number, titles[number]) if number in titles else texts.write_chapter_task(number),
            })
            added.append(task_id)

        placed: set[tuple[int | None, str]] = set()
        whole: list[str] = []
        for finding in text_findings:
            number = self._chapter_of_finding(finding)
            if number is not None and number not in missing and h is not None and f"{THESIS_FILE}#ch{number}" in h.vertices:
                placed.add((number, finding))
            else:
                whole.append(finding)
        self._send_back_chapters(placed, h, any_state=True)
        if whole or not (modules or missing or placed):
            numbered = "\n".join(f"[K{i}] {f}" for i, f in enumerate(whole or [texts.FINAL_GATE_FAILED], 1))
            task_id = f"{prefix}_THESIS"
            state.tasks.append({
                "task_id": task_id, "target_node": THESIS_FILE, "assigned_agent": "seed_writer", "status": "TODO",
                "description": texts.critic_task(numbered),
                **({"compile_pdf": True} if any(_is_pdf_failure(f) for f in whole) else {}),  # passes only when it compiles (G2)
            })
            added.append(task_id)
        write_json_state(self.task_queue_path, state.tasks)
        self.logger.log_event(
            "FINDINGS_ROUTED", generation=generation, modules=sorted(modules), task_ids=added,
            chapters=sorted({f"{THESIS_FILE}#ch{n}" for n, _ in placed}),
        )
        return added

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

        # A redesign that has not got back to verified code: the work is the last state before it that was (§LXXIII.6),
        # its findings read again from the restored workspace, and what the redesign was for is a gap.
        if (restored := self._restore_green_snapshot()) is not None:
            audit = {**self._audit_factual_state({}), "review_blocking": audit.get("review_blocking") or []}
            _add("przywrócenie", texts.restored_before_redesign(restored["file"], restored["unfinished"]))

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
            # The queue keeps every generation's tasks (§LX): a failure its vertex has since got past is no gap.
            vertex = self._task_vertex(task) if isinstance(task, dict) else None
            if isinstance(task, dict) and task.get("status") == "FAILED" and not (h is not None and vertex in h.vertices and h.vertices[vertex].state == "verified"):
                _add("zadanie", f"{task.get('task_id')} ({task.get('status')}): {task.get('description', '')}")
            if isinstance(task, dict) and task.get("harness_bug"):
                bug = task["harness_bug"]
                kind = "naprawa bez postępu" if bug.get("source") == "agent" else "błąd harnessu"
                _add(kind, f"{task.get('task_id')}: {bug.get('reason', '')} Pliki: {bug.get('files_in_error') or bug.get('file')}")

        thesis_md = self.workspace_dir / THESIS_FILE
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

    def _next_generation(self, state: _RunState, report: dict[str, Any]) -> dict[str, Any] | None:
        """A failed defense or PDF build: the factual audit's findings are routed (`_route_audit`); the terminal payload,
        with the gaps listed, when the audit stops changing or the generations are spent.

        `state.seen_audit` holds every audit signature of this run, so an A -> B -> A oscillation is recognised as a
        repeat, not only an immediate A -> A."""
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
        repeated = signature in state.seen_audit
        state.seen_audit.append(signature)
        if (repeated and state.generation >= 3) or state.generation >= 4:
            reason = "AUDYT PLIKOW SIE NIE ZMIENIL PO WIELOKROTNYCH PROBACH." if repeated else "WYCZERPANO CZTERY POKOLENIA NAPRAW."
            # Exhaustion delivers the work with its gaps listed, instead of pausing with no artifact at all.
            self._shout_problem_stop(f"{reason} KONCZE PRACE Z JAWNA LISTA BRAKOW.")
            closing = self._finalize_with_gaps(audit, report)
            return {
                "status": "COMPLETED_WITH_GAPS", "reason": "QUEUE_REBUILD_EXHAUSTED", "audit": audit,
                "gaps": closing["gaps"], "pdf_ok": closing["pdf_ok"],
                **state.outcome(validation_report={**report, "gaps": closing["gaps"]}),
            }
        state.generation += 1
        added = self._route_audit(state, audit, state.generation)
        print(f"  [POKOLENIE NAPRAW {state.generation}/4] uwagi rozesłane; nowe zadania: {', '.join(added) or 'brak'}.", flush=True)
        return None
