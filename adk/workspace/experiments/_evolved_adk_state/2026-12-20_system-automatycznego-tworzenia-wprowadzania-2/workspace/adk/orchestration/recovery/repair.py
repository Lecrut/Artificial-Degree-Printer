"""Repair of a failed task: fast fixes by the file's author, then one pattern-gated evolution step; what is still failing
goes to the re-plan (§LX)."""

from __future__ import annotations

from typing import TYPE_CHECKING, Any

from adk.orchestration.building.plan_facts import planned_interfaces
from adk.core.workspace_files import is_test_file, THESIS_FILE
from adk.orchestration import agent_texts as texts
from adk.core.models import read_json_state, write_json_state
from adk.tools.planning.complexity_router import select_model_tier
from adk.orchestration.verification.findings import focus_symbols, repair_findings, symbol_sources
from adk.orchestration.recovery.stuck import interface_sides
from adk.orchestration.building.interface_view import labelled
from adk.orchestration.building.import_hints import importable_names, own_declarations
from adk.orchestration.verification.code_audit import audited_file
from adk.orchestration.common import (
    available_package_imports,
    FAST_REPAIR_ATTEMPTS,
)
from adk.orchestration.verification.failure_kinds import (
    is_mechanical_failure,
    error_signature,
    HARNESS_ENFORCED_CATEGORIES,
    UNCLASSIFIED_CATEGORY,
)

if TYPE_CHECKING:
    from adk.orchestration.common import _RunState


def _agent_for_path(rel_path: str) -> str:
    """Determine the agent responsible for a file based on its path convention."""
    return "seed_tester" if is_test_file(rel_path) else "seed_coder"


def _spec_findings(issues: list[Any]) -> list[Any]:
    """Return findings that indicate a specification breach."""
    return [i for i in issues if "IMPORT_OUTSIDE_SPEC" in str(i) or "API_MISSING" in str(i)
            or "API_SIGNATURE" in str(i) or "API_KIND" in str(i)]


def _fit_items(items: list[Any]) -> list[str]:
    """Convert items to their string representations."""
    return [str(item) for item in items]


def _extract_issues(report: dict[str, Any]) -> list[Any]:
    """Return the issues list from a verification report."""
    return report.get("issues", []) if isinstance(report.get("issues"), list) else []


def _compute_issue_signature(issues: list[Any]) -> str:
    """Compute a stable error signature from the issues list."""
    return error_signature(issues)


def _issue_category_label(issues: list[Any]) -> str:
    """Determine the dominant failure category from issues."""
    if is_mechanical_failure(issues):
        return "mechanical"
    return UNCLASSIFIED_CATEGORY


class RepairMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _planned_interface(self, modules: list[str]) -> str:
        """The full planned interfaces (annotations and docstrings) of the modules a test review involves."""
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}  # type: ignore[attr-defined]
        return labelled(planned_interfaces(self._project_h(), blueprint), modules)  # type: ignore[attr-defined]

    def _repair_task(
        self,
        state: _RunState,
        task: dict[str, Any],
        report: dict[str, Any],
        node_id: str,
        node_file: str,
    ) -> dict[str, Any]:
        """W3(FAIL) -> fast fix by the file's author -> circuit breaker -> W4 evolution -> re-plan."""
        t_id = str(task.get("task_id", "T1"))
        t_desc = str(task.get("description", texts.NO_DESCRIPTION))
        task["repair_attempts"] = 0
        while report["status"] != "PASS" and task["repair_attempts"] < state.max_retries:  # type: ignore[attr-defined]
            task["status"] = "FAILED"
            write_json_state(self.task_queue_path, state.tasks)  # type: ignore[attr-defined]
            task["repair_attempts"] += 1
            attempt = int(task["repair_attempts"])
            state.replan_count += 1  # type: ignore[attr-defined]

            failed_agent = str(report.get("failed_agent") or task.get("assigned_agent", "seed_coder"))
            failed_file = str(report.get("failed_file") or node_file)
            arbiter = task.pop("arbiter", None) or {}
            if arbiter.get("file"):
                failed_file = str(arbiter["file"])
                h_now = self._project_h()  # type: ignore[attr-defined]
                owner = h_now.owner_of(failed_file) if h_now is not None else None
                author = h_now.vertices[owner].last_writer if owner is not None else None
                failed_agent = _agent_for_path(failed_file) if is_test_file(failed_file) else str((author or {}).get("agent") or _agent_for_path(failed_file))
            plan_blamed = arbiter.get("decision") == "AMEND"
            state.agent_failures[failed_agent] = state.agent_failures.get(failed_agent, 0) + 1  # type: ignore[attr-defined]
            cycle_trace: dict[str, Any] = {
                "cycle_number": state.replan_count,  # type: ignore[attr-defined]
                "task_id": task.get("task_id"),
                "node_id": node_id,
                "node_file": node_file,
                "failed_agent": failed_agent,
                "w3_initial_status": "FAIL",
                "w4_action": "NONE",
                "w1_remediation_task_id": f"{t_id}_FIX",
                "w3_post_remediation_status": "PENDING",
            }
            print(f"  [WARSTWA 3 -> BLAD] Wykryto usterke w zadaniu {t_id} na wezle {node_id} ({node_file})!", flush=True)

            issues_list = _extract_issues(report)
            issues_summary = "; ".join(_fit_items(issues_list)) if issues_list else "Usterka weryfikacji warstwy 3"
            category = _issue_category_label(issues_list)
            hits = state.category_hits.setdefault((failed_agent, category), {})  # type: ignore[attr-defined]
            hits.setdefault(t_id, (str(issues_list[0]) if issues_list else issues_summary)[:400])
            self._log_failure_category(state.replan_count, failed_agent, category, t_id)  # type: ignore[attr-defined]
            h = self._project_h()  # type: ignore[attr-defined]
            produced_by = failed_file
            review = None
            fast = attempt <= FAST_REPAIR_ATTEMPTS or review or bool(arbiter)
            if fast and not plan_blamed and self._new_pattern(state, failed_agent, category, hits):
                print(f"  [WARSTWA 4: WZORZEC PRZY SZYBKIEJ NAPRAWIE] {failed_agent}: '{category}' w {len(hits)} zadaniach", flush=True)
                evo_res = self._evolve_on_pattern(state, task, node_id, failed_agent, failed_file, category, hits, issues_list)
                if evo_res.get("action") == "REPORT_HARNESS_BUG":
                    task["harness_bug"] = evo_res.get("details", {})
            if fast:
                fast_target = review or failed_file
                if fast_target == THESIS_FILE and str(node_id).startswith(f"{THESIS_FILE}#ch"):
                    fast_target = str(node_id)
                if review:
                    self.__dict__.setdefault("_reviewed_tests", set()).add((produced_by, review))
                    self.__dict__.setdefault("_pending_review", set()).discard((produced_by, review))
                    task["repair_attempts"] = attempt - 1
                    self.logger.log_event("TEST_REVIEW", task_id=t_id, module=produced_by, test=review)  # type: ignore[attr-defined]
                sides = task.pop("stuck_sides", None)
                other = next((s["file"] for s in sides or [] if s["file"] != fast_target), None)
                if other and not review and not is_test_file(other) and h is not None and (o := h.owner_of(other)) is not None \
                        and h.vertices[o].kind in ("code", "entry"):
                    fast_target = other
                if fast_target != failed_file:
                    owner = h.owner_of(fast_target) if h is not None else None
                    author = h.vertices[owner].last_writer if owner is not None else None
                    failed_agent = _agent_for_path(fast_target) if is_test_file(fast_target) else str((author or {}).get("agent") or _agent_for_path(fast_target))
                self._amend_spec_if_wrong(failed_file, issues_list, t_id)  # type: ignore[attr-defined]
                own_issues = [i for i in issues_list if audited_file(i) in (None, fast_target)] or issues_list
                findings = repair_findings(
                    own_issues, self.workspace_dir, lambda rel: importable_names(h, rel, available_package_imports()),  # type: ignore[attr-defined]
                    lambda rel: own_declarations(h, rel),
                )
                focus = focus_symbols(findings, fast_target)
                notes = [str(f) for f in findings]
                module = h.tested_module(fast_target) if h is not None and is_test_file(fast_target) else None
                if module:
                    notes.insert(0, texts.test_contradicts_verified_module(module))
                if review:
                    notes.insert(0, texts.test_review_before_module_repair(
                        produced_by, review, self._planned_interface([produced_by, h.tested_module(review) or ""]) if h else ""
                    ))
                if sides:
                    notes.insert(0, texts.stuck_repair([f"{x['file']}:{x['symbol'] or x['line']}" for x in sides]))
                if arbiter:
                    notes.insert(0, texts.arbiter_note(arbiter["decision"], arbiter.get("reason", ""), self._planned_interface([fast_target])))
                fast_task = {
                    **task,
                    "repair_of": t_id,
                    "task_id": f"{t_id}_FIX{attempt}",
                    "target_node": fast_target,
                    "assigned_agent": failed_agent,
                    "description": texts.focused_repair_description(fast_target, focus, _fit_items(notes)),
                    "task_context": t_desc,
                }
                fast_task.pop("repair_focus", None)
                if sides:
                    fast_task["stuck"] = True
                    fast_task["interface_sides"] = {
                        f"{x['file']}:{x['symbol']}": src for x in sides if x["symbol"]
                        for src in symbol_sources(self.workspace_dir, x["file"], [x["symbol"]]).values()  # type: ignore[attr-defined]
                    }
                if focus:
                    fast_task["repair_focus"] = {"file": fast_target, "symbols": symbol_sources(self.workspace_dir, fast_target, focus)}  # type: ignore[attr-defined]
                fast_tier = select_model_tier(
                    failures=self._vertex_failures(fast_target), kind=self._vertex_kind(fast_target), mechanical=is_mechanical_failure(issues_list),  # type: ignore[attr-defined]
                )
                print(
                    f"  [WARSTWA 2: SZYBKA NAPRAWA {attempt}/{FAST_REPAIR_ATTEMPTS}] {fast_target} przez '{failed_agent}' "
                    f"(Tier: {fast_tier}), bez W4/W1...",
                    flush=True,
                )
                builder_error: str | None = None
                signature_before = _compute_issue_signature(issues_list)
                try:
                    self._execute_builder_step(fast_task, model_tier=fast_tier)  # type: ignore[attr-defined]
                    self._refresh_experiment_after_code(node_id)  # type: ignore[attr-defined]
                except Exception as exc:
                    builder_error = texts.fast_repair_exception(fast_task["task_id"], fast_target, exc)
                    print(f"  [OSTRZEZENIE: BLAD SZYBKIEJ NAPRAWY] {builder_error}", flush=True)
                    cycle_trace["builder_error"] = str(exc)
                report = self._run_verification_step(task, include_docs=self.include_docs, is_final_gate=False)  # type: ignore[attr-defined]
                if builder_error:
                    report["status"] = "FAIL"
                    report["failed_agent"] = report.get("failed_agent") or failed_agent
                    report.setdefault("issues", []).append(builder_error)
                    report.setdefault("errors", []).append(builder_error)
                after = _extract_issues(report)
                same_again = report["status"] != "PASS" and bool(signature_before) and _compute_issue_signature(after) == signature_before
                if same_again:
                    task["stuck_sides"] = interface_sides(after, self.workspace_dir)  # type: ignore[attr-defined]
                    self.logger.log_event("REPAIR_STUCK", task_id=t_id, target=fast_target, sides=task["stuck_sides"])  # type: ignore[attr-defined]
                arbitrable = (
                    same_again and not review and not _spec_findings(after) and not is_mechanical_failure(after)
                    and h is not None and h.owner_of(failed_file) is not None
                    and h.vertices[h.owner_of(failed_file)].kind in ("code", "entry", "test")
                )
                if arbitrable and (verdict := self._arbitrate(failed_file, after, t_id)).get("decision") in ("AMEND", "TEST"):  # type: ignore[attr-defined]
                    task["arbiter"] = verdict
                    task["repair_attempts"] = attempt - 1
                elif same_again and not _spec_findings(after) and not review and (
                    h is None or failed_file not in h.vertices
                ):
                    self.logger.log_event("REPAIR_SAME_ERROR", task_id=t_id, target=fast_target, attempt=attempt)  # type: ignore[attr-defined]
                    task["repair_attempts"] = max(int(task["repair_attempts"]), FAST_REPAIR_ATTEMPTS)
                cycle_trace["w4_action"] = "FAST_FIX"
                cycle_trace["w1_remediation_task_id"] = fast_task["task_id"]
                cycle_trace["w3_post_remediation_status"] = report["status"]
                state.architecture_cycles.append(cycle_trace)  # type: ignore[attr-defined]
                continue

            # Circuit breaker: after FAST_REPAIR_ATTEMPTS fast repairs, if the same file has been the repair
            # target in >=2 different tasks AND the error signature matches a previously stored one, break
            # immediately and escalate to re-plan / redesign instead of cycling without effect.
            current_sig = _compute_issue_signature(issues_list)
            if current_sig:
                related_tasks: set[str] = set()
                for t in state.tasks:  # type: ignore[attr-defined]
                    if t is task:
                        continue
                    if t.get("repair_of") == t_id or str(t.get("target_node", "")) == node_id:
                        related_tasks.add(str(t.get("task_id", "")))
                seen = self.__dict__.setdefault("_repair_signatures", {})
                file_sigs: dict[str, list[str]] = seen.setdefault(failed_file, {})
                prev_tasks: set[str] = set(file_sigs.get(current_sig, []))
                all_tasks = prev_tasks | related_tasks
                if len(all_tasks) >= 2:
                    file_sigs[current_sig] = sorted(all_tasks)
                    self.logger.log_event(  # type: ignore[attr-defined]
                        "REPAIR_CIRCUIT_BREAKER",
                        file=failed_file,
                        task_id=t_id,
                        attempt_count=attempt,
                        signature=current_sig,
                        across_tasks=sorted(all_tasks),
                    )
                    print(
                        f"  [REPAIR_CIRCUIT_BREAKER] Plik {failed_file} generuje te same bledy "
                        f"w >=2 roznych zadaniach {sorted(all_tasks)}. "
                        f"Przerwanie petli naprawczej (task={t_id}, proba={attempt}). Eskalacja do redesignu.",
                        flush=True,
                    )
                    task["repair_attempts"] = state.max_retries  # type: ignore[attr-defined]
                    break
                file_sigs.setdefault(current_sig, []).append(t_id)

            evo_key = (failed_agent, category)
            pattern = len(hits) >= 2
            run_evolution = False
            if not self.enable_layer4:  # type: ignore[attr-defined]
                pass
            elif evo_key in state.seen_evo:  # type: ignore[attr-defined]
                cycle_trace["w4_action"] = "SKIPPED_SAME_FAILURE"
                print("  [WARSTWA 4: POMINIETA] Ta kategoria bledu tego agenta ma juz regule w tym przebiegu.", flush=True)
                state.repeats_after_evolution[evo_key] = state.repeats_after_evolution.get(evo_key, 0) + 1  # type: ignore[attr-defined]
                if state.repeats_after_evolution[evo_key] >= 2:  # type: ignore[attr-defined]
                    task["harness_bug"] = self._report_harness_bug(_compute_issue_signature(issues_list), t_id)  # type: ignore[attr-defined]
                    cycle_trace["w4_action"] = "REPORT_HARNESS_BUG"
                    state.architecture_cycles.append(cycle_trace)  # type: ignore[attr-defined]
                    break
            elif category in HARNESS_ENFORCED_CATEGORIES:
                cycle_trace["w4_action"] = "SKIPPED_HARNESS_ENFORCED"
                print(f"  [WARSTWA 4: POMINIETA] Kategorie '{category}' egzekwuje harness; regula promptu nic tu nie da.", flush=True)
            elif category == UNCLASSIFIED_CATEGORY:
                cycle_trace["w4_action"] = "SKIPPED_UNCLASSIFIED"
                print("  [WARSTWA 4: POMINIETA] Nierozpoznany rodzaj bledu; rozne porazki to jeszcze nie wzorzec.", flush=True)
            elif not pattern:
                cycle_trace["w4_action"] = "SKIPPED_NO_PATTERN"
                print(f"  [WARSTWA 4: POMINIETA] Kategoria '{category}' wystapila dotad w jednym zadaniu; ewolucja czeka na wzorzec.", flush=True)
            else:
                run_evolution = True

            if run_evolution:
                print(
                    f"  [WARSTWA 4: SAMOEWOLUCJA] Uruchomienie Architekta Ewolucji (cykl #{state.replan_count}, agent: {failed_agent}, "  # type: ignore[attr-defined]
                    f"kategoria: {category} w {len(hits)} zadaniach)...",
                    flush=True,
                )
                evo_res = self._evolve_on_pattern(state, task, node_id, failed_agent, failed_file, category, hits, issues_list)
                cycle_trace["w4_action"] = str(evo_res.get("action") or evo_res.get("decision") or "MUTATE_AGENT")
                if evo_res.get("action") == "REPORT_HARNESS_BUG":
                    task["harness_bug"] = evo_res.get("details", {})
                    state.architecture_cycles.append(cycle_trace)  # type: ignore[attr-defined]
                    break
                print(f"  [WARSTWA 4 -> DECYZJA] Wykonano akcje ewolucyjna: {cycle_trace['w4_action']}", flush=True)

            cycle_trace["w1_remediation_task_id"] = "REPLAN"
            state.architecture_cycles.append(cycle_trace)  # type: ignore[attr-defined]
            break
        return report

    def _new_pattern(self, state: _RunState, failed_agent: str, category: str, hits: dict[str, str]) -> bool:
        """A failure category of one agent in at least two different tasks, not yet evolved in this run."""
        return (
            self.enable_layer4 and len(hits) >= 2 and (failed_agent, category) not in state.seen_evo  # type: ignore[attr-defined]
            and category not in HARNESS_ENFORCED_CATEGORIES and category != UNCLASSIFIED_CATEGORY
        )

    def _evolve_on_pattern(
        self, state: _RunState, task: dict[str, Any], node_id: str, failed_agent: str, failed_file: str,
        category: str, hits: dict[str, str], issues_list: list[Any],
    ) -> dict[str, Any]:
        """One call of the Evolution Architect on the pattern."""
        state.seen_evo.add((failed_agent, category))  # type: ignore[attr-defined]
        return self._run_evolution_step(  # type: ignore[attr-defined]
            {
                "pattern": {
                    "category": category,
                    "occurrences": len(hits),
                    "tasks": sorted(hits),
                    "examples": list(hits.values())[:3],
                    "roles": {
                        str(t.get("task_id")): role
                        for t in state.tasks  # type: ignore[attr-defined]
                        if t.get("task_id") in hits and (role := self._task_role(t))  # type: ignore[attr-defined]
                    },
                    "role_record": self._role_record(state, failed_agent),
                },
                "validation_report": {
                    "status": "FAIL",
                    "failed_file": failed_file,
                    "failed_agent": failed_agent,
                    "issues": _fit_items(issues_list)[:3],
                },
                "failed_agent": failed_agent,
                "agent_failure_count": state.agent_failures[failed_agent],  # type: ignore[attr-defined]
                "cycle_index": state.replan_count,  # type: ignore[attr-defined]
                "task_id": task.get("task_id"),
                "target_node": node_id,
            },
            tasks_in_memory=state.tasks,  # type: ignore[attr-defined]
        )

    def _role_record(self, state: _RunState, agent: str) -> dict[str, dict[str, int]]:
        """Per task role of agent: tasks done at the first try, after repair, or failed."""
        record: dict[str, dict[str, int]] = {}
        for t in state.tasks:  # type: ignore[attr-defined]
            status = t.get("status")
            if t.get("assigned_agent") != agent or status not in ("DONE", "FAILED") or not (role := self._task_role(t)):  # type: ignore[attr-defined]
                continue
            outcome = "failed" if status == "FAILED" else "after_repair" if int(t.get("repair_attempts") or 0) else "first_try"
            counts = record.setdefault(role, {"first_try": 0, "after_repair": 0, "failed": 0})
            counts[outcome] += 1
        return record

    def _log_failure_category(self, cycle: int, agent: str, category: str, task_id: str) -> None:
        """Append one failure to the failure ledger for prompt consolidation analysis."""
        ledger = read_json_state(self.failure_ledger_path) if self.failure_ledger_path.exists() else {"failures": []}  # type: ignore[attr-defined]
        ledger.setdefault("category_log", []).append(
            {"cycle": cycle, "agent": agent, "category": category, "task_id": task_id}
        )
        write_json_state(self.failure_ledger_path, ledger)  # type: ignore[attr-defined]
