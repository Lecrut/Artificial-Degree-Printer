"""Which sections of a chapter sent back hold what made it stale (§LXIII.0).

A chapter sent back by `_requeue_stale_chapters` (a value it cites changed, a pointer broke, LaTeX failed in it) went
back to its first task and was written anew, every section: 03 of 8.12 wrote 3.1 and 3.2 seven times for one TikZ
error, each new text with a new error. Now the harness names the sections it finds the fault in, and the writer
revises only those (an empty list: one answer returning only the sections it changes)."""

from __future__ import annotations

import re

_POINTER = re.compile(r"\\ref_(?:ast|csv|fig|lit)\{[^}]*\}")
_CHAPTER = re.compile(r"^##\s", re.MULTILINE)


def section_texts(markdown: str, chapter: str) -> dict[int, str]:
    """The text of each `### N.k` section of chapter N in thesis.md, up to the next section or chapter heading."""
    found: dict[int, str] = {}
    heads = list(re.finditer(rf"^###\s+{re.escape(chapter)}\.(\d+)\b.*$", markdown, flags=re.MULTILINE))
    for i, m in enumerate(heads):
        end = heads[i + 1].start() if i + 1 < len(heads) else len(markdown)
        next_chapter = _CHAPTER.search(markdown, m.end(), end)
        found[int(m.group(1))] = markdown[m.start() : next_chapter.start() if next_chapter else end]
    return found


def sections_at_fault(markdown: str, chapter: str, count: int, findings: list[str]) -> list[int]:
    """The sections (1..count) of chapter `chapter` the findings point at: a section a finding names in its fields
    (`section`, set from the `%% adk:` marks for LaTeX errors), the section holding a pointer or a passage it quotes."""
    from adk.orchestration.building.builder import sections_named  # builder imports the run mixins

    texts = section_texts(markdown, chapter)
    named: set[int] = set()
    for finding in findings:
        if section := str(getattr(finding, "section", "") or ""):
            named.update(sections_named(section, chapter, count))
        probes = _POINTER.findall(str(finding)) + [p for p in [str(getattr(finding, "passage", "") or "")] if len(p) >= 12]
        named.update(k for k, text in texts.items() for probe in probes if probe in text)
    return sorted(k for k in named if 1 <= k <= count)
