"""One W1 -> W2 repair, shared by task repairs and the Gate 3 defense: the remediation planner proposes surgical
tasks, each is routed to its file and built. Split from `repair.py` (§XLVIII)."""

from __future__ import annotations

import re
from typing import Any

from adk.core.models import read_json_state, write_json_state
from adk.orchestration import agent_texts as texts
from adk.orchestration.common import _agent_for_path, _fit_items, _is_document, _RunState
from adk.orchestration.verification.failure_kinds import _collect_report_issues
from adk.tools.planning import select_model_tier


_PROSE_FILE = re.compile(r"(?<![\w/.-])([\w./-]+\.py)\b")
_ABOUT_THE_TEXT = re.compile(r"thesis|chapter|rozdzia|\.md\b|section|abstract|streszcz|citation|\\ref_", re.IGNORECASE)


class RepairCycleMixin:
    """Part of NeuroSymbolicOrchestrator (through RepairMixin); relies on the attributes set in its __init__."""

    def _code_file_of_description(self, description: str) -> str | None:
        """The code file a repair task is about when its description names workspace `.py` files and nothing of the
        thesis (§XLII.3.6); None when it is about the text or names no existing code file."""
        if _ABOUT_THE_TEXT.search(description):
            return None
        named = [f for f in dict.fromkeys(m.group(1) for m in _PROSE_FILE.finditer(description)) if (self.workspace_dir / f).is_file()]
        return named[0] if named else None

    def _repair_cycle(
        self,
        state: _RunState,
        report: dict[str, Any],
        failed_task: dict[str, Any],
        node_id: str,
        directive: str,
        fallback_description: str,
        extra_tasks: list[dict[str, Any]] | None = None,
        append_to_queue: bool = False,
        cycle_trace: dict[str, Any] | None = None,
    ) -> list[str]:
        """One W1 -> W2 repair shared by task repairs and the Gate 3 defense: the remediation planner proposes
        surgical tasks, each is routed to its file and built. Returns the builder errors, never swallows them."""
        planner_out = self._call_agent(
            self.agents_dir / "planning" / "remediation_planner.md",
            {
                "user_prompt": state.user_prompt,
                # The fields the planner acts on; the full report (supervisor dumps, every warning) averaged
                # ~13k characters per call on 2026-11-13 and repeated the same findings several times.
                "error_report": {
                    "status": report.get("status"),
                    "failed_task_id": report.get("failed_task_id"),
                    "failed_node": report.get("failed_node"),
                    "failed_file": report.get("failed_file"),
                    "failed_agent": report.get("failed_agent"),
                    "issues": _fit_items(list(dict.fromkeys(_collect_report_issues(report)))),
                    "contract_violations": report.get("contract_violations") or [],
                    # No `warnings` (§XI B0): in 03 of 30.11 the planner turned an F841 of a test and unused constants
                    # of figures.py into tasks, which went to the writer of thesis.md (§XLVII H6).
                },
                "failed_task": failed_task,
                "remediation_directive": directive,
                "agent_registry": read_json_state(self.registry_path),
                # The bags of the failed vertex (members, roles, states, σ): where a fix may go and what it touches.
                "hypergraph": self._h_slice(self._task_vertex(failed_task)),
                "include_docs": self.include_docs,
                # Without the signatures the planner dictated new APIs in prose (2026-11-12); σ tells it which side
                # of a test/module mismatch departs from the planned interface.
                "specification": self._specification_symbols(),
            },
            # The planner decides what to change, after the fast fixes of a task or in the defense of Gate 3: the large model.
            model_tier=select_model_tier(remediation=True),
            provider=self.provider,
        )["output"]
        proposed = planner_out.get("surgical_tasks") or planner_out.get("tasks") or []
        surgical = [t for t in proposed if isinstance(t, dict)] if isinstance(proposed, list) else []
        for extra in extra_tasks or []:
            covers = str(extra.pop("covers", "")).lower()
            if not covers or not any(covers in str(t.get("description", "")).lower() for t in surgical):
                surgical.append(extra)
        failed_id = str(failed_task.get("task_id", "T1"))
        if not surgical:
            surgical = [
                {
                    "task_id": f"{failed_id}_FIX",
                    "target_node": node_id,
                    "assigned_agent": str(failed_task.get("assigned_agent") or ""),
                    "description": fallback_description,
                    "status": "TODO",
                }
            ]

        errors: list[str] = []
        context = str(failed_task.get("description", "")).strip()
        for stask in surgical:
            st_node, st_file = self._resolve_target_node(stask.get("target_node") or node_id, task=stask, fallback=node_id)
            if self._pointer_fix_is_writers(report, st_file):
                stask["assigned_agent"] = ""
                st_node, st_file = self._resolve_target_node(node_id, task=stask, fallback=node_id)
            elif _is_document(st_file) and (code_file := self._code_file_of_description(str(stask.get("description", "")))):
                # §XLII.3.6: "Remove the unused ERROR_COLOR parameter from plots.py" went to the writer on thesis.md in 02
                # (28.11), and the writer, with nothing to do, pasted LaTeX into the thesis.
                stask["assigned_agent"] = ""
                st_node, st_file = self._resolve_target_node(code_file, task=stask, fallback=code_file)
                self.logger.log_event("REPAIR_RETARGETED", task_id=stask.get("task_id"), to=code_file)
            stask["target_node"] = st_node
            default_agent = _agent_for_path(st_file)
            requested = str(stask.get("assigned_agent") or "").strip()
            # A writer is never sent to edit code; an unnamed agent gets the default for the file.
            if not requested or ("writer" in requested and not _is_document(st_file)):
                requested = default_agent
            stask["assigned_agent"] = self._resolve_active_agent(requested, fallback=default_agent, role=self._task_role(stask))
            stask.setdefault("task_id", f"{failed_id}_FIX")
            stask["repair_of"] = failed_id
            if _is_document(st_file) and context and context[:30].lower() not in str(stask.get("description", "")).lower():
                stask["description"] = texts.section_context(context, str(stask.get("description", "")))
            if cycle_trace is not None:
                cycle_trace["w1_remediation_task_id"] = str(stask["task_id"])
            st_tier = select_model_tier(failures=self._vertex_failures(st_file), kind=self._vertex_kind(st_file))
            print(
                f"  [WARSTWA 2: BUDOWANIE NAPRAWCZE] Zadanie chirurgiczne {stask['task_id']} "
                f"[{st_file}] przez agenta '{stask['assigned_agent']}' (Tier: {st_tier})...",
                flush=True,
            )
            guard = self._guard_results_from_prose_fix(report, st_file)
            try:
                self._execute_builder_step(stask, model_tier=st_tier)
                self._refresh_experiment_after_code(st_node)
                if guard is not None and self._last_experiment_error:
                    broken = self._last_experiment_error
                    self._restore_files(guard)
                    self._last_experiment_error = ""
                    self.logger.log_event("PRODUCER_CHANGE_REVERTED", file=st_file, error=broken[:300])
                    raise RuntimeError(texts.producer_change_reverted(st_file, broken))
                stask["status"] = "DONE"
            except Exception as exc:
                err_msg = texts.repair_task_exception(stask.get("task_id"), st_node, st_file, exc)
                print(f"  [OSTRZEŻENIE: BŁĄD ZADANIA NAPRAWCZEGO] {err_msg}", flush=True)
                errors.append(err_msg)
                stask["status"] = "FAILED"
            if append_to_queue:
                state.tasks.append(stask)
                write_json_state(self.task_queue_path, state.tasks)
        return errors
