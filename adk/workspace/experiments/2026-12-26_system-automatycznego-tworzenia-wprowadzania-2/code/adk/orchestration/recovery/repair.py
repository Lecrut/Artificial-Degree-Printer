"""Repair of a failed task: fast fixes by the file's author, then one pattern-gated evolution step; what is still failing
goes to the re-plan (§LX)."""

from __future__ import annotations

from typing import Any

from adk.orchestration.building.plan_facts import planned_interfaces
from adk.core.workspace_files import is_test_file
from adk.orchestration import agent_texts as texts
from adk.core.models import read_json_state, write_json_state
from adk.tools.planning import select_model_tier
from adk.orchestration.verification.findings import focus_symbols, repair_findings, symbol_sources
from adk.orchestration.recovery.stuck import interface_sides
from adk.orchestration.building.interface_view import labelled
from adk.orchestration.building.import_hints import importable_names, own_declarations
from adk.orchestration.verification.attribution import _suspect_test, _test_to_review
from adk.orchestration.verification.code_audit import audited_file
from adk.orchestration.common import (
    _agent_for_path,
    available_package_imports,
    FAST_REPAIR_ATTEMPTS,
    _fit_items,
    _RunState,
    THESIS_FILE,
)
from adk.orchestration.planning.change import _spec_findings
from adk.orchestration.verification.failure_kinds import (
    is_mechanical_failure,
    _issue_signature,
    _issue_category,
    HARNESS_ENFORCED_CATEGORIES,
    UNCLASSIFIED_CATEGORY,
    _collect_report_issues,
)


class RepairMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _planned_interface(self, modules: list[str]) -> str:
        """The full planned interfaces (annotations and docstrings) of the modules a test review involves: the
        module that fails and the one the test is for."""
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        return labelled(planned_interfaces(self._project_h(), blueprint), modules)

    def _repair_task(
        self,
        state: _RunState,
        task: dict[str, Any],
        report: dict[str, Any],
        node_id: str,
        node_file: str,
    ) -> dict[str, Any]:
        """W3(FAIL) -> fast fix by the file's author (twice, no W4/W1) -> one W4 (pattern-gated). A task still failing
        after that fails its vertex, which the re-plan takes; the queue moves on (Audit IV §IV.7 pkt 6, §LX)."""
        t_id = str(task.get("task_id", "T1"))
        t_desc = str(task.get("description", texts.NO_DESCRIPTION))
        task["repair_attempts"] = 0
        while report["status"] != "PASS" and task["repair_attempts"] < state.max_retries:
            task["status"] = "FAILED"
            write_json_state(self.task_queue_path, state.tasks)
            task["repair_attempts"] += 1
            attempt = int(task["repair_attempts"])
            state.replan_count += 1

            # The author of the file named in the findings (node `last_writer`), not the agent of this task:
            # a coder's task failing on a wrong test must discipline the tester (R5).
            failed_agent = str(report.get("failed_agent") or task.get("assigned_agent", "seed_coder"))
            failed_file = str(report.get("failed_file") or node_file)
            # The arbiter's verdict on the failure that came back (§LXVII.9 N2/N4): the next attempt goes to the file it
            # blamed, and the evolution learns from that author, not from the one the verdict named.
            arbiter = task.pop("arbiter", None) or {}
            if arbiter.get("file"):
                failed_file = str(arbiter["file"])
                h_now = self._project_h()
                owner = h_now.owner_of(failed_file) if h_now is not None else None
                author = h_now.vertices[owner].last_writer if owner is not None else None
                failed_agent = _agent_for_path(failed_file) if is_test_file(failed_file) else str((author or {}).get("agent") or _agent_for_path(failed_file))
            plan_blamed = arbiter.get("decision") == "AMEND"
            state.agent_failures[failed_agent] = state.agent_failures.get(failed_agent, 0) + 1
            cycle_trace: dict[str, Any] = {
                "cycle_number": state.replan_count,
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

            issues_list = _collect_report_issues(report)
            issues_summary = "; ".join(_fit_items(issues_list)) if issues_list else "Usterka weryfikacji warstwy 3"
            category = _issue_category(issues_list)
            hits = state.category_hits.setdefault((failed_agent, category), {})
            hits.setdefault(t_id, (issues_list[0] if issues_list else issues_summary)[:400])
            self._log_failure_category(state.replan_count, failed_agent, category, t_id)
            signature = _issue_signature({"issues": issues_list})
            if signature and (known := state.harness_bugs.get(signature)) is not None:
                # The same defect of the harness, reported already: no prompt and no repair of this task changes it.
                task["harness_bug"] = known
                self.logger.log_event("HARNESS_BUG_KNOWN", task_id=t_id, node=node_id, reported_by=known.get("task_id"))
                print(f"  [ZNANY BŁĄD HARNESSU] {t_id}: ten sam błąd zgłoszono już w {known.get('task_id')}; bez napraw.", flush=True)
                cycle_trace["w4_action"] = "KNOWN_HARNESS_BUG"
                state.architecture_cycles.append(cycle_trace)
                break
            h = self._project_h()
            produced_by = self._repair_target(failed_file)
            review = (
                _test_to_review(h, produced_by, self.__dict__.setdefault("_reviewed_tests", set()), self.__dict__.setdefault("_pending_review", set()))
                if h is not None else None
            )
            fast = attempt <= FAST_REPAIR_ATTEMPTS or review or bool(arbiter)
            if fast and not plan_blamed and self._new_pattern(state, failed_agent, category, hits):
                # E1 (§LVII.5): the pattern is judged when it appears, not only once a task has used up its fast
                # repairs. 03 of 4.12 repaired every task fast and never asked the architect, with `run:TypeError` and
                # `pytest:assert` of the coder in four tasks each. The repair goes on the fast path either way.
                print(f"  [WARSTWA 4: WZORZEC PRZY SZYBKIEJ NAPRAWIE] {failed_agent}: '{category}' w {len(hits)} zadaniach", flush=True)
                evo_res = self._evolve_on_pattern(state, task, node_id, failed_agent, failed_file, category, hits, issues_list)
                if evo_res.get("action") == "REPORT_HARNESS_BUG":
                    task["harness_bug"] = self._remember_harness_bug(state, signature, evo_res.get("details", {}), t_id)
            if fast:
                # Fast path: the findings are deterministic and self-describing (syntax, import, ruff, pytest,
                # contracts), so the author of the failed file gets them verbatim, right away, with no planner
                # and no evolution in between. 2026-11-13: that detour cost ~1.5 min per failure.
                # A derived artifact (CSV, figure) is repaired through its producer: on 2026-11-14 agents were
                # sent to "fix" figures/comparison.pdf and results.csv, files no one can edit.
                fast_target = review or self._repair_target(failed_file)
                # A chapter's repair is that chapter's task: aimed at thesis.md it lost `chapter` from its payload and
                # the writer had to guess the chapter from `task_context` (the recorded run of 03, 30.11).
                if fast_target == THESIS_FILE and str(node_id).startswith(f"{THESIS_FILE}#ch"):
                    fast_target = str(node_id)
                if review:  # once per (module, test, version of σ) and not counted against the repair budget
                    self._reviewed_tests.add((produced_by, review))
                    self._pending_review.discard((produced_by, review))
                    task["repair_attempts"] = attempt - 1
                    self.logger.log_event("TEST_REVIEW", task_id=t_id, module=produced_by, test=review)
                # §LXXIII.3: the last repair left the same error: the other side of the failing call, when it is a module.
                sides = task.pop("stuck_sides", None)
                other = next((s["file"] for s in sides or [] if s["file"] != fast_target), None)
                if other and not review and not is_test_file(other) and h is not None and (o := h.owner_of(other)) is not None \
                        and h.vertices[o].kind in ("code", "entry"):
                    fast_target = other
                if fast_target != failed_file:
                    owner = h.owner_of(fast_target) if h is not None else None
                    author = h.vertices[owner].last_writer if owner is not None else None
                    failed_agent = _agent_for_path(fast_target) if is_test_file(fast_target) else str((author or {}).get("agent") or _agent_for_path(fast_target))
                # Controlled change of the plan (Audit VII B4): the same breach of σ again on the same vertex means
                # the specification may be what is wrong. The
                # planner decides before the next attempt: amend the interface, or keep it and the coder goes on.
                self._amend_spec_if_wrong(failed_file, issues_list, t_id)
                # The repair names the symbols to change and each error with its line of code (§XI B1-B2): on
                # 2026-11-18 three repairs of config.py changed other symbols than the one with the error.
                # A code auditor's finding about another file is not this author's to fix: the tester got "change
                # run_grid_search in experiment.py" beside its own test's finding (01 of 9.12, §LXVI H5). It stays in
                # the verdict and comes back to its file's author at the next attempt.
                own_issues = [i for i in issues_list if audited_file(i) in (None, fast_target)] or issues_list
                findings = repair_findings(
                    own_issues, self.workspace_dir, lambda rel: importable_names(h, rel, available_package_imports()),
                    lambda rel: own_declarations(h, rel),
                )
                focus = focus_symbols(findings, fast_target)
                notes = [str(f) for f in findings]
                module = h.tested_module(fast_target) if h is not None and is_test_file(fast_target) else None
                if module and _suspect_test(h, module, fast_target):
                    notes.insert(0, texts.test_contradicts_verified_module(module))  # §XIV Q2
                if review:
                    notes.insert(0, texts.test_review_before_module_repair(
                        produced_by, review, self._planned_interface([produced_by, h.tested_module(review) or ""])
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
                        for src in symbol_sources(self.workspace_dir, x["file"], [x["symbol"]]).values()
                    }
                if focus:
                    fast_task["repair_focus"] = {"file": fast_target, "symbols": symbol_sources(self.workspace_dir, fast_target, focus)}
                # The model follows the vertex, not the attempt number: before, the large model could never take
                # over a fast repair (2026-11-18: 139 of 142 coder calls on the small model).
                fast_tier = select_model_tier(
                    failures=self._vertex_failures(fast_target), kind=self._vertex_kind(fast_target), mechanical=is_mechanical_failure(issues_list),
                )
                print(
                    f"  [WARSTWA 2: SZYBKA NAPRAWA {attempt}/{FAST_REPAIR_ATTEMPTS}] {fast_target} przez '{failed_agent}' "
                    f"(Tier: {fast_tier}), bez W4/W1...",
                    flush=True,
                )
                builder_error: str | None = None
                signature_before = _issue_signature({"issues": issues_list})
                try:
                    self._execute_builder_step(fast_task, model_tier=fast_tier)
                    self._refresh_experiment_after_code(node_id)
                except Exception as exc:
                    # A crashed repair must not look like a completed one: keep it on record.
                    builder_error = texts.fast_repair_exception(fast_task["task_id"], fast_target, exc)
                    print(f"  [OSTRZEŻENIE: BŁĄD SZYBKIEJ NAPRAWY] {builder_error}", flush=True)
                    cycle_trace["builder_error"] = str(exc)
                report = self._run_verification_step(task, include_docs=self.include_docs, is_final_gate=False)
                if builder_error:
                    report["status"] = "FAIL"
                    report["failed_agent"] = report.get("failed_agent") or failed_agent
                    report.setdefault("issues", []).append(builder_error)
                    report.setdefault("errors", []).append(builder_error)
                after = _collect_report_issues(report)
                same_again = report["status"] != "PASS" and bool(signature_before) and _issue_signature({"issues": after}) == signature_before
                if same_again:
                    task["stuck_sides"] = interface_sides(after, self.workspace_dir)
                    self.logger.log_event("REPAIR_STUCK", task_id=t_id, target=fast_target, sides=task["stuck_sides"])
                arbitrable = (
                    same_again and not review and not _spec_findings(after) and not is_mechanical_failure(after)
                    and h is not None and h.owner_of(failed_file) is not None
                    and h.vertices[h.owner_of(failed_file)].kind in ("code", "entry", "test")
                )
                if arbitrable and (verdict := self._arbitrate(failed_file, after, t_id)).get("decision") in ("AMEND", "TEST"):
                    # §LXVII.9 N2: the author's repair changed nothing and the arbiter blamed another artifact (the plan, the
                    # test). One more attempt, at that file (once per module and failure: `_arbitrate` asks once). A `CODE`
                    # verdict stays in the vertex's history for the author; its budget does not change.
                    task["arbiter"] = verdict
                    task["repair_attempts"] = attempt - 1
                elif same_again and not _spec_findings(after) and not review and (
                    h is None or failed_file not in h.vertices  # a vertex keeps its second attempt (§XXVII)
                ):
                    # §XIV Q3: the same error after the author's repair (01: T1 and T2 three times each) — this
                    # author will not fix it here; go straight to the re-plan instead (§LX). Not for a
                    # breach of σ: the next attempt first lets the planner judge the interface (`_amend_spec_if_wrong`),
                    # which the shortcut used to skip.
                    self.logger.log_event("REPAIR_SAME_ERROR", task_id=t_id, target=fast_target, attempt=attempt)
                    task["repair_attempts"] = max(int(task["repair_attempts"]), FAST_REPAIR_ATTEMPTS)
                cycle_trace["w4_action"] = "FAST_FIX"
                cycle_trace["w1_remediation_task_id"] = fast_task["task_id"]
                cycle_trace["w3_post_remediation_status"] = report["status"]
                state.architecture_cycles.append(cycle_trace)
                continue

            # The fast repairs are spent. W4 only for a pattern: the same category of failure of the same agent in at least
            # two different tasks, never for what the harness itself enforces, and once per (agent, category).
            # (The environment is fixed, D1: a missing package is an L1 finding, never an evolution matter.)
            evo_key = (failed_agent, category)
            pattern = len(hits) >= 2
            run_evolution = False
            if not self.enable_layer4:
                pass
            elif evo_key in state.seen_evo:
                cycle_trace["w4_action"] = "SKIPPED_SAME_FAILURE"
                print("  [WARSTWA 4: POMINIĘTA] Ta kategoria błędu tego agenta ma już regułę w tym przebiegu.", flush=True)
                state.repeats_after_evolution[evo_key] = state.repeats_after_evolution.get(evo_key, 0) + 1
                if state.repeats_after_evolution[evo_key] >= 2:
                    # The prompt was already changed for exactly this kind of failure and it is still here: the
                    # defect is not in the agent. Stop spending retries on it and say where to look instead.
                    task["harness_bug"] = self._remember_harness_bug(state, signature, self._report_harness_bug(signature, t_id), t_id)
                    cycle_trace["w4_action"] = "REPORT_HARNESS_BUG"
                    state.architecture_cycles.append(cycle_trace)
                    break
            elif category in HARNESS_ENFORCED_CATEGORIES:
                cycle_trace["w4_action"] = "SKIPPED_HARNESS_ENFORCED"
                print(f"  [WARSTWA 4: POMINIĘTA] Kategorię '{category}' egzekwuje harness; reguła promptu nic tu nie da.", flush=True)
            elif category == UNCLASSIFIED_CATEGORY:
                cycle_trace["w4_action"] = "SKIPPED_UNCLASSIFIED"
                print("  [WARSTWA 4: POMINIĘTA] Nierozpoznany rodzaj błędu; różne porażki to jeszcze nie wzorzec.", flush=True)
            elif not pattern:
                cycle_trace["w4_action"] = "SKIPPED_NO_PATTERN"
                print(f"  [WARSTWA 4: POMINIĘTA] Kategoria '{category}' wystąpiła dotąd w jednym zadaniu; ewolucja czeka na wzorzec.", flush=True)
            else:
                run_evolution = True

            if run_evolution:
                print(
                    f"  [WARSTWA 4: SAMOEWOLUCJA] Uruchomienie Architekta Ewolucji (cykl #{state.replan_count}, agent: {failed_agent}, "
                    f"kategoria: {category} w {len(hits)} zadaniach)...",
                    flush=True,
                )
                evo_res = self._evolve_on_pattern(state, task, node_id, failed_agent, failed_file, category, hits, issues_list)
                cycle_trace["w4_action"] = str(evo_res.get("action") or evo_res.get("decision") or "MUTATE_AGENT")
                if evo_res.get("action") == "REPORT_HARNESS_BUG":
                    task["harness_bug"] = self._remember_harness_bug(state, signature, evo_res.get("details", {}), t_id)
                    state.architecture_cycles.append(cycle_trace)
                    break
                print(f"  [WARSTWA 4 -> DECYZJA] Wykonano akcje ewolucyjna: {cycle_trace['w4_action']}", flush=True)
                # `HITL` was asked and answered inside the step (the answer joined the topic, §LIX.2 pt 5): the repair goes on.

            # §LX.2 pt 2: what the author's repairs did not fix fails its vertex (`_execute_task`), and the re-plan takes
            # it with its history. A cycle of one more repair task, outside H only, ran 0 times in the four runs of 5.12.
            cycle_trace["w1_remediation_task_id"] = "REPLAN"
            state.architecture_cycles.append(cycle_trace)
            break
        return report

    @staticmethod
    def _remember_harness_bug(state: _RunState, signature: str, details: dict[str, Any], task_id: str) -> dict[str, Any]:
        """The report, kept for the run under the failure's signature unless it blames the agent (a wrong result that
        survived evolution is the agent's code: a later task may still get it right)."""
        details = {**details, "task_id": details.get("task_id") or task_id}
        if signature and details.get("source") != "agent":
            state.harness_bugs.setdefault(signature, details)
        return details

    def _new_pattern(self, state: _RunState, failed_agent: str, category: str, hits: dict[str, str]) -> bool:
        """A failure category of one agent in at least two different tasks, not yet evolved in this run, of a kind a
        prompt rule can change (not enforced by the harness, not unclassified)."""
        return (
            self.enable_layer4 and len(hits) >= 2 and (failed_agent, category) not in state.seen_evo
            and category not in HARNESS_ENFORCED_CATEGORIES and category != UNCLASSIFIED_CATEGORY
        )

    def _evolve_on_pattern(
        self, state: _RunState, task: dict[str, Any], node_id: str, failed_agent: str, failed_file: str,
        category: str, hits: dict[str, str], issues_list: list[Any],
    ) -> dict[str, Any]:
        """One call of the Evolution Architect on the pattern (several incidents, different files), not one report."""
        state.seen_evo.add((failed_agent, category))
        evolved = self._run_evolution_step(
            {
                "pattern": {
                    "category": category,
                    "occurrences": len(hits),
                    "tasks": sorted(hits),
                    "examples": list(hits.values())[:3],
                    # What each task works on: a split by role needs to see where the failures concentrate.
                    "roles": {
                        str(t.get("task_id")): role
                        for t in state.tasks
                        if t.get("task_id") in hits and (role := self._task_role(t))
                    },
                    # Every role of this agent so far, with how its tasks went: a split needs roles it does
                    # well beside the ones it fails (30.11: only the failing roles were sent, so no split).
                    "role_record": self._role_record(state, failed_agent),
                },
                "validation_report": {
                    "status": "FAIL",
                    "failed_file": failed_file,
                    "failed_agent": failed_agent,
                    "issues": _fit_items(issues_list)[:3],
                },
                "failed_agent": failed_agent,
                "agent_failure_count": state.agent_failures[failed_agent],
                "cycle_index": state.replan_count,
                "task_id": task.get("task_id"),
                "target_node": node_id,
            },
            tasks_in_memory=state.tasks,
        )
        self._write_ahead(state, task)  # what is being written beside with the old prompt starts again with the new one
        return evolved

    def _role_record(self, state: _RunState, agent: str) -> dict[str, dict[str, int]]:
        """Per task role of `agent`: tasks done at the first try, done after a repair, failed (open tasks are not
        counted). The evidence for a split: roles it fails beside roles it does well."""
        record: dict[str, dict[str, int]] = {}
        for t in state.tasks:
            status = t.get("status")
            if t.get("assigned_agent") != agent or status not in ("DONE", "FAILED") or not (role := self._task_role(t)):
                continue
            outcome = "failed" if status == "FAILED" else "after_repair" if int(t.get("repair_attempts") or 0) else "first_try"
            counts = record.setdefault(role, {"first_try": 0, "after_repair": 0, "failed": 0})
            counts[outcome] += 1
        return record

    def _log_failure_category(self, cycle: int, agent: str, category: str, task_id: str) -> None:
        """Append one failure to `failure_ledger.json[category_log]`: the data the prompt consolidation uses to
        tell whether a learned rule lowered the frequency of the failures it was written for (§IV.6.3 D)."""
        ledger = read_json_state(self.failure_ledger_path) if self.failure_ledger_path.exists() else {"failures": []}
        ledger.setdefault("category_log", []).append(
            {"cycle": cycle, "agent": agent, "category": category, "task_id": task_id}
        )
        write_json_state(self.failure_ledger_path, ledger)
