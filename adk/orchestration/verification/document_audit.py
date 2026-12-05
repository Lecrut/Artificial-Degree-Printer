"""Layer 3, the document part of a verification: the pointer compiler, the checks of the text, and at the defense
the symbolic auditor and the red team. Split from `step.py` (§XLVIII); `step.py` decides what is an error."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from adk.hypergraph import Hypergraph
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import THESIS_FILE
from adk.orchestration.verification.factual_audit import thesis_missing_chapters
from adk.orchestration.verification.thesis_checks import (
    abstract_findings,
    chapter_sections,
    diagram_findings,
    front_matter_findings,
    text_problem_findings,
    typed_number_findings,
)
from adk.tools.building.literature_engine import current_year, planner_view
from adk.tools.verification import compile_symbolic_references
from adk.tools.verification.document_chars import control_characters
from adk.tools.verification.findings import MISSING_CHAPTER, Finding
from adk.tools.verification.ref_compiler import TEXT_PROBLEMS

_POINTER_AT_START = re.compile(r"^\s*(?:\\ref_\w+\{[^}\n]*\}|!\[[^\]\n]*\]\([^)\n]*\))")


def _own_chapter(workspace: Path, target_node: str) -> str | None:
    """The text of the chapter a task writes (`thesis.md#chN`), or None for any other task."""
    _, _, anchor = target_node.partition("#ch")
    thesis = workspace / "thesis.md"
    if not anchor.isdigit() or not thesis.is_file():
        return None
    return chapter_sections(thesis.read_text(encoding="utf-8", errors="replace")).get(int(anchor), "")


def _chapter_of_pointer(workspace: Path, finding: str) -> int | None:
    """The chapter whose text holds the pointer a finding starts with."""
    pointer = _POINTER_AT_START.match(finding)
    thesis = workspace / "thesis.md"
    if pointer is None or not thesis.is_file():
        return None
    sections = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace"))
    return next((n for n, text in sorted(sections.items()) if pointer.group(0) in text), None)


class DocumentAuditMixin:
    """Part of NeuroSymbolicOrchestrator (through VerificationMixin); relies on the attributes set in its __init__."""

    def _send_back_chapters_with(self, findings: list[str], h: Hypergraph | None) -> None:
        """A pointer that broke in a chapter already verified (written while its file did not exist yet, and excused
        then) sends that chapter back to its writer (`schedule._requeue_stale_chapters`): before, the next chapters
        failed on it and the chapter that held it was never asked (the mock of 02, 30.11)."""
        self._send_back_chapters({(_chapter_of_pointer(self.workspace_dir, f), f) for f in findings}, h)

    def _send_back_chapters(self, placed: set[tuple[int | None, str]], h: Hypergraph | None) -> None:
        """(chapter, finding) pairs: each verified chapter goes back to its writer with its findings."""
        broken: dict[str, list[str]] = {}
        for number, finding in sorted(placed, key=lambda p: (p[0] or 0, p[1])):
            vertex = f"{THESIS_FILE}#ch{number}"
            # `stale` too: new results may have changed its conclusions in the same moment (§LI), and its writer has
            # to hear about both.
            if number is not None and h is not None and vertex in h.vertices and h.vertices[vertex].state in ("verified", "stale"):
                broken.setdefault(vertex, []).append(finding)
        for vertex, found in broken.items():
            self.__dict__.setdefault("_pointers_broken", {})[vertex] = found
            self._set_vertex_state(vertex, "stale", by="POINTER_BROKEN", findings=found[:3])

    def _audit_documents(
        self,
        current_task: dict[str, Any],
        target_node: str,
        *,
        is_doc_scope: bool,
        is_final_gate: bool,
        effective_include_docs: bool,
        h: Hypergraph | None,
        blueprint_now: Any,
        snapshot: dict[str, Any],
        code_audit: dict[str, Any],
        declared_metrics: list[str],
        metric_findings: list[str],
        contract_warnings: list[str],
    ) -> tuple[list[str], dict[str, Any], dict[str, Any]]:
        """The pointer and text findings (`ref_errors`) with the symbolic and red-team audits of one verification.
        A pointer of another chapter is added to `contract_warnings` (a warning) and sends that chapter back."""
        ref_errors: list[str] = []
        symbolic_reports: dict[str, Any] = {}
        compiled_docs: dict[str, str] = {}

        if is_doc_scope:
            if effective_include_docs:
                self._ensure_fresh_results()  # Φ_R: the thesis cites results of the current code, not of an older one
                doc_files = list(self.workspace_dir.glob("*.md")) + list(self.workspace_dir.glob("*.tex"))
                for doc_file in doc_files:
                    if ".compiled." in doc_file.name:
                        continue
                    comp = compile_symbolic_references(doc_file, self.workspace_dir)
                    symbolic_reports[doc_file.name] = {
                        "status": comp["status"],
                        "errors": comp["errors"],
                        "resolved_references": comp["resolved_references"],
                        "stale_csv_files": comp["stale_csv_files"],
                    }
                    compiled_docs[doc_file.name] = comp["compiled_text"]
                    if comp["status"] == "FAIL":
                        ref_errors.extend(comp["errors"])
                    # §XXXII P2: a control character (a JSON-eaten backslash) fails the PDF with no line to repair.
                    ref_errors.extend(texts.control_character_in_document(doc_file.name, *c) for c in control_characters(doc_file))
                # A chapter's task answers for the pointers of its chapter: the compiler reads the whole thesis, and a
                # pointer an earlier chapter wrote before its file existed failed every later chapter, whose writer
                # could not remove it (the mock of 02, 30.11: four chapters re-planned three times, run stopped). The
                # others stay warnings; the defense reads the whole thesis.
                if not is_final_gate and (own := _own_chapter(self.workspace_dir, str(target_node))) is not None:
                    elsewhere = [e for e in ref_errors if (p := _POINTER_AT_START.match(e)) and p.group(0) not in own]
                    ref_errors = [e for e in ref_errors if e not in elsewhere]
                    contract_warnings += elsewhere
                    self._send_back_chapters_with(elsewhere, h)
                # The text problems of the whole document, placed in their chapter and section (§LVI P3/P4): the own
                # chapter's fail this task, another chapter's are warnings and send that chapter back.
                thesis_md = self.workspace_dir / THESIS_FILE
                own_text_problems: list[str] = []
                if thesis_md.is_file() and any(e.startswith(TEXT_PROBLEMS) for e in ref_errors):
                    placed = text_problem_findings(thesis_md.read_text(encoding="utf-8", errors="replace"))
                    ref_errors = [e for e in ref_errors if not e.startswith(TEXT_PROBLEMS)]
                    _, _, anchor = str(target_node).partition("#ch")
                    if is_final_gate or not anchor.isdigit():
                        own_text_problems = [f for found in placed.values() for f in found]
                    else:
                        own_text_problems = placed.get(int(anchor), [])
                        others = {(n, f) for n, found in placed.items() if n != int(anchor) for f in found}
                        contract_warnings += [f for _, f in sorted(others)]
                        self._send_back_chapters(others, h)
                pointer_errors = len(ref_errors)  # those may wait for a file a later task writes (filtered below)
                # Not among those: a placed finding names thesis.md, which every later chapter writes (the mock of 02 for
                # §LVI: chapter 2 passed with its own bare `\times`, found only by chapter 3).
                ref_errors.extend(own_text_problems)
                # §XLI.5 B2: a value of the project typed into the text instead of its pointer goes stale on a redesign.
                parameters = str(blueprint_now.get("parameters") or "") if isinstance(blueprint_now, dict) else ""
                ref_errors.extend(typed_number_findings(self.workspace_dir, str(target_node), is_final_gate, parameters or None))
                ref_errors.extend(abstract_findings(self.workspace_dir, h, str(target_node)))
                ref_errors.extend(diagram_findings(self.workspace_dir, h, str(target_node)))
                ref_errors.extend(front_matter_findings(self.workspace_dir, str(target_node), is_final_gate))

                if is_final_gate and getattr(self, "multi_cycle_waves", False):
                    md_thesis = self.workspace_dir / "thesis.md"
                    t_type_check = str(getattr(self, "planned_thesis_type", "inzynierska") or "inzynierska").strip().lower()
                    if md_thesis.exists() and t_type_check not in ("paper", "article", "scientific_paper"):
                        expected_ch = self._expected_chapters()
                        missing_ch = thesis_missing_chapters(md_thesis.read_text(encoding="utf-8", errors="ignore"), expected_ch)
                        if missing_ch:
                            message = texts.missing_chapters([f"Chapter {i} ({expected_ch[i]})" for i in missing_ch])
                            ref_errors.append(Finding(message, kind=MISSING_CHAPTER, file="thesis.md"))
                if not is_final_gate:
                    pending_files = self._get_pending_future_files(current_task)
                    # Placeholders (`<file>:<method>`) and wrong CSV file names (`...: no such file. The results are in
                    # results.csv`) never become valid later; fail them in the chapter that wrote them (§XXVII: 02 T1).
                    # Only the pointer compiler's findings can wait for a file a later task writes: a finding about the
                    # chapter itself names thesis.md, which every later chapter task targets, and was dropped (the mock
                    # of 03, 30.11: TYPED_PROJECT_NUMBER and FRONT_MATTER_IN_CHAPTER reached only the defense).
                    ref_errors = [
                        err for i, err in enumerate(ref_errors)
                        if not (
                            i < pointer_errors
                            and "<" not in err
                            and ": no such file. The results are in " not in err
                            and any(pf in err for pf in pending_files)
                        )
                    ]

                if is_final_gate:
                    symbolic_audit = self._call_agent(
                        self.agents_dir / "verification" / "symbolic_auditor.md",
                        {
                            "issues": ref_errors,
                            "symbolic_reports": symbolic_reports,
                            "csv_files": snapshot["csv_files"],
                            "bib_files": snapshot["bib_files"],
                        },
                        model_tier="SML",
                        provider=self.provider,
                    )["output"]
                else:
                    # The pointer compiler's findings are exact and carry their fix hints; a small model reading
                    # them only reworded them (2026-11-15: `\ref_csv{<file>}`, duplicates in every CRITIC, 26 calls).
                    symbolic_audit = {"status": "FAIL" if ref_errors else "PASS", "issues": list(ref_errors), "skipped": "deterministic_only"}
            else:
                symbolic_audit = {
                    "status": "PASS",
                    "issues": [],
                    "skipped": "include_docs=False",
                }

            if not is_final_gate:
                redteam_audit = {
                    "status": "SKIPPED_INTERMEDIATE_TASK",
                    "verdict": "PASS",
                    "gate_3_approved": False,
                    "issues": [],
                }
            elif ref_errors:
                # The defense fails on the harness's own findings, and the red team is heard only after a defense that
                # passes: 03 of 1.12 called it 15 times at ~120k tokens (31% of the run's model time) while one typed
                # number failed every defense (§LIII S9). It reads the thesis once that thesis can be defended.
                redteam_audit = {"status": "SKIPPED_DEFENSE_FAILS", "skipped": "defense_fails", "verdict": "PASS", "gate_3_approved": False, "issues": []}
            else:
                papers = self._literature_cards() if hasattr(self, "_literature_cards") else []
                redteam_audit = self._call_agent(
                    self.agents_dir / "verification" / "redteam_critic_guard.md",
                    {
                        "current_year": current_year(),
                        "issues": code_audit.get("issues", []) + symbolic_audit.get("issues", []),
                        "code_audit": code_audit,
                        "symbolic_audit": symbolic_audit,
                        "code_files": snapshot["code_files"],
                        "csv_files": snapshot["csv_files"],
                        "bib_files": snapshot["bib_files"],
                        **({"literature": planner_view(papers)} if papers else {}),
                        "compiled_docs": compiled_docs,
                        # The pre-registration: what the plan said it would measure, and what was measured.
                        "declared_metrics": declared_metrics,
                        "metric_registration_findings": metric_findings,
                    },
                    model_tier="SML",
                    provider=self.provider,
                )["output"]
        else:
            symbolic_audit = {
                "status": "SKIPPED_OUT_OF_EDGE_SCOPE",
                "verdict": "PASS",
                "skipped": "SKIPPED_OUT_OF_EDGE_SCOPE",
                "issues": [],
            }
            redteam_audit = {
                "status": "SKIPPED_OUT_OF_EDGE_SCOPE",
                "verdict": "PASS",
                "skipped": "SKIPPED_OUT_OF_EDGE_SCOPE",
                "issues": [],
            }

        return ref_errors, symbolic_audit, redteam_audit
