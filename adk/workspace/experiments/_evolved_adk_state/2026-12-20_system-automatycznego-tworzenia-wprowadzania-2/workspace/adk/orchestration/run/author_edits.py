"""The author edits the live queue from the viewer: a waiting task is removed or run next, a new request is added on a
file or a chapter that already has content (`adk/core/queue_edits.py`). The scheduler applies the edits before it picks
the next task; the task being worked on is never touched."""

from __future__ import annotations

from typing import Any

from adk.core.models import write_json_state
from adk.core.queue_edits import take_edits
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import _RunState, _agent_for_path

_OPEN = ("TODO", "WAITING")
# What an agent writes: data, figures and the bibliography come out of the code and the literature stage.
_AUTHORED = ("code", "entry", "test", "chapter")


class AuthorEditsMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _apply_author_edits(self, state: _RunState) -> None:
        edits = take_edits(self.state_dir)
        for edit in edits:
            task_id, refused = self._author_edit(state, edit)
            self.logger.log_event(
                "QUEUE_EDITED", id=str(edit.get("id", "")), op=str(edit.get("op", "")), task_id=task_id,
                accepted=refused is None, **({"reason": refused} if refused else {}),
            )
        if edits:
            write_json_state(self.task_queue_path, state.tasks)

    def _author_edit(self, state: _RunState, edit: dict[str, Any]) -> tuple[str, str | None]:
        """(the task edited or added, why the edit was refused or None)."""
        op = edit.get("op")
        if op == "add":
            return self._author_request(state, str(edit.get("target_node", "")), str(edit.get("description", "")))
        task_id = str(edit.get("task_id", ""))
        task = next((t for t in state.tasks if str(t.get("task_id")) == task_id), None)
        if task is None:
            return task_id, "unknown_task"
        if task.get("status") not in _OPEN:
            return task_id, "not_waiting"
        if op == "remove":
            task["status"] = "REMOVED"
        elif op == "first":
            state.tasks.remove(task)
            state.tasks.insert(self._first_open(state), task)
        else:
            return task_id, "unknown_op"
        return task_id, None

    def _author_request(self, state: _RunState, target: str, request: str) -> tuple[str, str | None]:
        h = self._project_h()
        vertex = h.vertices.get(target) if h is not None else None
        if not request.strip():
            return "", "empty_request"
        if vertex is None or vertex.kind not in _AUTHORED:
            return "", "unknown_target"
        if vertex.state == "spec":
            return "", "not_written_yet"  # its planned task writes it; a revision of nothing has nothing to keep
        task_id = f"A{sum(1 for t in state.tasks if t.get('by_author')) + 1}"
        state.tasks.insert(self._first_open(state), {
            "task_id": task_id, "target_node": target, "status": "TODO", "by_author": True,
            "assigned_agent": self._resolve_active_agent(_agent_for_path(target), fallback=_agent_for_path(target)),
            "description": texts.author_request_task(target, request),
        })
        return task_id, None

    @staticmethod
    def _first_open(state: _RunState) -> int:
        """Where "next" is: before the first task still to run (the author's edit goes ahead of the planned work)."""
        return next((i for i, t in enumerate(state.tasks) if t.get("status") in _OPEN), len(state.tasks))
