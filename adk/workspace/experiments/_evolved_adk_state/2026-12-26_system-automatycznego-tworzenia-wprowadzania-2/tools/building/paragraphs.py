"""The paragraphs of a thesis section, numbered for the writer (§LXX). A repair as `find`/`replace` asked a small model
to copy a passage exactly; 128 of 164 failed `find`s of 01 (13.12) were paraphrases. A paragraph number needs no copy:
the writer sees `[¶3] …` and returns `{"paragraph": 3, "text": …}` (replace; empty text deletes) or `{"after": 3,
"text": …}` (insert; `after: 0` before the first).

A paragraph is a block between blank lines; a LaTeX environment (`\\begin{…}` … `\\end{…}`), a fenced block and a
`$$` display stay one paragraph whatever blank lines they hold, and a heading line is a paragraph of its own. The
section's own heading is not numbered."""

from __future__ import annotations

import re
from typing import Any

MARK = re.compile(r"\[¶\d+\][ \t]?")
_BEGIN = re.compile(r"\\begin\{([^}]+)\}")
_END = re.compile(r"\\end\{([^}]+)\}")
_HEADING = re.compile(r"^#{2,}\s")


def paragraph_spans(text: str, start: int = 0) -> list[tuple[int, int]]:
    """(start, end) of each paragraph of `text[start:]`, the paragraph without its surrounding blank lines."""
    spans: list[tuple[int, int]] = []
    depth, fenced, display = 0, False, False
    begin: int | None = None
    pos = start
    for line in text[start:].splitlines(keepends=True):
        stripped = line.strip()
        inside = depth > 0 or fenced or display
        if not stripped and not inside:
            if begin is not None:
                spans.append((begin, pos))
                begin = None
        elif _HEADING.match(line) and not inside:
            if begin is not None:
                spans.append((begin, pos))
            spans.append((pos, pos + len(line.rstrip("\n"))))
            begin = None
        else:
            if begin is None:
                begin = pos
            depth = max(0, depth + len(_BEGIN.findall(line)) - len(_END.findall(line)))
            fenced ^= stripped.startswith("```")
            display ^= stripped.count("$$") % 2 == 1
        pos += len(line)
    if begin is not None:
        spans.append((begin, len(text)))
    return [(s, e - (len(text[s:e]) - len(text[s:e].rstrip()))) for s, e in spans]


def body_start(section: str) -> int:
    """Where a section's body starts: after its own heading line, if it has one."""
    return section.find("\n") + 1 if _HEADING.match(section) and "\n" in section else 0


def numbered(section: str) -> str:
    """The section with `[¶n] ` before each paragraph of its body."""
    out, last = [], 0
    for n, (s, _e) in enumerate(paragraph_spans(section, body_start(section)), 1):
        out += [section[last:s], f"[¶{n}] "]
        last = s
    return "".join(out) + section[last:]


def unmarked(text: str) -> str:
    """Text the writer copied from a numbered section, without the marks."""
    return MARK.sub("", text)


def is_paragraph_edit(edit: Any) -> bool:
    return isinstance(edit, dict) and ("paragraph" in edit or "after" in edit) and "find" not in edit


def apply_paragraph_edits(section: str, edits: list[tuple[int, dict[str, Any]]]) -> tuple[str, list[str]]:
    """`section` with each paragraph edit applied against the numbering the writer saw, and why any could not be
    (the edit's position in the answer, `i`, numbered from 1 among all edits)."""
    spans = paragraph_spans(section, body_start(section))
    problems: list[str] = []
    changes: list[tuple[int, int, str, int]] = []  # (start, end, text, order) on the original section
    seen: set[int] = set()
    for i, edit in edits:
        key = "paragraph" if "paragraph" in edit else "after"
        try:
            n = int(edit.get(key))
        except (TypeError, ValueError):
            problems.append(f"edit {i}: '{key}' must be a paragraph number")
            continue
        new = unmarked(str(edit.get("text") or "")).strip()
        if key == "paragraph":
            if not 1 <= n <= len(spans) or n in seen:
                problems.append(f"edit {i}: paragraph {n} " + ("is edited twice" if n in seen else f"does not exist; the section has {len(spans)}"))
                continue
            seen.add(n)
            s, e = spans[n - 1]
            lost = [h for h in section[s:e].splitlines() if _HEADING.match(h) and h not in new]
            if lost:
                problems.append(f"edit {i}: 'text' drops the heading {lost[0]!r} of paragraph {n}; keep every heading line")
                continue
            if not new:  # a deleted paragraph takes its blank line with it
                e = spans[n][0] if n < len(spans) else e
            changes.append((s, e, new, i))
        else:
            if not 0 <= n <= len(spans):
                problems.append(f"edit {i}: 'after' {n} does not exist; the section has {len(spans)} paragraphs")
                continue
            at = spans[n - 1][1] if n else (spans[0][0] if spans else len(section))
            changes.append((at, at, f"\n\n{new}" if n else f"{new}\n\n", i))
    if problems:
        return section, problems
    # From the end, so earlier offsets hold; at one place a replacement goes before an insertion, inserts in order.
    for s, e, new, _i in sorted(changes, key=lambda c: (c[0], c[1] > c[0], c[3]), reverse=True):
        section = section[:s] + new + section[e:]
    return section, []
