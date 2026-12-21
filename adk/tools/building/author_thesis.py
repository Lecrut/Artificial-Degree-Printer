"""The author's own, unfinished thesis in LaTeX (§LXXVIII): the run continues it instead of writing a new one.

A `.tex` file with `\\begin{document}` and chapters or sections is a thesis (its `\\input`s are joined); the one the author
chose in the viewer is theirs (a project can hold others: a run's output, a twin project's documentation). It becomes the
workspace's `thesis.md`, the file every writer, critic and verification already works on: `\\chapter` -> `## Rozdział N:`,
`\\section` -> `### N.M`; the text is kept as the author wrote it (thesis.md carries LaTeX: math, `\\cite`, `\\ref`,
environments). Code only cuts the file into parts; what is missing, and what to improve, is for the planner and the
critics to say."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

_INPUT = re.compile(r"\\(?:input|include)\{([^}]+)\}")
_HEADING = re.compile(r"\\(chapter|section|subsection)\*?\{((?:[^{}]|\{[^{}]*\})*)\}")
_DROP = re.compile(
    r"\\(?:maketitle|tableofcontents|listoffigures|listoftables|bibliography\{[^}]*\}|bibliographystyle\{[^}]*\}|printbibliography|appendix"
    r"|newpage|clearpage|cleardoublepage|end\{document\})[^\n]*"
)
_ABSTRACT = re.compile(r"\\begin\{abstract\}.*?\\end\{abstract\}", re.DOTALL)
_POLISH = re.compile("[ąćęłńóśźżĄĆĘŁŃÓŚŹŻ]")
MIN_WORDS = 3  # of a section's text for it to count as written (a heading with a line under it is a stub)
PL_LETTERS = 20  # Polish letters that make the thesis Polish
MAX_CANDIDATES = 10  # theses offered to the author to choose from


def _join_inputs(path: Path, seen: set[Path] | None = None) -> tuple[str, list[Path]]:
    """The file's text with `\\input{x}` / `\\include{x}` replaced by the text of `x.tex` next to it, and the files read."""
    seen = seen or set()
    seen.add(path.resolve())
    text = path.read_text(encoding="utf-8", errors="replace")
    used = [path]

    def repl(m: re.Match[str]) -> str:
        name = m.group(1).strip()
        part = path.parent / (name if name.endswith(".tex") else name + ".tex")
        if not part.is_file() or part.resolve() in seen:
            return ""
        inner, files = _join_inputs(part, seen)
        used.extend(files)
        return inner

    return _INPUT.sub(repl, text), used


def find_thesis(project: Path, rels: list[str]) -> tuple[str, list[str]] | None:
    """(the thesis's LaTeX with its inputs joined, the files it is made of), or None. The thesis is the `.tex` among
    `rels` that has `\\begin{document}` and the most headings; a project without one has no thesis."""
    best: tuple[int, str, list[Path]] | None = None
    for rel in rels:
        if not rel.lower().endswith(".tex") or not (project / rel).is_file():
            continue
        text, used = _join_inputs(project / rel)
        if "\\begin{document}" not in text:
            continue
        headings = len(_HEADING.findall(text))
        if headings and (best is None or headings > best[0]):
            best = (headings, text, used)
    if best is None:
        return None
    return best[1], [p.relative_to(project).as_posix() for p in best[2]]


def _clean(body: str) -> str:
    """The text of a part without the comment lines (thesis.md would print their `%`) and the commands that belong to
    the template, not to the text."""
    lines = [line for line in body.splitlines() if not line.lstrip().startswith("%")]
    return _DROP.sub("", "\n".join(lines)).strip()


def chapters_of(tex: str) -> list[dict[str, Any]]:
    """`[{title, intro, sections: [{title, body}]}]` in order. A document with `\\chapter` has chapters of its `\\section`s;
    one without (an article) takes its `\\section`s as chapters and its `\\subsection`s as their sections."""
    body = tex.split("\\begin{document}", 1)[-1]
    body = _ABSTRACT.sub("", body)
    marks = [(m.start(), m.end(), m.group(1), re.sub(r"\s+", " ", m.group(2)).strip()) for m in _HEADING.finditer(body)]
    top, second = ("chapter", "section") if any(k == "chapter" for *_, k, _t in marks) else ("section", "subsection")
    chapters: list[dict[str, Any]] = []
    for i, (_, end, kind, title) in enumerate(marks):
        text = _clean(body[end:marks[i + 1][0]] if i + 1 < len(marks) else body[end:])
        if kind == top:
            chapters.append({"title": title, "intro": text, "sections": []})
        elif kind == second and chapters:
            chapters[-1]["sections"].append({"title": title, "body": text})
        elif chapters:  # a deeper heading stays in the text of its part, as LaTeX
            part = chapters[-1]["sections"][-1] if chapters[-1]["sections"] else chapters[-1]
            key = "body" if "body" in part else "intro"
            part[key] = f"{part[key]}\n\n\\{kind}{{{title}}}\n{text}".strip()
    return chapters


def language_of(chapters: list[dict[str, Any]]) -> str:
    sample = " ".join(c["intro"] + " ".join(s["body"] for s in c["sections"]) for c in chapters)
    return "pl" if len(_POLISH.findall(sample)) >= PL_LETTERS else "en"


def thesis_markdown(chapters: list[dict[str, Any]], language: str) -> str:
    """thesis.md of the chapters: `## Rozdział N: Title`, `### N.M Title`, the author's text under each."""
    word = "Rozdział" if language == "pl" else "Chapter"
    parts: list[str] = []
    for n, chapter in enumerate(chapters, 1):
        parts.append(f"## {word} {n}: {chapter['title']}\n" + (f"{chapter['intro']}\n" if chapter["intro"] else ""))
        for k, section in enumerate(chapter["sections"], 1):
            parts.append(f"### {n}.{k} {section['title']}\n" + (f"{section['body']}\n" if section["body"] else ""))
    return "\n".join(parts).rstrip() + "\n"


def words(text: str) -> int:
    return len(re.findall(r"\w+", text))


def thesis_report(chapters: list[dict[str, Any]]) -> dict[str, Any]:
    """What the viewer shows of the thesis found: its chapters with their sections and how much text each has."""
    return {
        "chapters": [
            {
                "title": c["title"], "words": words(c["intro"]),
                "sections": [{"title": s["title"], "words": words(s["body"])} for s in c["sections"]],
            }
            for c in chapters
        ],
    }


def written_sections(markdown: str) -> dict[tuple[int, int], int]:
    """`{(chapter, section): words}` of a thesis.md, for the sections with at least `MIN_WORDS` words of text."""
    found: dict[tuple[int, int], int] = {}
    for m in re.finditer(r"^### (\d+)\.(\d+)\b[^\n]*\n(.*?)(?=^#{2,3} |\Z)", markdown, re.DOTALL | re.MULTILINE):
        if (n := words(m.group(3))) >= MIN_WORDS:
            found[(int(m.group(1)), int(m.group(2)))] = n
    return found


def author_thesis(project: Path, rels: list[str], chosen: str | None) -> dict[str, Any] | None:
    """The thesis the author chose (`chosen`, one of `rels`, the project's notes): `{markdown, files, language, report}`,
    or None when none was chosen or it is no thesis. The code never picks one itself: 21.12 the `.tex` with the most
    headings was a thesis an earlier run of the harness had written, and the plan continued it."""
    found = find_thesis(project, [chosen]) if chosen in rels else None
    if found is None:
        return None
    chapters = chapters_of(found[0])
    if not chapters:
        return None
    language = language_of(chapters)
    return {"markdown": thesis_markdown(chapters, language), "path": chosen, "files": found[1], "language": language, **thesis_report(chapters)}


def thesis_candidates(project: Path, rels: list[str]) -> list[dict[str, Any]]:
    """Every thesis among `rels` (as `author_thesis` reads it, without its text), from the root down: the author says
    which one, if any, is theirs to continue (the viewer asks; `author_thesis` of `experiment.json`)."""
    found: list[dict[str, Any]] = []
    for rel in sorted((r for r in rels if r.lower().endswith(".tex")), key=lambda r: (r.count("/"), r)):
        if len(found) >= MAX_CANDIDATES:
            break
        if thesis := author_thesis(project, rels, rel):
            found.append({k: v for k, v in thesis.items() if k != "markdown"})
    return found


def outline_of(markdown: str) -> list[dict[str, Any]]:
    """The structure of a thesis.md as the planner reads it: `[{index, title, words, sections: [{title, words}]}]`."""
    chapters: list[dict[str, Any]] = []
    for m in re.finditer(r"^(##|###) (.*?)\n(.*?)(?=^#{2,3} |\Z)", markdown, re.DOTALL | re.MULTILINE):
        title = re.sub(r"^(?:Rozdział|Chapter)\s+\d+\s*[:.\-–—]?\s*|^\d+\.\d+\.?\s+", "", m.group(2)).strip()
        if m.group(1) == "##":
            chapters.append({"index": len(chapters) + 1, "title": title, "words": words(m.group(3)), "sections": []})
        elif chapters:
            chapters[-1]["sections"].append({"title": title, "words": words(m.group(3))})
    return chapters
