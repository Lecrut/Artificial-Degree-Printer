"""The language of the document, the author's choice at launch (§LXXV): `pl` or `en`. Without a choice a thesis is
written in Polish and a paper in English, as before. The prompts and the harness's texts stay English; this decides
the language of the thesis itself (its text, titles and `babel` in the LaTeX)."""

from __future__ import annotations

from typing import Any

LANGUAGES = ("pl", "en")


def resolve_language(chosen: str | None, thesis_type: str | None) -> str:
    """The author's `chosen` language, else English for a `paper` and Polish for a thesis."""
    if chosen in LANGUAGES:
        return str(chosen)
    return "en" if str(thesis_type or "").strip().lower() == "paper" else "pl"


def document_language(blueprint: Any) -> str:
    """The language of the document the plan's blueprint records (`language`, else by its `thesis_type`)."""
    plan = blueprint if isinstance(blueprint, dict) else {}
    return resolve_language(plan.get("language"), plan.get("thesis_type"))
