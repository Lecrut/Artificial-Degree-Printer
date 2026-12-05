"""Layer 3: verification of a task — code checks, the verdict and the report. The document part is in
`document_audit.py`, the culprit of a failure in `verdict.py` (§XLVIII)."""

from __future__ import annotations

from typing import Any

from adk.orchestration.verification.attribution import _is_test, _traceback_files
from adk.orchestration import agent_texts as texts
from adk.orchestration.verification.document_audit import DocumentAuditMixin
from adk.orchestration.verification.verdict import VerdictMixin, _supervisor_pass
from adk.core.models import ValidationReport, read_json_state, write_json_state
from adk.hypergraph import Hypergraph
from adk.hypergraph.oracles import figures_magic_numbers as _figures_magic_numbers
from adk.tools.verification import (
    check_entrypoint_parameters,
    check_parameter_closure,
    iter_workspace_python_files,
    run_isolated_tests,
)
from adk.tools.verification.contract_check import check_import_contract
from adk.orchestration.common import (
    THESIS_FILE,
    _clip_log,
    _declared_vs_measured_metrics,
    _degenerate_metrics,
)
from adk.orchestration.verification.failure_kinds import _collect_report_issues
from adk.orchestration.verification.findings import headlines


def _task_scope(node_path: str, written: set[str], h: Hypergraph | None) -> dict[str, list[str]]:
    """Scope of an intermediate task (R4): its file, the files written since the last verification, and from H
    the tests of every module among them (T members of its I bag) and the helper files they own. The whole
    workspace is judged only at the milestones (factual audit, Gate 3); a writer's task is not judged on code."""
    candidates = {node_path, *written}
    if h is not None:
        owners = {h.owner_of(p) for p in candidates} - {None}
        candidates |= {f for v in owners for f in h.files_of(v) if f.endswith(".py")}
        # A test of H the plan has not had written yet (`spec`: after a redesign its file is still the one of the old design)
        # is not judged with the module; the tester's own task, which writes it, puts it in scope (§XXXI P5). A test that
        # `failed` is the tester's until it is rewritten: its old error must not take over a module's task (§XXXVII.3,
        # `D1_10`: the `AssertionError` of `test_trainer.py` from `D1_7` sent the repair of `experiment.py` to the tester).
        candidates |= {
            t for v in owners for t in h.tests_of(v)
            if t in candidates or t not in h.vertices or h.vertices[t].state not in ("spec", "failed")
        }
    files = {p for p in candidates if p.endswith(".py") and not _is_test(p)}
    tests = {p for p in candidates if p.endswith(".py") and _is_test(p)}
    return {"files": sorted(files), "tests": sorted(tests)}


class VerificationMixin(DocumentAuditMixin, VerdictMixin):
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _run_verification_step(
        self,
        current_task: dict[str, Any],
        include_docs: bool | None = None,
        is_final_gate: bool = False,
    ) -> dict[str, Any]:
        """Run Edge-Scoped Layer 3 verification tools and supervisor agents, writing state/validation_report.json."""
        effective_include_docs = self.include_docs if include_docs is None else bool(include_docs)
        h = self._project_h()
        target_node, node_path = self._resolve_target_node(
            str(current_task.get("target_node") or THESIS_FILE), task=current_task, fallback=THESIS_FILE
        )
        current_task["target_node"] = target_node
        active_edges = sorted(h.edges_of(target_node)) if h is not None and target_node in h.vertices else []

        is_doc_scope = is_final_gate or node_path.endswith((".md", ".tex"))
        is_data_scope = (not is_doc_scope) and (
            node_path.endswith(".csv") or (h is not None and h.output_producer(node_path) is not None)
        )

        self.logger.log_step(
            "VERIFICATION",
            f"Weryfikacja zadania {current_task.get('task_id')} na węźle {target_node} ({node_path})",
            {
                "active_edges": active_edges,
                "is_doc_scope": is_doc_scope,
                "is_data_scope": is_data_scope,
                "is_final_gate": is_final_gate,
                "include_docs": effective_include_docs,
            },
        )
        written = set(self._written_since_verification)
        self._written_since_verification = set()
        code_checked = is_final_gate or not is_doc_scope
        scope = _task_scope(node_path, written, h) if not is_final_gate and code_checked else None
        scope_paths = None if scope is None else set(scope["files"]) | set(scope["tests"])

        if code_checked:
            test_res = run_isolated_tests(
                self.workspace_dir,
                verification_dir=self.adk_root / "tools" / "verification",
                scope=scope,
            )
        else:
            test_res = {
                "status": "PASS", "errors": [], "lint_warnings": [], "out_of_scope": [],
                "stdout": texts.DOC_TASK_NO_CODE_CHECK,
            }
        # Hyperedge contract (test <-> module) and the static import contract (L1: names imported from a
        # workspace module exist there, nothing executed): deterministic, precise, listed before pytest's
        # tracebacks. The declared entrypoint must not hide experiment settings in literal defaults.
        blueprint_now = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        declared_entry = str(blueprint_now.get("entrypoint") or "") if isinstance(blueprint_now, dict) else ""
        contract_violations: list[str] = []
        if code_checked:
            ws_root = self.workspace_dir.resolve()
            import_checked = (
                scope["files"]
                if scope is not None
                else [p.relative_to(ws_root).as_posix() for p in iter_workspace_python_files(self.workspace_dir) if not _is_test(p.name)]
            )
            for rel in import_checked:
                contract_violations += check_import_contract(self.workspace_dir, rel)
            if scope_paths is None or declared_entry.partition(":")[0] in scope_paths:
                contract_violations += check_entrypoint_parameters(self.workspace_dir, declared_entry or None)
        # Breaches of σ name their culprit exactly (Audit VI A5): they decide who repairs, before any heuristic.
        spec_found = (
            self._spec_violations(scope_paths)
            + self._unimplemented(None if is_final_gate else {node_path})
        ) if code_checked else []
        if is_final_gate and code_checked:
            spec_found += _figures_magic_numbers(self.workspace_dir, blueprint_now)
        contract_violations += [str(v) for v in spec_found]
        if code_checked:
            test_res["errors"] = self._without_stub_failures(list(test_res.get("errors") or []))
            if not test_res["errors"]:
                test_res["status"] = "PASS"
        declared_metrics = [str(m) for m in (blueprint_now.get("metrics") or [])] if isinstance(blueprint_now, dict) else []
        metric_findings = _declared_vs_measured_metrics(declared_metrics, self.workspace_dir)
        contract_warnings = (
            check_parameter_closure(self.workspace_dir)
            + list(test_res.get("lint_warnings") or [])
            + metric_findings
            + list(test_res.get("out_of_scope") or [])
        )
        if contract_violations:
            test_res["errors"] = contract_violations + list(test_res.get("errors") or [])
            test_res["status"] = "FAIL"
        snapshot = self._collect_workspace_snapshot()
        if scope_paths is not None:
            snapshot["code_files"] = {k: v for k, v in snapshot["code_files"].items() if k in scope_paths}

        # Only attach experiment errors to tasks that govern the results: the results file itself or the entrypoint
        # module that writes it (since U5 no task targets results.csv, so the error reached no one otherwise).
        # The declared figures module (`plots`) runs after the entrypoint, so its failure is its own task's (2026-11-21,
        # 01: DATA_FAILED during R3_1 for figures.py, and the task was verified).
        declared_plots = str(blueprint_now.get("plots") or "") if isinstance(blueprint_now, dict) else ""
        governs_results = is_data_scope or any(
            declared and node_path == declared.partition(":")[0] for declared in (declared_entry, declared_plots)
        )
        # A module the failed run passed through governs it too (§XXXVII.2, 01 of 26.11: `evaluator.py` was changed back to
        # the call that broke the run, and its task was verified with `DATA_FAILED` on record).
        if self._last_experiment_error and (governs_results or node_path in _traceback_files(self._last_experiment_error, self.workspace_dir)):
            governs_results = True
            experiment_err = _clip_log(self._last_experiment_error)
            if experiment_err not in test_res["errors"]:
                test_res["errors"].append(experiment_err)
            test_res["status"] = "FAIL"
        # The entrypoint is judged on its metrics at its own task, not only at Gate 3 (2026-11-23, 01: `mean_td_error`
        # was written as `mean_td_error_final` and two re-plan rounds went to it after everything else was verified).
        if not is_final_gate and declared_entry and node_path == declared_entry.partition(":")[0]:
            missing = [texts.metric_not_measured(m) for m in declared_metrics if texts.metric_not_measured(m) in metric_findings]
            extra = [f for f in metric_findings if f not in missing and f.endswith("not declared in the plan.")] if missing else []
            if missing or (degenerate := _degenerate_metrics(self.workspace_dir)):
                test_res["errors"] += missing + extra + (degenerate if not missing else [])
                test_res["status"] = "FAIL"
                self._mark_results("stale", "METRICS_FAILED", only="verified")  # the file exists but is not what the plan declared (§XXXVII.2)
        # A module the experiment runs is judged on metrics that measure nothing too: the change of 02 (28.11) that
        # turned the proposed method's scores into zeros was in the detector, verified long after the entrypoint (§XLII.3.1).
        # Only results of a run that succeeded are judged: after a failed run the file on disk is what that run rejected
        # (03 of 29.11: `weighted_a_star.py` failed three times on a zero read from a results.csv refused for its rows).
        # The figures only read the results and cannot change them: 01 of 1.12 sent three repairs (`R4_3`, `R5_2`,
        # `R6_2`) to `figures.py` for a `win_rate` of 1.0 ± 0 made by an experiment without an opponent (§LIII S7).
        elif (
            not is_final_gate and not self._last_experiment_error and h is not None
            and node_path != declared_plots.partition(":")[0]
            and (run := h.edges.get("R:run")) is not None and run.members.get(node_path) in ("P", "C")
        ):
            if degenerate := _degenerate_metrics(self.workspace_dir):
                test_res["errors"] += degenerate
                test_res["status"] = "FAIL"
                self._mark_results("stale", "METRICS_FAILED", only="verified")

        if is_doc_scope and not is_final_gate:
            code_audit = {
                "verdict": "PASS",
                "issues": [],
                "status": "PASS",
                "skipped": "is_doc_scope",
            }
        elif not is_final_gate:
            # The findings of py_compile, the import check, ruff, pytest and the contracts are deterministic and
            # already worded for the repair; a model reading them added 41 calls and ~10 min to the 2026-11-13
            # run and nothing to the diagnosis. The LLM auditor stays for the Gate 3 review.
            code_audit = {"verdict": "PASS", "issues": [], "status": "PASS", "skipped": "deterministic_only"}
        else:
            code_audit = self._call_agent(
                self.agents_dir / "verification" / "code_auditor.md",
                {
                    "issues": test_res["errors"],
                    "test_report": test_res,
                    "code_files": snapshot["code_files"],
                },
                model_tier="SML",
                provider=self.provider,
            )["output"]

        ref_errors, symbolic_audit, redteam_audit = self._audit_documents(
            current_task, str(target_node), is_doc_scope=is_doc_scope, is_final_gate=is_final_gate,
            effective_include_docs=effective_include_docs, h=h, blueprint_now=blueprint_now, snapshot=snapshot,
            code_audit=code_audit, declared_metrics=declared_metrics, metric_findings=metric_findings,
            contract_warnings=contract_warnings,
        )
        # A PDF repair is judged by the PDF (G2): 02 of 4.12 passed three `*_PDF` tasks on the chapter checks alone,
        # while LaTeX still failed on the same line, and spent its three queue rebuilds on them.
        if current_task.get("compile_pdf") and (pdf_failure := self._pdf_failure_report()) is not None:
            ref_errors = [*ref_errors, *pdf_failure.get("issues", [texts.PDF_FAILED])]

        # §XI B0: an error is what the harness proved (pytest, ruff, σ, pointers, declared metrics); the
        # opinions of the model auditors are warnings, reported and never repaired. On 2026-11-18 the red team
        # failed all 24 defenses by rewording pytest, and every reworded copy went to the repair as work.
        opinion_warnings: list[str] = []

        def _is_supervisor_pass(sup: dict[str, Any]) -> bool:
            return _supervisor_pass(sup, is_final_gate)

        # Enforce deterministic symbolic ground truth so small LLMs (e.g. gemma4:e2b) cannot ignore
        # real pytest/ruff/ref_compiler errors OR hallucinate failures when all deterministic checks pass.
        # The approval of the defense is counted by the harness below, from the metric errors, and written into the red
        # team's audit; no auditor's own answer decides it, and a field of that name in the answer of the other auditors
        # is nobody's decision (`_is_supervisor_pass` would read it as a veto).
        for audit in (code_audit, symbolic_audit):
            audit.pop("gate_3_approved", None)
        deterministic_code_fail = bool(
            test_res.get("status") == "FAIL" or test_res.get("errors")
        )
        if deterministic_code_fail:
            code_audit["status"] = "FAIL"
            # The errors are pytest's, ruff's and the contracts'; the model auditor's issues become warnings.
            real_errors = list(dict.fromkeys(str(err) for err in (test_res.get("errors") or [])))
            opinion_warnings += [str(i) for i in (code_audit.get("issues") or []) if str(i) not in real_errors]
            code_audit["issues"] = real_errors or [texts.contract_mismatch(current_task.get("task_id"), target_node)]
        elif code_audit.get("status") != "PASS":
            opinion_warnings += [str(i) for i in (code_audit.get("issues") or [])]
            code_audit["status"] = "PASS"
            code_audit["issues"] = []

        if is_doc_scope:
            deterministic_doc_fail = bool(ref_errors)
            if deterministic_doc_fail:
                symbolic_audit["status"] = "FAIL"
                # The errors are the pointer compiler's; the model auditor's issues become warnings.
                opinion_warnings += [str(i) for i in (symbolic_audit.get("issues") or []) if str(i) not in ref_errors]
                symbolic_audit["issues"] = list(ref_errors) or [texts.pointer_mismatch(current_task.get("task_id"), target_node)]
            elif effective_include_docs:
                opinion_warnings += [str(i) for i in (symbolic_audit.get("issues") or [])]
                symbolic_audit["status"] = "PASS"
                symbolic_audit["issues"] = []

        # Only a declared metric that was never measured blocks; a measured extra one is a warning (it was blocking
        # too, against the docstring of `_declared_vs_measured_metrics`).
        unmeasured = {texts.metric_not_measured(m) for m in declared_metrics}
        metric_errors = [f for f in metric_findings if f in unmeasured] if is_final_gate else []
        if is_final_gate:  # and metrics that measure nothing (§XLII.3.1: 02 defended a method scoring 0 in every run)
            metric_errors += _degenerate_metrics(self.workspace_dir)
        if is_final_gate:
            # The defense is blocked by code, pointers (above) and metrics (counted by the harness). The red team does
            # not block it, but it is heard (§XLII.3.7: in 02 of 28.11 it said five times "the proposed method scores 0,
            # the thesis calls it better" and nobody acted): its findings join the next round of the thesis review,
            # which sends a chapter to its writer or a module to a re-plan.
            # They wait for a defense that passes: the next defense overwrote them (the mock of 03, 30.11: the finding
            # of a defense that failed on the figures was never heard). The review clears them once heard.
            waiting = list(getattr(self, "_redteam_findings", []) or [])
            self._redteam_findings = waiting + [f for f in self._usable_redteam_findings(redteam_audit) if f not in waiting]
            opinion_warnings += [str(i) for i in (redteam_audit.get("issues") or [])]
            redteam_audit["issues"] = metric_errors
            redteam_audit["status"] = "FAIL" if metric_errors else "PASS"
            redteam_audit["gate_3_approved"] = not metric_errors

        overall_pass = (
            _is_supervisor_pass(code_audit)
            and _is_supervisor_pass(symbolic_audit)
            and _is_supervisor_pass(redteam_audit)
        )

        # The failed file is the one the findings name (R4 pt 3), and the blamed agent is its author (R5).
        failed_file, failed_agent = self._blame(
            current_task, node_path, overall_pass=overall_pass, is_final_gate=is_final_gate, h=h, spec_found=spec_found,
            code_audit=code_audit, symbolic_audit=symbolic_audit, test_res=test_res, contract_violations=contract_violations,
            metric_errors=metric_errors, scope_paths=scope_paths, governs_results=governs_results, declared_entry=declared_entry,
        )

        report = ValidationReport(
            status="PASS" if overall_pass else "FAIL",
            failed_task_id=None if overall_pass else current_task.get("task_id"),
            failed_node=None if overall_pass else target_node,
            failed_file=failed_file,
            failed_agent=failed_agent,
            supervisors={
                "code_auditor": code_audit,
                "symbolic_auditor": symbolic_audit,
                "redteam_critic_guard": redteam_audit,
            },
            summary="All Layer 3 gates passed." if overall_pass else "Layer 3 verification failed.",
        ).to_dict()
        if contract_violations and not overall_pass:
            report["contract_violations"] = contract_violations
        # Non-blocking findings (closure of declared parameters, mechanical lint, opinions of the model auditors):
        # reported, never repaired.
        warnings = list(dict.fromkeys([*contract_warnings, *opinion_warnings]))
        if warnings:
            report["warnings"] = warnings[:20]

        write_json_state(self.validation_report_path, report)
        issues = _collect_report_issues(report)  # the findings live in the supervisors' sections, not at the top
        if not overall_pass:
            self._remember_verdict(
                (h.owner_of(str(failed_file)) if h is not None and failed_file else None) or failed_file,
                current_task.get("task_id"), issues,
            )
        found = headlines(issues, self.workspace_dir) if not overall_pass else []
        self.logger.log_event(
            "VERDICT", task_id=current_task.get("task_id"), node=target_node, status=report.get("status"),
            failed_file=failed_file, failed_agent=failed_agent, first_issue=(found[0] if found else str(issues[0])[:400]) if issues else None,
            findings=found,
            errors=len(issues) if not overall_pass else 0, warnings=len(warnings),
        )
        return report


