"""Layer 3, the verdict of a failed verification: the file the findings name and its author. Split from `step.py`
(§XLVIII); the rules are those of R4 pt 3, R5, §XIV Q2, §XXXI P1 and §XLVII H7."""

from __future__ import annotations

from typing import Any

from adk.orchestration.agent_texts import FIGURES_BROKEN, FIGURES_UNREADABLE
from adk.orchestration.building.plan_facts import plan_setting
from adk.core.models import read_json_state
from adk.core.workspace_files import is_test_file
from adk.hypergraph import Hypergraph
from adk.orchestration.verification.code_audit import audited_file
from adk.orchestration.common import THESIS_FILE, _agent_for_path
from adk.orchestration.verification.attribution import (
    _NO_ATTRIBUTE,
    _neighbour_behind_plan,
    _pytest_culprits,
    _suspect_test,
    _traceback_culprit,
)
from adk.tools.building.experiment_runner import EXPERIMENT_TIMED_OUT


def _supervisor_pass(sup: dict[str, Any]) -> bool:
    return sup.get("status") in ("PASS", "SKIPPED_OUT_OF_EDGE_SCOPE")


class VerdictMixin:
    """Part of NeuroSymbolicOrchestrator (through VerificationMixin); relies on the attributes set in its __init__."""

    def _blame(
        self,
        current_task: dict[str, Any],
        node_path: str,
        *,
        overall_pass: bool,
        is_final_gate: bool,
        h: Hypergraph | None,
        spec_found: list[Any],
        code_audit: dict[str, Any],
        pointer_audit: dict[str, Any],
        test_res: dict[str, Any],
        contract_violations: list[str],
        metric_errors: list[str],
        scope_paths: set[str] | None,
        governs_results: bool,
        declared_entry: str,
    ) -> tuple[str | None, str | None]:
        """(failed file, failed agent) of a verification; (None, None) when it passed."""

        failed_file = None
        failed_agent = None
        if not overall_pass:
            failed_file = next((v.culprit for v in spec_found if v.culprit), None)
            # A code auditor's finding names its file: a test fitted to the code is the tester's. Unparsed, it fell back
            # to the module and its coder, who may not write tests, while the test waited for the module to be verified
            # (01 of 9.12: `test_fits_code` on tests/test_experiment.py failed D1_3, R4_1 and D2_1 and ended the run).
            if failed_file is None:
                failed_file = next((f for i in code_audit.get("issues", []) if (f := audited_file(i))), None)
            for issue in [] if failed_file else code_audit.get("issues", []):
                for culprit, is_code in _pytest_culprits(str(issue)):
                    if is_code and is_test_file(culprit):
                        # Wrong result seen only in the test frame: the unverified one of the pair. A module verified
                        # against σ and a fresh test → the test (§XIV Q2: 01 blamed ttt_agent.py for `0.1 > 0.5`);
                        # otherwise the module under test (the producer of the I bag the test belongs to in H).
                        # A declared attribute missing on the module's object is no opinion of the test: the module.
                        module = h.tested_module(culprit) if h is not None else None
                        if not (module and _suspect_test(h, module, culprit) and not _NO_ATTRIBUTE.search(str(issue))):
                            culprit = module or (node_path if not is_test_file(node_path) else culprit)
                    failed_file = culprit
                    break
                if failed_file:
                    break
            if failed_file is None and self._last_experiment_error and governs_results:
                # A run over the limit is not where its stack stood when the limit came: the workload is set in the
                # parameters module (02 of 7.12: the module in the stack got "cut by 10x" and capped it with `_LOCAL`).
                # A broken figure leaves no traceback: the figures module drew it (the mock of an own project, 22.12).
                module = ""
                if self._last_experiment_error.startswith(EXPERIMENT_TIMED_OUT) and self.blueprint_path.exists():
                    blueprint = read_json_state(self.blueprint_path)
                    module = str(plan_setting(h, blueprint, "parameters"))
                elif self._last_experiment_error.startswith((FIGURES_BROKEN, FIGURES_UNREADABLE)) and h is not None:
                    module = h.plots() or ""
                in_workspace = module and (self.workspace_dir / module).is_file()
                failed_file = module if in_workspace else _traceback_culprit(self._last_experiment_error, self.workspace_dir)
                # What the linter finds in the task's own file comes first: the run of the experiment may be failing in a
                # neighbour because of this very file (§XXXVII.3: nine `F821` in `experiment.py` hid behind a `TypeError`
                # in `trainer.py` and the repair went there).
                lint_named = [p for issue in test_res.get("lint_warnings") or [] for p in self._workspace_paths_in(str(issue))]
                if node_path in lint_named and not is_test_file(node_path):
                    failed_file = node_path
            if failed_file is None and h is not None:
                failed_file = next((t for issue in contract_violations if (t := _neighbour_behind_plan(h, str(issue)))), None)
            if failed_file is None:
                # Pointer findings name the code file a pointer aims at, but the pointer is the writer's (X6).
                named = [
                    p
                    for issue in [*code_audit.get("issues", []), *contract_violations]
                    for p in self._workspace_paths_in(str(issue))
                ]
                failed_file = next((p for p in named if scope_paths is None or p in scope_paths), None)
                if failed_file is None and metric_errors and _supervisor_pass(code_audit) and _supervisor_pass(pointer_audit):
                    failed_file = declared_entry.partition(":")[0] or None  # results lack a metric: the experiment's
                if failed_file is None and is_final_gate and _supervisor_pass(code_audit) and not _supervisor_pass(pointer_audit):
                    # A finding about the document (missing chapters, pointers) is the thesis's, not the code of the task
                    # the gate happens to follow (2026-11-21, 01: figures.py was marked failed for missing chapters).
                    failed_file = THESIS_FILE
                failed_file = failed_file or node_path
            owner = h.owner_of(str(failed_file)) if h is not None else None
            author = h.vertices[owner].last_writer if owner is not None else None
            failed_agent = (author or {}).get("agent") or current_task.get("assigned_agent")
            # A test is the tester's whatever its last writer was: the coder may not write it, so a repair sent to the
            # coder is refused every time (§XXXI P1, 01 of 2026-11-25: `D1_1_FIX2`, `R4_1_FIX1/2`, the tester never asked).
            # A document is the writer's: the thesis has no vertex of its own, so the agent of the task the gate
            # followed was blamed (03 of 30.11: `seed_coder` for TYPED_PROJECT_NUMBER in thesis.md, §XLVII H7).
            if failed_agent == "harness" or is_test_file(str(failed_file)) or str(failed_file).endswith((".md", ".tex")):
                failed_agent = _agent_for_path(str(failed_file))
        return failed_file, failed_agent
