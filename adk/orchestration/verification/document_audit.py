"""Layer 3, the document part of a verification: the pointer compiler and the checks of the text. Split from
`step.py` (§XLVIII); `step.py` decides what is an error. The red team reads the thesis in the review round (§LX)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from adk.orchestration.building.plan_facts import plan_setting
from adk.hypergraph import Hypergraph, save
from adk.core.language import document_language
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import THESIS_FILE
from adk.orchestration.verification.factual_audit import thesis_missing_chapters
from adk.orchestration.verification.thesis_checks import (
    abstract_findings,
    chapter_sections,
    diagram_findings,
    literature_table_findings,
    names_of_code_findings,
    front_matter_findings,
    language_findings,
    spelling_warnings,
    text_problem_findings,
    typed_number_findings,
)
from adk.tools.verification import compile_symbolic_references
from adk.tools.verification.document_chars import control_characters
from adk.tools.verification.findings import MISSING_CHAPTER, Finding
from adk.tools.verification.ref_compiler import TEXT_PROBLEMS

_POINTER = r"(?:\\ref_\w+\{[^}\n]*\}|!\[[^\]\n]*\]\([^)\n]*\))"
_POINTER_AT_START = re.compile(rf"^\s*{_POINTER}")
# The pointer a finding is about, wherever the message names it: „Placeholder in symbolic pointer \ref_csv{…}” and
# „Malformed symbolic tag …: \ref_ast{file}” start with words, and were failed in every chapter, the one holding them
# or not (2026-12-20 own thesis: 93 chapter tasks failed, none passed).
_POINTER_IN = re.compile(_POINTER)
# The documents of the thesis: the workspace of an own thesis holds the author's project, whose notes on the pointer
# syntax (`\ref_ast{file:symbol}` in CODEBASE_MAP.md, audit_repairs.md) failed every chapter (2026-12-20).
_THESIS_DOCUMENTS = (THESIS_FILE, "thesis.tex")


def _chapter_number(target_node: str) -> int | None:
    """The chapter a task writes: `thesis.md#ch3` and its section `thesis.md#ch3.2` are chapter 3."""
    _, _, anchor = target_node.partition("#ch")
    number = anchor.split(".")[0]
    return int(number) if number.isdigit() else None


def _own_chapter(workspace: Path, target_node: str) -> str | None:
    """The text of the chapter a task writes (`thesis.md#chN`), or None for any other task."""
    number = _chapter_number(target_node)
    thesis = workspace / THESIS_FILE
    if number is None or not thesis.is_file():
        return None
    return chapter_sections(thesis.read_text(encoding="utf-8", errors="replace")).get(number, "")


def _chapter_of_pointer(workspace: Path, finding: str) -> int | None:
    """The chapter whose text holds the pointer a finding is about."""
    pointer = _POINTER_IN.search(finding)
    thesis = workspace / THESIS_FILE
    if pointer is None or not thesis.is_file():
        return None
    sections = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace"))
    return next((n for n, text in sorted(sections.items()) if pointer.group(0) in text), None)


_CHAPTER_NAMED = re.compile(r"#ch(\d+)|\b(?:chapter|rozdzia[łl])\s+(\d+)", re.IGNORECASE)


def chapters_of_findings(workspace: Path, findings: list[str]) -> set[int]:
    """The chapters findings are about: the one whose text holds the pointer a finding starts with, or the one a
    finding names (`thesis.md#ch3`, `Chapter 3`). A pointer in no chapter (an answer that was not saved) is none's."""
    out: set[int] = set()
    for finding in findings:
        if _POINTER_AT_START.match(finding):
            number = _chapter_of_pointer(workspace, finding)
            out |= {number} if number is not None else set()
        elif named := _CHAPTER_NAMED.search(finding):
            out.add(int(named.group(1) or named.group(2)))
    return out


def _waits_for(finding: str, pending_files: list[str]) -> bool:
    """A pointer finding a later task may settle: it names a file still to be written, or a setting no code reads
    while some code is still to be written."""
    if "<" in finding or ": no such file. The results are in " in finding:
        return False
    return any(pf in finding for pf in pending_files) or ("no code of the experiment reads" in finding and any(pf.endswith(".py") for pf in pending_files))


def _debt_key(finding: str) -> str:
    return " ".join(str(finding).split())


class DocumentAuditMixin:
    """Part of NeuroSymbolicOrchestrator (through VerificationMixin); relies on the attributes set in its __init__."""

    def _send_back_chapters_with(self, findings: list[str], h: Hypergraph | None) -> None:
        """A pointer that broke in a chapter already verified (written while its file did not exist yet, and excused
        then) sends that chapter back to its writer (`schedule._requeue_stale_chapters`): before, the next chapters
        failed on it and the chapter that held it was never asked (the mock of 02, 30.11)."""
        self._send_back_chapters({(_chapter_of_pointer(self.workspace_dir, f), f) for f in findings}, h)

    def _send_back_chapters(self, placed: set[tuple[int | None, str]], h: Hypergraph | None, any_state: bool = False) -> None:
        """(chapter, finding) pairs: each verified chapter goes back to its writer with its findings; with `any_state`
        (the findings of the defense, §LX) every chapter does, whatever its state."""
        broken: dict[str, list[str]] = {}
        for number, finding in sorted(placed, key=lambda p: (p[0] or 0, p[1])):
            vertex = f"{THESIS_FILE}#ch{number}"
            # `stale` too: new results may have changed its conclusions in the same moment (§LI), and its writer has
            # to hear about both.
            if number is not None and h is not None and vertex in h.vertices and (any_state or h.vertices[vertex].state in ("verified", "stale")):
                broken.setdefault(vertex, []).append(finding)
        for vertex, found in broken.items():
            self._send_chapter_back(vertex, "POINTER_BROKEN", found)

    def _settle_chapter_debt(
        self, task: dict[str, Any], target_node: str, ref_errors: list[str], contract_warnings: list[str], h: Hypergraph | None,
    ) -> list[str]:
        """The chapter's findings this task is judged by. Its own tasks leave the chapter's findings in H (`debt`); an
        author's request is judged only by what it adds, and the findings it inherited stay the chapter's: warnings
        here, and the chapter is not `verified` while they stand (`schedule._on_task_result`)."""
        vertex = h.vertices.get(str(target_node)) if h is not None else None
        if vertex is None or vertex.kind != "chapter":
            return ref_errors
        keyed = {_debt_key(e): e for e in ref_errors}
        if not task.get("by_author"):
            if vertex.debt != list(keyed):
                vertex.debt = list(keyed)
                save(h, self.hypergraph_path)
            return ref_errors
        inherited = [k for k in keyed if k in set(vertex.debt)]
        if inherited != vertex.debt:
            vertex.debt = inherited  # what the request fixed on the way is no longer the chapter's debt
            save(h, self.hypergraph_path)
        if inherited:
            contract_warnings += [keyed[k] for k in inherited]
            self.logger.log_event("AUTHOR_TASK_INHERITED", task_id=task.get("task_id"), node=target_node, findings=len(inherited))
        return [e for k, e in keyed.items() if k not in set(inherited)]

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
        contract_warnings: list[str],
    ) -> tuple[list[str], dict[str, Any]]:
        """The pointer and text findings (`ref_errors`) with the pointer audit of one verification. A pointer of
        another chapter is added to `contract_warnings` (a warning) and sends that chapter back."""
        ref_errors: list[str] = []

        if is_doc_scope:
            if effective_include_docs:
                self._ensure_fresh_results()  # Φ_R: the thesis cites results of the current code, not of an older one
                doc_files = [self.workspace_dir / name for name in _THESIS_DOCUMENTS if (self.workspace_dir / name).is_file()]
                for doc_file in doc_files:
                    # Freshness was settled by the fingerprint just above; a CSV older than some `.py` is not the
                    # writer's to fix (02 of 9.12: V1_3 and V2_3 failed on it while the experiment module was failed).
                    comp = compile_symbolic_references(doc_file, self.workspace_dir, check_freshness=False)
                    if comp["status"] == "FAIL":
                        ref_errors.extend(comp["errors"])
                    # §XXXII P2: a control character (a JSON-eaten backslash) fails the PDF with no line to repair.
                    ref_errors.extend(texts.control_character_in_document(doc_file.name, *c) for c in control_characters(doc_file))
                # A chapter's task answers for the pointers of its chapter: the compiler reads the whole thesis, and a
                # pointer an earlier chapter wrote before its file existed failed every later chapter, whose writer
                # could not remove it (the mock of 02, 30.11: four chapters re-planned three times, run stopped). The
                # others stay warnings; the defense reads the whole thesis.
                if not is_final_gate and (own := _own_chapter(self.workspace_dir, str(target_node))) is not None:
                    elsewhere = [
                        e for e in ref_errors
                        if not e.startswith(TEXT_PROBLEMS) and (p := _POINTER_IN.search(e)) and p.group(0) not in own
                    ]
                    ref_errors = [e for e in ref_errors if e not in elsewhere]
                    contract_warnings += elsewhere
                    # What waits for a later task in the own chapter waits in another one too: chapters 1 and 2 of 01
                    # (10.12) sent each other back eight times for settings the code, not written yet, did not read.
                    pending = self._get_pending_future_files(current_task)
                    self._send_back_chapters_with([e for e in elsewhere if not _waits_for(e, pending)], h)
                # The text problems of the whole document, placed in their chapter and section (§LVI P3/P4): the own
                # chapter's fail this task, another chapter's are warnings and send that chapter back.
                thesis_md = self.workspace_dir / THESIS_FILE
                own_text_problems: list[str] = []
                if thesis_md.is_file() and any(e.startswith(TEXT_PROBLEMS) for e in ref_errors):
                    placed = text_problem_findings(thesis_md.read_text(encoding="utf-8", errors="replace"))
                    ref_errors = [e for e in ref_errors if not e.startswith(TEXT_PROBLEMS)]
                    number = _chapter_number(str(target_node))
                    if is_final_gate or number is None:
                        own_text_problems = [f for found in placed.values() for f in found]
                    else:
                        # A section's task answers for its section: a word of 2.1 failed the tasks of 2.2 and 2.3 (§LXXXVI).
                        _, _, anchor = str(target_node).partition("#ch")
                        own_text_problems = [f for f in placed.get(number, []) if "." not in anchor or f.section == anchor]
                        others = {(n, f) for n, found in placed.items() for f in found if f not in own_text_problems}
                        contract_warnings += [f for _, f in sorted(others)]
                        self._send_back_chapters(others, h)
                pointer_errors = len(ref_errors)  # those may wait for a file a later task writes (filtered below)
                # Not among those: a placed finding names thesis.md, which every later chapter writes (the mock of 02 for
                # §LVI: chapter 2 passed with its own bare `\times`, found only by chapter 3).
                ref_errors.extend(own_text_problems)
                # §XLI.5 B2: a value of the project typed into the text instead of its pointer goes stale on a redesign.
                parameters = str(plan_setting(h, blueprint_now, "parameters"))
                typed, small_numbers = typed_number_findings(self.workspace_dir, str(target_node), is_final_gate, parameters or None)
                ref_errors.extend(typed)
                contract_warnings += small_numbers
                ref_errors.extend(abstract_findings(self.workspace_dir, h, str(target_node), document_language(blueprint_now)))
                ref_errors.extend(diagram_findings(self.workspace_dir, h, str(target_node)))
                ref_errors.extend(literature_table_findings(self.workspace_dir, h, str(target_node)))
                ref_errors.extend(names_of_code_findings(self.workspace_dir, str(target_node), parameters))
                ref_errors.extend(front_matter_findings(self.workspace_dir, str(target_node), is_final_gate))
                ref_errors.extend(language_findings(self.workspace_dir, str(target_node), document_language(blueprint_now), is_final_gate))
                contract_warnings += spelling_warnings(self.workspace_dir, str(target_node), document_language(blueprint_now), is_final_gate)
                # B3: a chapter that passed the cheap checks is compiled on its own; the final gate builds the whole PDF.
                _, _, own_anchor = str(target_node).partition("#ch")
                if not is_final_gate and not ref_errors and own_anchor.isdigit():
                    ref_errors.extend(self._chapter_compile_findings(int(own_anchor)))

                if is_final_gate and getattr(self, "multi_cycle_waves", False):
                    md_thesis = self.workspace_dir / THESIS_FILE
                    t_type_check = str(getattr(self, "planned_thesis_type", "inzynierska") or "inzynierska").strip().lower()
                    if md_thesis.exists() and t_type_check not in ("paper", "article", "scientific_paper"):
                        expected_ch = self._expected_chapters()
                        missing_ch = thesis_missing_chapters(md_thesis.read_text(encoding="utf-8", errors="ignore"), expected_ch)
                        if missing_ch:
                            message = texts.missing_chapters([f"Chapter {i} ({expected_ch[i]})" for i in missing_ch])
                            ref_errors.append(Finding(message, kind=MISSING_CHAPTER, file=THESIS_FILE))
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

                # The pointer compiler's findings are exact and carry their fix hints; a model reading them only reworded
                # them (2026-11-15: `\ref_csv{<file>}`, duplicates in every CRITIC, 26 calls; §LIX: the symbolic auditor).
                pointer_audit = {"status": "FAIL" if ref_errors else "PASS", "issues": list(ref_errors)}
            else:
                pointer_audit = {
                    "status": "PASS",
                    "issues": [],
                    "skipped": "include_docs=False",
                }
        else:
            pointer_audit = {
                "status": "SKIPPED_OUT_OF_EDGE_SCOPE",
                "verdict": "PASS",
                "skipped": "SKIPPED_OUT_OF_EDGE_SCOPE",
                "issues": [],
            }

        return ref_errors, pointer_audit
