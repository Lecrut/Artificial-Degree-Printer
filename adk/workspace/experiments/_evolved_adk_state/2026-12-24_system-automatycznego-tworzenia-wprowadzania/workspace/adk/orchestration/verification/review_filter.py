"""The final reviewer's language findings, checked against the text it read (§LXX). In 02 of 13.12 they grew from 21
to 36 a round, and some argued with themselves: "'coraz to większe' is wrong; the correct form is 'coraz to większe'".
A finding is kept unless the text proves it empty: none of the passages it quotes is in the thesis, or its fix
is one of the quoted passages unchanged. A finding that quotes nothing is kept; the reviewer is not second-guessed."""

from __future__ import annotations

import re
from typing import Any

LANGUAGE = "language_error"
NOT_IN_THESIS = "not_in_thesis"
FIX_CHANGES_NOTHING = "fix_changes_nothing"
_QUOTED = re.compile(r"['\"„“«‘]([^'\"„“”«»‘’\n]{3,}?)['\"”»’]")
_MARKUP = re.compile(r"[*_`]")
_CUT = re.compile(r"\[\s*(?:\.\.\.|…)\s*\]|\.\.\.|…")


def _plain(text: str) -> str:
    return " ".join(_MARKUP.sub("", text).split()).lower()


def language_finding_problem(finding: dict[str, Any], thesis: str) -> str:
    """Why a language finding of the reviewer is empty (`NOT_IN_THESIS`, `FIX_CHANGES_NOTHING`); '' keeps it."""
    if finding.get("blocking_kind") != LANGUAGE:
        return ""
    quoted = [q for q in (_plain(q) for q in _QUOTED.findall(str(finding.get("problem") or ""))) if q]
    if not quoted:
        return ""
    text = _plain(thesis)
    # A quote cut with `[...]` or `…` is in the thesis when each of its pieces is.
    present = [q for q in quoted if all(piece.strip() in text for piece in _CUT.split(q) if len(piece.strip()) >= 3)]
    if not present:
        return NOT_IN_THESIS
    fix = _plain(str(finding.get("fix") or "")).strip(" '\"„“”«»‘’.,;:")
    return FIX_CHANGES_NOTHING if fix in present else ""


def founded(findings: list[dict[str, Any]], thesis: str) -> tuple[list[dict[str, Any]], list[dict[str, Any]]]:
    """(the findings kept, the language findings dropped, each with its `dropped` reason)."""
    kept: list[dict[str, Any]] = []
    dropped: list[dict[str, Any]] = []
    for f in findings:
        if why := language_finding_problem(f, thesis):
            dropped.append({**f, "dropped": why})
        else:
            kept.append(f)
    return kept, dropped
