"""The author's changes of the text (the viewer's replace mode, and the corrected LaTeX read into word changes there,
12.12): the author replaced a passage of the thesis with their own words. The writer of its section must carry each
change into thesis.md; it may only polish it (punctuation, capital letters, typos, an ending so the sentence holds),
never refuse it or change what it says. The code checks that: an answer that leaves a change out is rejected
(`missing_changes`, at the write) and the writer gets it back with the change it dropped.

A change in the LaTeX markup alone (`source: markup`) has no plain text to look for: it is carried like before, as the
diff in the task, without the check."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from adk.core.workspace_files import read_json_or

MAX_CHANGES = 200
CHANGE_CHARS = 4000
_SECTION = re.compile(r"\d+(?:\.\d+)?")  # `3.2`, or `3` for the opening of chapter 3
_POINTER = re.compile(r"\\ref_\w+(?:\{[^}]*\})?")
_VALUE = re.compile(r"(?<![^\W\d_])\d+(?:[.,]\d+)*")  # `0.91`, `1,5` as one value; `F1` is a word
_MARKUP = re.compile(r"[*_`#>|\[\](){}]")
_WORD = re.compile(r"[^\W_]+(?:[-'][^\W_]+)*", re.UNICODE)
_NUMBER = "#"  # a value of the results, as typed (values view) or as its pointer (thesis.md, pointers view)


def read_changes(path: Path) -> list[dict[str, str]]:
    """The author's changes among the review items the viewer sent (`comments.json`, `state/author_comments.json`): an
    item with a `replacement`, numbered `Z1`, `Z2`, ... in their order; a section and the replaced passage each."""
    found: list[dict[str, str]] = []
    raw = read_json_or(path, [])
    for item in raw if isinstance(raw, list) else []:
        if not isinstance(item, dict) or not isinstance(item.get("replacement"), str):
            continue
        section = str(item.get("section") or "").strip()
        passage = str(item.get("passage") or "").strip()[:CHANGE_CHARS]
        if _SECTION.fullmatch(section) and passage:
            source = "markup" if item.get("source") == "markup" else "text"
            found.append({"id": f"Z{len(found) + 1}", "section": section, "passage": passage,
                          "replacement": item["replacement"].strip()[:CHANGE_CHARS], "source": source})
    return found[:MAX_CHANGES]


def _words(text: str) -> list[str]:
    """The words a change is compared by: no markup, punctuation or case; a number or a pointer is one value."""
    plain = _MARKUP.sub(" ", _VALUE.sub(" 0 ", _POINTER.sub(" 0 ", text)))
    return [_NUMBER if any(ch.isdigit() for ch in w) else w.lower() for w in _WORD.findall(plain)]


def _near(a: str, b: str) -> bool:
    """The same word up to a typo or an ending: edit distance at most a quarter of the word (at least 1)."""
    if a == b:
        return True
    limit = max(1, min(len(a), len(b)) // 4)
    if abs(len(a) - len(b)) > limit:
        return False
    row = list(range(len(b) + 1))
    for i, ca in enumerate(a, 1):
        prev, row[0] = row[0], i
        for j, cb in enumerate(b, 1):
            prev, row[j] = row[j], min(row[j] + 1, row[j - 1] + 1, prev + (ca != cb))
        if min(row) > limit:
            return False
    return row[-1] <= limit


def _occurs(words: list[str], text: list[str]) -> int:
    """How many times `words` stand in `text` as polished by the writer: word by word, each the same up to a typo or
    an ending, at most one word in ten otherwise different."""
    n = len(words)
    if not n or n > len(text):
        return 0
    allowed = n // 10
    count = 0
    for start in range(len(text) - n + 1):
        window = text[start:start + n]
        if sum(a != b for a, b in zip(words, window)) > max(allowed, n // 2):
            continue  # cheap reject before the edit distances
        if sum(not _near(a, b) for a, b in zip(words, window)) <= allowed:
            count += 1
    return count


def missing_changes(before: str, after: str, changes: list[dict[str, str]]) -> list[dict[str, str]]:
    """The changes of text the writer's answer left out: thesis.md `before` the answer and `after` it. A replacement
    must stand in the text; a deletion (empty replacement) must take one occurrence of the passage away."""
    old, new = _words(before), _words(after)
    missing: list[dict[str, str]] = []
    for c in changes:
        if c.get("source") == "markup":
            continue
        replacement = _words(c["replacement"])
        if replacement:
            ok = _occurs(replacement, new) > 0
        else:
            passage = _words(c["passage"])
            ok = not passage or _occurs(passage, new) < _occurs(passage, old)
        if not ok:
            missing.append(c)
    return missing


def changes_of_section(changes: list[dict[str, Any]], chapter: str, k: int | None) -> list[dict[str, Any]]:
    """The changes one answer must carry: of section `chapter.k`, or of the whole chapter when `k` is None."""
    if k is None:
        return [c for c in changes if c["section"].split(".")[0] == chapter]
    return [c for c in changes if c["section"] == f"{chapter}.{k}"]
