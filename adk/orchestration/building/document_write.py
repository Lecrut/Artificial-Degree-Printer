"""Write gate, the document part: chapter titles numbered by the plan, the writer's and the researchers' sections, and
the abstract. Split from `write_gate.py` (§XLVIII), which keeps the code part and the all-or-nothing rule."""

from __future__ import annotations

import json
import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from adk.core.models import read_json_state
from adk.tools.building import edit_document_section
from adk.tools.building.doc_editor import _extract_canonical_chapter_num, _extract_subsection_nums, split_section_title
from adk.tools.building.thesis_layout import ABSTRACT_FILE, ABSTRACT_KEYS

_NUMBERED = re.compile(
    r"^\s*(?:(?:rozdzia[łl]|chapter|section)\s+(?:\d+|[ivx]+)\b|\d+[.:)]|[ivx]+[.:)](?=\s))\s*[:.\-–—]?\s*", re.IGNORECASE
)
_LATEX_HEADING = re.compile(r"^\s*\\(?:sub)*section\*?\{(.*)\}\s*$")


def _chapters_lost(existing: str, new: str) -> list[int]:
    """Numbers of the `## ` chapters of `existing` that a whole-file rewrite `new` no longer has."""

    def numbers(text: str) -> set[int]:
        return {n for h in re.findall(r"^##\s+([^\n]+)", text, re.MULTILINE) if (n := _extract_canonical_chapter_num(h))}

    return sorted(numbers(existing) - numbers(new))


def _numbered_chapter_title(title: str, chapters: list[Any], literature: bool = False) -> str:
    """`Wnioski` -> `Rozdział 5: Wnioski` for a planned chapter (by its title, or the literature chapter for the
    literature stage); a title that numbers itself keeps its number. A chapter without a number was appended where
    it was written and outside every check of its chapter (the mock of 03, 30.11: the literature chapter came first).
    §XLVII H11: `\\subsection{2.1 …}` as a title became `## \\subsection{…}` and `\\section{\\subsection{…}}` in the PDF;
    `Section III: …` and `IV. …` of a paper were no chapter and were sorted out of place (03, 04 of 30.11)."""
    title = _LATEX_HEADING.sub(r"\1", title)
    if _extract_subsection_nums(title) is not None:
        return title  # `3.2 Formalizm` is a part of chapter 3, placed by the document editor
    bare = _NUMBERED.sub("", title.strip(), count=1)
    if bare != title.strip() and re.match(r"^\s*(?:rozdzia[łl]|chapter)\s+\d+", title, re.IGNORECASE):
        return title
    planned = [c for c in chapters if isinstance(c, dict) and str(c.get("title") or "").strip()]
    match = next((c for c in planned if str(c["title"]).strip().lower() == bare.lower()), None)
    if match is None and literature:
        match = next((c for c in planned if c.get("role") == "literature"), None)
    if match is None:
        number = _extract_canonical_chapter_num(title)
        return f"Rozdział {number}: {bare}" if number and bare != title.strip() else title
    return f"Rozdział {match.get('index') or planned.index(match) + 1}: {match['title']}"


class DocumentWriteMixin:
    """Part of NeuroSymbolicOrchestrator (through WriteGateMixin); relies on the attributes set in its __init__."""

    def _apply_document_output(self, node_path: str, llm_output: dict[str, Any], remember: Callable[[Path], None]) -> bool:
        """Write the document parts of an answer; True when something was written. `remember` keeps the file's
        content before the write, so a rejected answer restores it."""
        materialized_any = False
        doc_target = self.workspace_dir / node_path if node_path.endswith((".md", ".tex")) else (self.workspace_dir / "thesis.md")
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        chapters = blueprint.get("planned_chapters") if isinstance(blueprint, dict) and isinstance(blueprint.get("planned_chapters"), list) else []

        # literature review (researchers); the discoverer extends the background section instead of replacing it
        lit_section = llm_output.get("literature_review_section")
        if isinstance(lit_section, str) and lit_section.strip():
            sec_title, body = split_section_title(str(llm_output.get("section_title") or "Analiza Stanu Wiedzy (SOTA)"), lit_section)
            sec_title = _numbered_chapter_title(sec_title, chapters, literature=True)
            lit_section = body = self._known_citations_only(body)
            if str(llm_output.get("research_stage") or "").strip().lower() == "discoverer" and doc_target.exists():
                m_sec = re.search(
                    rf"^##+\s+{re.escape(sec_title)}\s*$(.*?)(?=^##\s+|\Z)",
                    doc_target.read_text(encoding="utf-8", errors="ignore"),
                    re.MULTILINE | re.DOTALL,
                )
                if m_sec and lit_section.strip() not in m_sec.group(1):
                    body = m_sec.group(1).strip() + "\n\n" + lit_section.strip()
            remember(doc_target)
            edit_document_section(doc_target, sec_title, body)
            materialized_any = True

        # thesis sections (writer): one section, or a list of sections
        sections = llm_output.get("sections") if isinstance(llm_output.get("sections"), list) else []
        # The single-section shape is used only when there is no list (an answer may carry both).
        if not sections and llm_output.get("section_title") and llm_output.get("section_content"):
            sections = [{"section_title": llm_output["section_title"], "section_content": llm_output["section_content"]}]
        for sec in sections:
            if isinstance(sec, dict):
                title = sec.get("section_title") or sec.get("title")
                body = sec.get("section_content") or sec.get("content")
                if title and isinstance(body, str) and body.strip():
                    title, body = split_section_title(str(title), body)
                    title = _numbered_chapter_title(title, chapters)
                    body = self._known_citations_only(body)
                    remember(doc_target)
                    edit_document_section(doc_target, str(title), body)
                    materialized_any = True

        # The abstract and keywords, written with the conclusions (§XLI.5 B4): the publisher printed the thesis
        # statement as the abstract, the same Polish text as the English one, and generic template keywords.
        abstract = llm_output.get("abstract")
        if isinstance(abstract, dict) and any(str(abstract.get(k) or "").strip() for k in ABSTRACT_KEYS):
            kept = {k: abstract[k] for k in ABSTRACT_KEYS if abstract.get(k)}
            (self.workspace_dir / ABSTRACT_FILE).write_text(json.dumps(kept, ensure_ascii=False, indent=2), encoding="utf-8")
            materialized_any = True
        return materialized_any
