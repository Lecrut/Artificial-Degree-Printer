"""The author's edited LaTeX, read back against the LaTeX they were given (§LXIII).

The export marks every chapter and section with a comment (`%% adk:3`, `%% adk:3.2`, `thesis_layout.SECTION_MARK`).
thesis.md stays the source: an edited section becomes a writer task that carries the author's change into thesis.md;
what changed outside the marks, or a mark the author removed, becomes a note, never a guess."""

from __future__ import annotations

import difflib
import re
import zipfile
from pathlib import Path

from adk.tools.building.thesis_layout import SECTION_MARK

PREAMBLE, BACK_MATTER = "preamble", "back matter"
DIFF_CHARS = 4000  # of one section's diff in a task; a longer change is cut, the writer sees where it goes on
_MARK = re.compile(rf"^{re.escape(SECTION_MARK)}(\d+(?:\.\d+)?)\s*$")
_BACK = re.compile(r"^\\(?:bibliography\b|begin\{thebibliography\}|appendix\b|end\{document\})")


def split_marked(tex: str) -> dict[str, str]:
    """The text of each marked part: `3` (a chapter's heading and opening), `3.2` (a section), the preamble before the
    first mark and the back matter from the bibliography on."""
    parts: dict[str, list[str]] = {PREAMBLE: []}
    key = PREAMBLE
    for line in tex.splitlines():
        stripped = line.strip()
        if m := _MARK.match(stripped):
            key = m.group(1)
            parts.setdefault(key, [])
            continue
        if key != BACK_MATTER and _BACK.match(stripped):
            key = BACK_MATTER
            parts.setdefault(key, [])
        parts[key].append(line)
    return {k: "\n".join(v) for k, v in parts.items()}


def _same(a: str, b: str) -> bool:
    return " ".join(a.split()) == " ".join(b.split())


def _diff(before: str, after: str) -> str:
    lines = difflib.unified_diff(before.splitlines(), after.splitlines(), "wyeksportowany", "autor", lineterm="", n=1)
    text = "\n".join(lines)
    return text if len(text) <= DIFF_CHARS else text[:DIFF_CHARS] + "\n[…]"


def changed_parts(exported: str, imported: str) -> tuple[dict[str, str], list[str]]:
    """({section or chapter: the diff of the author's change}, notes on what cannot be mapped to a part of thesis.md)."""
    before, after = split_marked(exported), split_marked(imported)
    edits: dict[str, str] = {}
    notes: list[str] = []
    for key, text in before.items():
        if key not in after:
            if key not in (PREAMBLE, BACK_MATTER):
                notes.append(f"W wgranym LaTeX-u brak znacznika `{SECTION_MARK}{key}`: autor usunął lub przeniósł tę część.")
            continue
        if _same(text, after[key]):
            continue
        if key in (PREAMBLE, BACK_MATTER):
            notes.append(f"Autor zmienił {'preambułę' if key == PREAMBLE else 'część końcową (bibliografia)'} LaTeX-a:\n{_diff(text, after[key])}")
        else:
            edits[key] = _diff(text, after[key])
    notes += [f"Autor dodał w LaTeX-u część oznaczoną `{SECTION_MARK}{key}`:\n{after[key][:DIFF_CHARS]}" for key in after if key not in before]
    return edits, notes


def read_import(path: Path) -> tuple[str, str | None]:
    """(the TeX of an imported `.tex` or `.zip`, its `references.bib` or None). A zip's TeX is `thesis.tex`, or its
    only `.tex`."""
    if path.suffix.lower() != ".zip":
        return path.read_text(encoding="utf-8", errors="replace"), None
    with zipfile.ZipFile(path) as z:
        names = [n for n in z.namelist() if not n.endswith("/")]
        texs = [n for n in names if n.lower().endswith(".tex")]
        tex = next((n for n in texs if Path(n).name == "thesis.tex"), texs[0] if len(texs) == 1 else None)
        if tex is None:
            raise ValueError(f"w archiwum nie ma thesis.tex ({len(texs)} plików .tex)")
        bib = next((n for n in names if Path(n).name == "references.bib"), None)
        return z.read(tex).decode("utf-8", errors="replace"), z.read(bib).decode("utf-8", errors="replace") if bib else None
