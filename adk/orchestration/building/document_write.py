"""Write gate, the document part: chapter titles numbered by the plan, the writer's sections, and
the abstract. Split from `write_gate.py` (§XLVIII), which keeps the code part and the all-or-nothing rule."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from adk.core.workspace_files import THESIS_FILE
from adk.core.models import read_json_state
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import MaterializationError
from adk.tools.building import edit_document_section
from adk.tools.building.doc_editor import _extract_canonical_chapter_num, _extract_subsection_nums, section_span, split_section_title
from adk.tools.building.paragraphs import apply_paragraph_edits, is_paragraph_edit, unmarked
from adk.tools.building.thesis_layout import ABSTRACT_FILE, ABSTRACT_KEYS

_NUMBERED = re.compile(
    r"^\s*(?:(?:rozdzia[łl]|chapter|section)\s+(?:\d+|[ivx]+)\b|\d+[.:)]|[ivx]+[.:)](?=\s))\s*[:.\-–—]?\s*", re.IGNORECASE
)
_LATEX_HEADING = re.compile(r"^\s*\\(?:sub)*section\*?\{(.*)\}\s*$")
_MD_HEADING = re.compile(r"^\s*#+\s*")


def _chapters_lost(existing: str, new: str) -> list[int]:
    """Numbers of the `## ` chapters of `existing` that a whole-file rewrite `new` no longer has."""

    def numbers(text: str) -> set[int]:
        return {n for h in re.findall(r"^##\s+([^\n]+)", text, re.MULTILINE) if (n := _extract_canonical_chapter_num(h))}

    return sorted(numbers(existing) - numbers(new))


def _numbered_chapter_title(title: str, chapters: list[Any]) -> str:
    """`Wnioski` -> `Rozdział 5: Wnioski` for a planned chapter (by its title); a title that numbers itself keeps its number. A chapter without a number was appended where
    it was written and outside every check of its chapter (the mock of 03, 30.11: the literature chapter came first).
    §XLVII H11: `\\subsection{2.1 …}` as a title became `## \\subsection{…}` and `\\section{\\subsection{…}}` in the PDF;
    `Section III: …` and `IV. …` of a paper were no chapter and were sorted out of place (03, 04 of 30.11)."""
    title = _MD_HEADING.sub("", _LATEX_HEADING.sub(r"\1", title))  # `### III. Methodology` became `## ### …` (03 of 1.12)
    if _extract_subsection_nums(title) is not None:
        return title  # `3.2 Formalizm` is a part of chapter 3, placed by the document editor
    bare = _NUMBERED.sub("", title.strip(), count=1)
    if bare != title.strip() and re.match(r"^\s*(?:rozdzia[łl]|chapter)\s+\d+", title, re.IGNORECASE):
        return title
    planned = [c for c in chapters if isinstance(c, dict) and str(c.get("title") or "").strip()]
    match = next((c for c in planned if str(c["title"]).strip().lower() == bare.lower()), None)
    if match is None:
        number = _extract_canonical_chapter_num(title)
        return f"Rozdział {number}: {bare}" if number and bare != title.strip() else title
    return f"Rozdział {match.get('index') or planned.index(match) + 1}: {match['title']}"


def _misplaced_section(title: str, chapters: list[Any]) -> str:
    """Why a writer's section title has no place in the planned thesis (empty: it has one). A title that is neither a
    planned chapter nor a numbered subsection used to be appended as a chapter of its own: 03 of 1.12 grew from 5 to
    15 `## ` chapters (`A. Problem Formulation…`, `## ### III. Methodology`), the PDF failed on
    `\\section{\\subsection{…}}` and the findings named chapters 9, 12 and 15 that no plan had (§LIII)."""
    planned = [c for c in chapters if isinstance(c, dict) and str(c.get("title") or "").strip()]
    if not planned:
        return ""  # nothing to place it against; a plan without chapters is `PLAN_WITHOUT_CHAPTERS`
    sub = _extract_subsection_nums(title)
    number = sub[0] if sub else _extract_canonical_chapter_num(title)
    indices = [int(c.get("index") or i + 1) for i, c in enumerate(planned)]
    if number in indices:
        return ""
    allowed = [f"Rozdział {i}: {c['title']}" for i, c in zip(indices, planned)]
    return texts.section_title_not_planned(title, allowed)


_HEADING_LINE = re.compile(r"^#{2,}\s+.*$", re.MULTILINE)


def apply_text_edits(text: str, edits: list[Any], part: str = "") -> tuple[str, list[str]]:
    """F2 (§LVII.6): `text` with each edit applied in turn, and why any could not be. One problem rejects the whole
    answer, so a partly applied repair is never saved.
    - `{paragraph | after, text}` (§LXX): by the numbers the writer saw in its section (`tools.building.paragraphs`);
    - `{find, replace}`: `find` must occur exactly once, and a heading it holds must stay in `replace` (a lost `## `
      heading merged two chapters). The marks `[¶n]` the writer copied are ignored.
    `part` (`4.1`, or `4`): the edits apply only there, where the task's call works; a pointer quoted alone occurred
    twice in the thesis and failed, though once in its section (01 of 13.12: 76 such rejections)."""
    span = section_span(text, part) if part else None
    start, end = span or (0, len(text))
    section = text[start:end]
    by_number = [(i, e) for i, e in enumerate(edits, 1) if is_paragraph_edit(e)]
    problems: list[str] = []
    if by_number and span is None:
        problems += [texts.paragraph_edit_without_section(i) for i, _ in by_number]
    elif by_number:
        section, problems = apply_paragraph_edits(section, by_number)
    for i, edit in enumerate(edits, 1):
        if is_paragraph_edit(edit):
            continue
        find = unmarked(edit["find"]) if isinstance(edit, dict) and isinstance(edit.get("find"), str) else None
        replace = unmarked(edit["replace"]) if isinstance(edit, dict) and isinstance(edit.get("replace"), str) else None
        if not find or not find.strip() or replace is None:
            problems.append(texts.text_edit_malformed(i))
            continue
        if (count := section.count(find)) != 1:
            problems.append(texts.text_edit_not_unique(i, find, count, span is not None))
            continue
        if lost := [h for h in _HEADING_LINE.findall(find) if h not in replace]:
            problems.append(texts.text_edit_drops_heading(i, lost[0]))
            continue
        section = section.replace(find, replace, 1)
    if span is not None:
        where = f"section {part}" if "." in part else f"chapter {part}"
        problems = [p.replace("in thesis.md", f"in {where}") for p in problems]
    return text[:start] + section + text[end:], problems


class DocumentWriteMixin:
    """Part of NeuroSymbolicOrchestrator (through WriteGateMixin); relies on the attributes set in its __init__."""

    def _apply_document_output(
        self, node_path: str, llm_output: dict[str, Any], remember: Callable[[Path], None], part: str = "",
    ) -> bool:
        """Write the document parts of an answer; True when something was written. `remember` keeps the file's
        content before the write, so a rejected answer restores it. `part`: the chapter or section the call works on."""
        materialized_any = False
        doc_target = self.workspace_dir / node_path if node_path.endswith((".md", ".tex")) else (self.workspace_dir / THESIS_FILE)
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        chapters = blueprint.get("planned_chapters") if isinstance(blueprint, dict) and isinstance(blueprint.get("planned_chapters"), list) else []

        # thesis sections (writer): one section, or a list of sections
        sections = llm_output.get("sections") if isinstance(llm_output.get("sections"), list) else []
        # The single-section shape is used only when there is no list (an answer may carry both).
        if not sections and llm_output.get("section_title") and llm_output.get("section_content"):
            sections = [{"section_title": llm_output["section_title"], "section_content": llm_output["section_content"]}]
        placed: list[tuple[str, str]] = []
        for sec in sections:
            if isinstance(sec, dict):
                title = sec.get("section_title") or sec.get("title")
                body = sec.get("section_content") or sec.get("content")
                if title and isinstance(body, str) and body.strip():
                    title, body = split_section_title(str(title), unmarked(body))
                    placed.append((_numbered_chapter_title(title, chapters), body))
        if misplaced := [p for title, _ in placed if (p := _misplaced_section(title, chapters))]:
            raise MaterializationError(" ".join(misplaced))  # nothing of the answer is written
        for title, body in placed:
            body = self._known_citations_only(body)
            remember(doc_target)
            edit_document_section(doc_target, str(title), body)
            materialized_any = True

        # F2 (§LVII.6): a repair as edits of the passages a finding names; the rest of the text stays as it was, so a
        # repair costs the edited passages, not the section, and adds no new defects to text nobody asked to change.
        edits = llm_output.get("edits")
        if isinstance(edits, list) and edits and node_path.endswith((".md", ".tex")):
            remember(doc_target)
            current = doc_target.read_text(encoding="utf-8") if doc_target.exists() else ""
            known = [
                {**e, **{k: self._known_citations_only(e[k]) for k in ("replace", "text") if isinstance(e.get(k), str)}} if isinstance(e, dict) else e
                for e in edits
            ]
            edited, problems = apply_text_edits(current, known, part)
            if problems:
                raise MaterializationError(texts.text_edits_rejected(problems))  # nothing of the answer is written
            doc_target.write_text(edited, encoding="utf-8")
            materialized_any = True

        # The abstract and keywords, written with the conclusions (§XLI.5 B4): the publisher printed the thesis
        # statement as the abstract, the same Polish text as the English one, and generic template keywords.
        abstract = llm_output.get("abstract")
        if isinstance(abstract, dict) and any(str(abstract.get(k) or "").strip() for k in ABSTRACT_KEYS):
            kept = {k: abstract[k] for k in ABSTRACT_KEYS if abstract.get(k)}
            (self.workspace_dir / ABSTRACT_FILE).write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")
            materialized_any = True
        return materialized_any
