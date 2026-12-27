"""The author's edits of the live queue, made outside the process.

The viewer writes one file per edit into `state/queue_edits/` (written aside and renamed into place, so the harness
never reads a half-written file); the scheduler takes them before it picks the next task. An edit is
`{"id", "op": "remove" | "first" | "add", "task_id"?, "target_node"?, "description"?}`."""

from __future__ import annotations

import json
import shutil
from pathlib import Path
from typing import Any

EDITS_DIR = "queue_edits"


def take_edits(state_dir: Path) -> list[dict[str, Any]]:
    """The edits waiting in `state_dir`, oldest first (files are named by time), removed once read."""
    folder = state_dir / EDITS_DIR
    edits: list[dict[str, Any]] = []
    for path in sorted(folder.glob("*.json")) if folder.is_dir() else []:
        try:
            edit = json.loads(path.read_text(encoding="utf-8"))
        except (OSError, ValueError):
            edit = None  # the viewer renames a finished file into place, so this one will never parse
        path.unlink(missing_ok=True)
        if isinstance(edit, dict):
            edits.append(edit)
    return edits


def clear_edits(state_dir: Path) -> None:
    """A new run starts without the edits left over from the one before."""
    shutil.rmtree(state_dir / EDITS_DIR, ignore_errors=True)
