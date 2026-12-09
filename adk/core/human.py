"""The human in the loop: a question with options, answered outside the process.

The harness writes `state/hitl_question.json` and waits for `state/hitl_answer.json` with the same `id`; the viewer
shows the question and writes the answer. Tests and offline runs install a handler instead (`set_human_handler`).

A question may carry `details` (markdown: what the author is asked to judge) and accept the author's own words
(`free_text`) beside the options: the options are a proposal, never a cage."""

from __future__ import annotations

import time
import uuid
from collections.abc import Callable
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from adk.core.logger import get_process_logger
from adk.core.models import read_json_state, write_json_state

QUESTION_FILE = "hitl_question.json"
ANSWER_FILE = "hitl_answer.json"

HumanHandler = Callable[[str, list[str]], str]
_HANDLER: HumanHandler | None = None
# What the orchestrator asks the author through during a run:
# `(question, options, asked_by, context, details=..., free_text=...) -> option or the author's own words`.
AuthorChannel = Callable[..., str]


def set_human_handler(handler: HumanHandler | None) -> None:
    """Install (or clear with None) who answers instead of the viewer: `handler(question, options) -> option`."""
    global _HANDLER
    _HANDLER = handler


MULTI_SEPARATOR = "; "  # several options ticked (`multiple`) come joined by it, in the order of the options


def accepted_answer(choice: Any, options: list[str], free_text: bool, multiple: bool = False) -> str | None:
    """The answer as the harness takes it: one of the options (with `multiple`: several, joined by `MULTI_SEPARATOR`),
    or (with `free_text`) any non-empty words."""
    if not isinstance(choice, str):
        return None
    if choice in options or (multiple and choice and all(part in options for part in choice.split(MULTI_SEPARATOR))):
        return choice
    return (choice.strip() or None) if free_text else None


def _answer_for(state_dir: Path, qid: str, options: list[str], free_text: bool, multiple: bool = False) -> str | None:
    path = state_dir / ANSWER_FILE
    answer = read_json_state(path) if path.exists() else {}
    choice = answer.get("choice") if isinstance(answer, dict) and answer.get("id") == qid else None
    return accepted_answer(choice, options, free_text, multiple)


def ask_human(
    state_dir: Path,
    question: str,
    options: list[str],
    asked_by: str,
    context: dict[str, Any] | None = None,
    poll_s: float = 1.0,
    details: str = "",
    free_text: bool = False,
    kind: str = "",
    multiple: bool = False,
) -> str:
    """Ask the human and wait for one of `options` (or, with `free_text`, their own words). Waits as long as it takes:
    stopping the run is the way out. `kind`: how the viewer shows it (`pause`: the export and the drop of the author's
    LaTeX, `run/pause.py`). `multiple`: the author may tick several options (metrics, figures — things that go
    together); the answer joins them."""
    logger = get_process_logger()
    qid = uuid.uuid4().hex[:12]
    logger.log_event("HUMAN_ASKED", id=qid, asked_by=asked_by, question=question, options=options, details=details, free_text=free_text, multiple=multiple)
    if _HANDLER is not None:
        choice = _HANDLER(question, options)
    else:
        (state_dir / ANSWER_FILE).unlink(missing_ok=True)
        asked_at = datetime.now(timezone.utc).isoformat()
        write_json_state(
            state_dir / QUESTION_FILE,
            {
                "id": qid, "asked_by": asked_by, "question": question, "options": options, "details": details,
                "free_text": free_text, "multiple": multiple, "context": context or {}, "asked_at": asked_at,
                **({"kind": kind} if kind else {}),
            },
        )
        print(f"    [PYTANIE DO CZŁOWIEKA] {question} — odpowiedz w viewerze (Eksperyment)", flush=True)
        while (choice := _answer_for(state_dir, qid, options, free_text, multiple)) is None:
            time.sleep(poll_s)
        (state_dir / QUESTION_FILE).unlink(missing_ok=True)
    logger.log_event("HUMAN_ANSWERED", id=qid, asked_by=asked_by, question=question, choice=choice)
    return choice


def author_channel(state_dir: Path) -> AuthorChannel:
    """The author answering in the viewer, for the questions of a run (`NeuroSymbolicOrchestrator.ask_author`)."""

    def ask(question: str, options: list[str], asked_by: str, context: dict[str, Any], details: str = "", free_text: bool = False) -> str:
        return ask_human(state_dir, question, options, asked_by=asked_by, context=context, details=details, free_text=free_text)

    return ask
