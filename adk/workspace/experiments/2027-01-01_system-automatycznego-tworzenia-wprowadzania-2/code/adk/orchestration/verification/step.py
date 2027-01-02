"""Layer 3: verification of a task — code checks, the verdict and the report. The document part is in
`document_audit.py`, the culprit of a failure in `verdict.py` (§XLVIII)."""

from __future__ import annotations

import csv
from pathlib import Path
from typing import Any

from adk.orchestration.building.plan_facts import plan_setting
from adk.core.workspace_files import RESULTS_FILE, is_test_file
from adk.orchestration.verification.attribution import _traceback_files
from adk.orchestration import agent_texts as texts
from adk.orchestration.verification.code_audit import CodeAuditMixin, audited_file
from adk.orchestration.verification.document_audit import DocumentAuditMixin
from adk.orchestration.verification.verdict import VerdictMixin, _supervisor_pass
from adk.core.models import ValidationReport, read_json_state, write_json_state
from adk.hypergraph import Hypergraph
from adk.hypergraph.factors import factors_of, missing_levels
from adk.tools.verification import (
    check_entrypoint_parameters,
    check_parameter_closure,
    iter_workspace_python_files,
    run_isolated_tests,
)
from adk.tools.verification.contract_check import check_import_contract
from adk.tools.verification.type_check import check_types
from adk.orchestration.common import (
    THESIS_FILE,
    _clip_log,
    _declared_methods_not_measured,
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
    files = {p for p in candidates if p.endswith(".py") and not is_test_file(p)}
    tests = {p for p in candidates if p.endswith(".py") and is_test_file(p)}
    return {"files": sorted(files), "tests": sorted(tests)}


class VerificationMixin(CodeAuditMixin, DocumentAuditMixin, VerdictMixin):
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _verification_scope(self, node_path: str, written: set[str], h: Hypergraph | None) -> dict[str, list[str]]:
        """What a task's verification reads, from H; a run without H's choices (`benchmarks.ablation`) reads everything."""
        return _task_scope(node_path, written, h)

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
        planned = h.planned_python() if h is not None else set()
        theirs = self._untouched_author_code()  # judged only by a task on it
        scope = self._verification_scope(node_path, written, h) if not is_final_gate and code_checked else None
        scope_paths = None if scope is None else set(scope["files"]) | set(scope["tests"])

        if code_checked:
            test_res = run_isolated_tests(
                self.workspace_dir,
                verification_dir=self.adk_root / "tools" / "verification",
                scope=scope,
                planned=planned,
                skip=theirs,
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
        declared_entry = str(plan_setting(h, blueprint_now, "entrypoint"))
        contract_violations: list[str] = []
        if code_checked:
            ws_root = self.workspace_dir.resolve()
            import_checked = (
                scope["files"]
                if scope is not None
                else [p.relative_to(ws_root).as_posix() for p in iter_workspace_python_files(self.workspace_dir, planned, theirs) if not is_test_file(p.name)]
            )
            for rel in import_checked:
                contract_violations += check_import_contract(self.workspace_dir, rel)
            if scope_paths is None or declared_entry.partition(":")[0] in scope_paths:
                contract_violations += check_entrypoint_parameters(self.workspace_dir, declared_entry or None)
        # Breaches of σ name their culprit exactly (Audit VI A5): they decide who repairs, before any heuristic.
        spec_found = (
            [v for v in self._spec_violations(scope_paths) if scope_paths is not None or v.culprit not in theirs]
            + self._unimplemented(None if is_final_gate else {node_path})
            # The modules against each other's annotations (B1, 7.12): what a name check cannot see.
            + check_types(self.workspace_dir, sorted(scope_paths) if scope_paths is not None else [
                p.relative_to(self.workspace_dir.resolve()).as_posix() for p in iter_workspace_python_files(self.workspace_dir, planned, theirs)
            ])
        ) if code_checked else []
        contract_violations += [str(v) for v in spec_found]
        if code_checked:
            test_res["errors"] = self._without_stub_failures(list(test_res.get("errors") or []))
            if not test_res["errors"]:
                test_res["status"] = "PASS"
        declared_metrics = [str(m) for m in plan_setting(h, blueprint_now, "metrics")]
        metric_findings = _declared_vs_measured_metrics(declared_metrics, self.workspace_dir)
        contract_warnings = (
            check_parameter_closure(self.workspace_dir, theirs)
            + list(test_res.get("lint_warnings") or [])
            + metric_findings
            + list(test_res.get("out_of_scope") or [])
        )
        if contract_violations:
            test_res["errors"] = contract_violations + list(test_res.get("errors") or [])
            test_res["status"] = "FAIL"

        # Only attach experiment errors to tasks that govern the results: the results file itself or the entrypoint
        # module that writes it (since U5 no task targets results.csv, so the error reached no one otherwise).
        # The declared figures module (`plots`) runs after the entrypoint, so its failure is its own task's (2026-11-21,
        # 01: DATA_FAILED during R3_1 for figures.py, and the task was verified).
        declared_plots = str(plan_setting(h, blueprint_now, "plots"))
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
            missing += _declared_methods_not_measured((blueprint_now if isinstance(blueprint_now, dict) else {}).get("hypothesis"), self.workspace_dir)
            missing += _levels_not_measured(h, self.workspace_dir)  # every planned level of a factor measured (§LXXIII.7)
            extra = [f for f in metric_findings if f not in missing and f.endswith("not declared in the plan.")] if missing else []
            if missing or (degenerate := _degenerate_metrics(self.workspace_dir, _run_modules(h))):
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
            if degenerate := _degenerate_metrics(self.workspace_dir, _run_modules(h)):
                test_res["errors"] += degenerate
                test_res["status"] = "FAIL"
                self._mark_results("stale", "METRICS_FAILED", only="verified")

        # What the tests cannot see (§LIX.2 pt 3): a module that passed its tests and contracts is read by the code
        # auditor before it is verified; a finding it backs with a function of the file fails the task like a test
        # until a later reading closes it (C), for at most `code_audit.BLOCKING_READINGS` readings (11.12).
        if not is_doc_scope and not is_final_gate and not test_res.get("errors") and test_res.get("status") == "PASS":
            # A test is read with its module (the auditor reads both): a test fitted to the code is written after its
            # module is verified and was read only if the module came back (01 of 9.12, mocks of 10.12, §LXVI.7). A
            # test's task is failed only by findings on the test; the module's own wait for the module's next task.
            tested = h.tested_module(node_path) if h is not None and node_path in h.vertices and h.vertices[node_path].kind == "test" else None
            blocking, audit_warnings = self._code_audit(current_task, tested or node_path, h)  # withdrawn, past the cap, unbacked
            if tested:
                blocking = [b for b in blocking if audited_file(b) == node_path]
            contract_warnings += audit_warnings
            if blocking:
                test_res["errors"] = list(blocking)
                test_res["status"] = "FAIL"

        ref_errors, pointer_audit = self._audit_documents(
            current_task, str(target_node), is_doc_scope=is_doc_scope, is_final_gate=is_final_gate,
            effective_include_docs=effective_include_docs, h=h, blueprint_now=blueprint_now, contract_warnings=contract_warnings,
        )
        if is_doc_scope and not is_final_gate:
            ref_errors = self._settle_chapter_debt(current_task, str(target_node), ref_errors, contract_warnings, h)
            if not ref_errors:  # an author's request is done when the text does what they asked, not only when it passes
                ref_errors = self._author_request_unmet(current_task)
        # A PDF repair is judged by the PDF (G2): 02 of 4.12 passed three `*_PDF` tasks on the chapter checks alone,
        # while LaTeX still failed on the same line, and spent its three queue rebuilds on them.
        if current_task.get("compile_pdf") and (pdf_failure := self._pdf_failure_report()) is not None:
            ref_errors = [*ref_errors, *pdf_failure.get("issues", [texts.PDF_FAILED])]

        # §XI B0: an error is what the harness proved (pytest, ruff, σ, pointers, declared metrics, a code auditor's
        # finding backed by a function of the file). The red team, a model's reading, is heard in the review round
        # (§LX.2 pt 5); on 2026-11-18 it failed all 24 defenses by rewording pytest.
        code_errors = list(dict.fromkeys(str(err) for err in (test_res.get("errors") or [])))
        code_audit = (
            {"status": "FAIL", "issues": code_errors or [texts.contract_mismatch(current_task.get("task_id"), target_node)]}
            if test_res.get("status") == "FAIL" or code_errors
            else {"status": "PASS", "issues": []}
        )
        if is_doc_scope and ref_errors:  # a PDF failure may have joined the pointer compiler's findings above
            pointer_audit = {"status": "FAIL", "issues": list(ref_errors)}

        # Only a declared metric that was never measured blocks; a measured extra one is a warning (it was blocking
        # too, against the docstring of `_declared_vs_measured_metrics`).
        unmeasured = {texts.metric_not_measured(m) for m in declared_metrics}
        metric_errors = [f for f in metric_findings if f in unmeasured] if is_final_gate else []
        if is_final_gate:  # and metrics that measure nothing (§XLII.3.1: 02 defended a method scoring 0 in every run)
            metric_errors += _degenerate_metrics(self.workspace_dir, _run_modules(h))
        # The pre-registration, counted by the harness: what the plan said it would measure (defense only).
        metric_audit = {"status": "FAIL" if metric_errors else "PASS", "issues": metric_errors}

        overall_pass = _supervisor_pass(code_audit) and _supervisor_pass(pointer_audit) and _supervisor_pass(metric_audit)

        # The failed file is the one the findings name (R4 pt 3), and the blamed agent is its author (R5).
        failed_file, failed_agent = self._blame(
            current_task, node_path, overall_pass=overall_pass, is_final_gate=is_final_gate, h=h, spec_found=spec_found,
            code_audit=code_audit, pointer_audit=pointer_audit, test_res=test_res, contract_violations=contract_violations,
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
                "pointer_compiler": pointer_audit,
                "metric_registration": metric_audit,
            },
            summary="All Layer 3 gates passed." if overall_pass else "Layer 3 verification failed.",
        ).to_dict()
        if contract_violations and not overall_pass:
            report["contract_violations"] = contract_violations
        # Non-blocking findings (closure of declared parameters, mechanical lint, a finding the code auditor withdrew): reported,
        # never repaired.
        warnings = list(dict.fromkeys(contract_warnings))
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
            **({"defense": True} if is_final_gate else {}),  # the defense calls no model the viewer could see it by (§LX)
        )
        return report


def _run_modules(h: Hypergraph | None) -> list[str]:
    """The files of the modules the experiment runs (R of H): where a metric that is 0 is looked for."""
    run = h.edges.get("R:run") if h is not None else None
    return [f for m, role in run.members.items() if role in ("P", "C") for f in h.files_of(m)] if h is not None and run is not None else []


def _levels_not_measured(h: Hypergraph | None, workspace_dir: Path) -> list[str]:
    """A level of a factor of the plan (`<KEY>_LEVELS` of the parameters module) with no row in results.csv."""
    path = workspace_dir / RESULTS_FILE
    if h is None or not path.is_file():
        return []
    with path.open(encoding="utf-8", newline="") as handle:
        missing = missing_levels(factors_of(h), list(csv.DictReader(handle)))
    return [texts.levels_not_measured(missing)] if missing else []
