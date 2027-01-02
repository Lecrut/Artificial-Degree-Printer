"""Checks of the thesis text by code, for the chapter of a task (§XLI.5): numbers of the project typed instead of
pointed at (B2), and the abstract the writer of the conclusions returns (B4)."""

from __future__ import annotations

import re
from pathlib import Path

from adk.core.workspace_files import THESIS_FILE, read_json_or
from adk.hypergraph import Hypergraph
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import GAPS_SECTION_TITLE
from adk.orchestration.verification.factual_audit import _chapter_number
from adk.tools.building import diagram
from adk.tools.building.literature_engine import load_papers
from adk.tools.building.thesis_layout import ABSTRACT_FILE, FRONT_MATTER
from adk.tools.verification.findings import TEXT, Finding
from adk.tools.verification.language_check import is_in_language, misspelled_words, passages_in_other_language, prose_of, words_of_other_language
from adk.tools.verification.labels import labels_in
from adk.tools.verification.literal_numbers import literature_numbers_without_pointer, project_values, typed_project_numbers
from adk.tools.verification.ref_compiler import (
    DOUBLED_BACKSLASH,
    DOUBLED_BACKSLASH_FIX,
    ESCAPED_NEWLINE,
    ESCAPED_NEWLINE_FIX,
    FOREIGN_SCRIPT,
    FOREIGN_SCRIPT_FIX,
    MATH_OUTSIDE_MATH,
    MATH_OUTSIDE_MATH_FIX,
    bare_math_commands,
    doubled_backslashes,
    escaped_newlines,
    foreign_words,
)

_CHAPTER_HEADING = re.compile(r"^##\s+(.+?)\s*$", re.MULTILINE)


def chapter_sections(thesis_text: str) -> dict[int, str]:
    """Chapter number -> its text (from its `## ` heading to the next one). A heading without a number is the chapter
    of its place (the k-th heading is chapter k, as for the PDF): `## Wnioski` was outside every check of its
    chapter (the mock of 03, 30.11). The harness's own gaps section is no chapter."""
    heads = list(_CHAPTER_HEADING.finditer(thesis_text))
    sections: dict[int, str] = {}
    for i, m in enumerate(heads):
        number = None if m.group(1).strip() == GAPS_SECTION_TITLE else _chapter_number(m.group(1)) or i + 1
        if number is not None and number not in sections:
            sections[number] = thesis_text[m.end(): heads[i + 1].start() if i + 1 < len(heads) else len(thesis_text)]
    return sections


_SECTION_HEADING = re.compile(r"^###\s+(\d+\.\d+)\b", re.MULTILINE)


# Words of a section the writer is asked for (`seed_writer.md`, §LV.5), shown to the thesis reviewer beside the count.
SECTION_WORDS = {"paper": (400, 600)}
THESIS_SECTION_WORDS = (800, 1100)


def section_words(chapters: dict[int, str]) -> dict[str, int]:
    """Section number (`N.k`) -> words of its text, for every numbered section of the chapters."""
    counted: dict[str, int] = {}
    for chapter in chapters.values():
        heads = list(_SECTION_HEADING.finditer(chapter))
        for i, m in enumerate(heads):
            end = heads[i + 1].start() if i + 1 < len(heads) else len(chapter)
            line_end = chapter.find("\n", m.end())
            counted[m.group(1)] = len(chapter[line_end if 0 <= line_end < end else end: end].split())  # the title is not text
    return counted


def text_problem_findings(thesis_text: str) -> dict[int, list[Finding]]:
    """The whole-document text problems (`ref_compiler.TEXT_PROBLEMS`) placed: chapter -> findings naming the section
    and the passage. Found over the whole thesis, a bare `\\times` of chapter 4 failed chapter 5 three times, and its
    writer, told no place, rewrote the wrong sections (02 of 4.12, §LVI P3/P4)."""
    found: dict[int, list[Finding]] = {}
    for number, chapter in sorted(chapter_sections(thesis_text).items()):
        heads = [(m.start(), m.group(1)) for m in _SECTION_HEADING.finditer(chapter)]
        hits: dict[tuple[str, str], list[tuple[int, str]]] = {}
        for problem, located in (
            (DOUBLED_BACKSLASH, doubled_backslashes(chapter)),
            (MATH_OUTSIDE_MATH, bare_math_commands(chapter)),
            (ESCAPED_NEWLINE, escaped_newlines(chapter)),
            (FOREIGN_SCRIPT, foreign_words(chapter)),
        ):
            for offset, command in located:
                section = next((s for start, s in reversed(heads) if start <= offset), "")
                hits.setdefault((section, problem), []).append((offset, command))
        for (section, problem), located in hits.items():
            offset = located[0][0]
            line_start = chapter.rfind("\n", 0, offset) + 1
            line_end = chapter.find("\n", offset)
            passage = chapter[max(line_start, offset - 80): min(line_end if line_end >= 0 else len(chapter), offset + 60)]
            fix = {
                DOUBLED_BACKSLASH: DOUBLED_BACKSLASH_FIX, MATH_OUTSIDE_MATH: MATH_OUTSIDE_MATH_FIX, FOREIGN_SCRIPT: FOREIGN_SCRIPT_FIX,
            }.get(problem, ESCAPED_NEWLINE_FIX)
            commands = sorted({c for _, c in located})
            message = texts.text_problem_in_section(number, section, problem, commands, passage.strip(), fix)
            found.setdefault(number, []).append(Finding(message, kind=TEXT, file=THESIS_FILE, chapter=number, section=section, passage=passage.strip()))
    return found


def typed_number_findings(
    workspace: Path, target_node: str, whole_thesis: bool = False, parameters: str | None = None,
) -> tuple[list[str], list[str]]:
    """(findings, warnings) for the chapter of `target_node` (`thesis.md#chN`), or for every chapter at the final gate;
    the values are those of the research parameters module (`parameters`) and of the results. Small whole numbers are
    warnings (`literal_numbers.SMALL_WHOLE`, §LXVII.3)."""
    thesis = workspace / THESIS_FILE
    if not thesis.is_file():
        return [], []
    sections = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace"))
    _, _, anchor = target_node.partition("#ch")
    wanted = sorted(sections) if whole_thesis else [int(anchor)] if anchor.isdigit() else []
    values = project_values(workspace, parameters) if wanted else {}
    found: list[str] = []
    warnings: list[str] = []
    for number in [n for n in wanted if n in sections]:
        small_typed: list[str] = []
        small_cited: list[str] = []
        if typed := typed_project_numbers(sections[number], values, with_sentences=True, small=small_typed):
            found.append(texts.typed_project_numbers(number, typed))
        if cited := literature_numbers_without_pointer(sections[number], small=small_cited):
            found.append(texts.literature_numbers_without_pointer(number, cited))
        if small_typed:
            warnings.append(texts.typed_project_numbers(number, small_typed))
        if small_cited:
            warnings.append(texts.literature_numbers_without_pointer(number, small_cited))
    return found, warnings


def front_matter_findings(workspace: Path, target_node: str, whole_thesis: bool = False) -> list[str]:
    """LaTeX that belongs to the template typed into a chapter (§XLII.3.4: 02 of 28.11 pasted `\\begin{abstract}` and
    `\\begin{otherlanguage}{english}` into the thesis; the PDF failed three times and ended the run)."""
    thesis = workspace / THESIS_FILE
    if not thesis.is_file():
        return []
    sections = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace"))
    _, _, anchor = target_node.partition("#ch")
    wanted = sorted(sections) if whole_thesis else [int(anchor)] if anchor.isdigit() else []
    found: list[str] = []
    for number in wanted:
        hits = sorted(set(FRONT_MATTER.findall(sections.get(number, ""))))
        if hits:
            found.append(texts.front_matter_in_chapter(number, hits))
    return found


def diagram_findings(workspace: Path, h: Hypergraph | None, target_node: str) -> list[str]:
    """Every diagram of the chapter can be drawn clearly (`tools/building/diagram`), and the method chapter has one of
    the method that its text refers to (§L: no thesis of 30.11 kept one; the writers of 01 and 03 never drew one)."""
    edge = h.edges.get(f"N:{target_node}") if h is not None else None
    _, _, anchor = target_node.partition("#ch")
    thesis = workspace / THESIS_FILE
    if edge is None or not anchor.isdigit() or not thesis.is_file():
        return []
    text = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace")).get(int(anchor), "")
    diagrams = list(diagram.FENCE.finditer(text))
    unclear = [
        texts.diagram_unclear(target_node, m.group("label"), found) for m in diagrams if (found := diagram.problems_of(m.group("source")))
    ]
    if edge.spec.get("role") == "method" and not any(f"\\ref{{{m.group('label')}}}" in text for m in diagrams):
        return [texts.diagram_missing(target_node)] + unclear
    return unclear


def language_findings(workspace: Path, target_node: str, language: str, whole_thesis: bool = False) -> list[str]:
    """Clauses and single words of the other language in the prose of the chapter (19.12: English words and whole clauses
    in a Polish thesis); found by `language_check`, the writer rewrites them in the language of the document."""
    thesis = workspace / THESIS_FILE
    if not thesis.is_file():
        return []
    text = thesis.read_text(encoding="utf-8", errors="replace")
    sections = chapter_sections(text)
    _, _, anchor = target_node.partition("#ch")
    wanted = sorted(sections) if whole_thesis else [int(anchor)] if anchor.isdigit() else []
    found: list[str] = []
    for number in (n for n in wanted if n in sections):
        passages = passages_in_other_language(sections[number], language)
        if passages:
            found.append(texts.language_mixed(number, language, passages))
        told = " ".join(passages).split()
        if words := [w for w in words_of_other_language(sections[number], language, text) if w not in told]:
            found.append(texts.foreign_words_in_chapter(number, language, words))
    return found


def names_of_code_findings(workspace: Path, target_node: str, parameters: str) -> list[str]:
    """Methods and metrics the prose of a chapter calls by their identifiers though the plan gives them words (§LXXXI)."""
    thesis, module = workspace / THESIS_FILE, workspace / parameters
    _, _, anchor = target_node.partition("#ch")
    if not anchor.isdigit() or not thesis.is_file() or not parameters or not module.is_file():
        return []
    text = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace")).get(int(anchor), "")
    prose = " ".join(prose_of(text.replace("\\_", "_")))
    used = {k: v for k, v in labels_in(module.read_text(encoding="utf-8", errors="replace")).items() if "_" in k and re.search(rf"\b{re.escape(k)}\b", prose)}
    return [texts.names_of_code(int(anchor), used)] if used else []


def literature_table_findings(workspace: Path, h: Hypergraph | None, target_node: str) -> list[str]:
    """The literature chapter sets the papers' measured results side by side in a table, once their tables were read
    (§LXXIX: the theses only talked about the papers, though the numbers were there to compare)."""
    edge = h.edges.get(f"N:{target_node}") if h is not None else None
    _, _, anchor = target_node.partition("#ch")
    thesis = workspace / THESIS_FILE
    if edge is None or edge.spec.get("role") != "literature" or not anchor.isdigit() or not thesis.is_file():
        return []
    if not any(p.get("tables") for p in load_papers(workspace)):
        return []
    text = chapter_sections(thesis.read_text(encoding="utf-8", errors="replace")).get(int(anchor), "")
    if any("\\ref_lit{" in line for line in text.splitlines() if line.lstrip().startswith("|")):
        return []
    return [texts.literature_table_missing(target_node)]


def spelling_warnings(workspace: Path, target_node: str, language: str, whole_thesis: bool = False) -> list[str]:
    """Words of the chapter the dictionary does not know: a warning in the report, never a repair (a term of the project
    the dictionary lacks must not cost the writer a round). A word the thesis uses often is a term, not a slip."""
    thesis = workspace / THESIS_FILE
    if not thesis.is_file():
        return []
    text = thesis.read_text(encoding="utf-8", errors="replace")
    sections = chapter_sections(text)
    _, _, anchor = target_node.partition("#ch")
    wanted = sorted(sections) if whole_thesis else [int(anchor)] if anchor.isdigit() else []
    return [
        texts.misspelled(number, words)
        for number in wanted
        if number in sections and (words := misspelled_words(sections[number], language, text))
    ]


def abstract_findings(workspace: Path, h: Hypergraph | None, target_node: str, language: str = "pl") -> list[str]:
    """The conclusions chapter's task is done with the abstract and the keywords (B4): in both languages for a Polish
    document, in English alone for an English one; the English abstract is English (19.12: it came back in Polish)."""
    edge = h.edges.get(f"N:{target_node}") if h is not None else None
    if edge is None or edge.spec.get("role") != "conclusions":
        return []
    data = read_json_or(workspace / ABSTRACT_FILE, {})
    data = data if isinstance(data, dict) else {}
    required = ("en", "keywords_en") if language == "en" else ("pl", "en", "keywords_pl", "keywords_en")
    if missing := [k for k in required if not data.get(k)]:
        return [texts.abstract_missing(target_node, missing, language)]
    return [  # each abstract is in its own language, in both directions
        texts.abstract_language(target_node, field)
        for field in ("pl", "en")
        if data.get(field) and not is_in_language(str(data[field]), field)
    ]
