"""A thesis with a chapter that does not compile still gets its PDF (§LXX). 01 of 12.12 and 13.12 had none: one
unverified chapter held a bare `\\varepsilon` in a heading and an unclosed `\\(`, the thesis template failed on the first,
and the harness switched to the IEEE paper template without a word, which failed too (39 subsections of one section,
`Counter too large`). Now the chapter holding the first error keeps its heading and loses its text to a note naming the
line, and the thesis is built again, until it compiles or the error is outside every chapter. The template stays."""

from __future__ import annotations

import re
from collections.abc import Callable
from pathlib import Path
from typing import Any

from adk.tools.building.thesis_layout import SECTION_MARK

_CHAPTER_MARK = re.compile(rf"^{re.escape(SECTION_MARK)}(\d+)$", re.MULTILINE)
_HEADING = re.compile(r"^\\(chapter|section)\*?\{(.*)\}\s*$")
_BACK_MATTER = re.compile(r"^\\(?:bibliographystyle|bibliography|printbibliography|appendix|end\{document\})", re.MULTILINE)
_UNSAFE = re.compile(r"[\\$^_{}&%#~]")
NOTE = (
    "\\textit{Tekst tego rozdziału nie został złożony: zawiera błąd LaTeX (wiersz {line} pliku źródłowego). "
    "Rozdział jest na liście braków realizacji.}"
)


def first_error(log: str, tex_name: str) -> tuple[int, str] | None:
    """(line, message) of the first error the engine reports in `tex_name`. Its warnings have the same form (27.12: an
    `Overfull \\hbox` of 0.3 pt took a sound chapter out of the PDF)."""
    m = re.search(rf"^(?!warning:)[^\n]*?{re.escape(tex_name)}:(\d+):\s*([^\n]*)", log, re.MULTILINE)
    return (int(m.group(1)), m.group(2).strip()) if m else None


def without_chapter_at(tex: str, line: int) -> tuple[int, str] | None:
    """(chapter number, `tex` with that chapter's text replaced by a note) for the chapter holding `line`; None when
    the line is outside every chapter (preamble, front or back matter)."""
    offset = sum(len(row) + 1 for row in tex.split("\n")[: max(line - 1, 0)])
    marks = list(_CHAPTER_MARK.finditer(tex))
    mark = next((m for m in reversed(marks) if m.start() <= offset), None)
    if mark is None:
        return None
    later = [m.start() for m in marks if m.start() > mark.start()]
    back = _BACK_MATTER.search(tex, mark.end())
    end = min([*later, *([back.start()] if back else []), len(tex)])
    if offset >= end:
        return None
    heading_line = tex[mark.end() :].lstrip("\n").split("\n", 1)[0]
    heading = _HEADING.match(heading_line)
    command, title = (heading.group(1), _UNSAFE.sub("", heading.group(2))) if heading else ("chapter", "")
    replaced = f"{mark.group(0)}\n\\{command}{{{title or 'Rozdział ' + mark.group(1)}}}\n{NOTE.replace('{line}', str(line))}\n\n"
    return int(mark.group(1)), tex[: mark.start()] + replaced + tex[end:]


def compile_without_broken_chapters(
    tex_path: Path, pdf_path: Path, compile_pdf: Callable[..., bool], read_log: Callable[[], str],
) -> tuple[bool, list[dict[str, Any]]]:
    """Build `tex_path` again with each chapter holding the first error replaced by a note, one at a time. (whether
    the PDF compiled, the chapters left out: number, line, error)."""
    excluded: list[dict[str, Any]] = []
    while True:
        error = first_error(read_log(), tex_path.name)
        if error is None:
            return False, excluded
        cut = without_chapter_at(tex_path.read_text(encoding="utf-8"), error[0])
        if cut is None or any(e["chapter"] == cut[0] for e in excluded):
            return False, excluded
        excluded.append({"chapter": cut[0], "line": error[0], "error": error[1][:300]})
        tex_path.write_text(cut[1], encoding="utf-8")
        if compile_pdf(tex_path, output_pdf=pdf_path) and pdf_path.exists() and pdf_path.read_bytes()[:5] == b"%PDF-":
            return True, excluded
