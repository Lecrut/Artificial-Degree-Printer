"""The experiment as designed (§LXXIII.7). A change of the code runs the smoke run (`SMOKE_OVERRIDES`); the full run,
whose results the thesis reports, runs once every module of R:run is verified, and its results are judged as a design:
measurements that cannot differ (every method equal, a factor that changes nothing) go to the planner with their
numbers. 01 of 15.12: `episodes_to_threshold` = 200 for every strategy (one ε level, evaluation every 200 episodes),
and the coder was sent to repair code that was right."""

from __future__ import annotations

import ast
import csv
from typing import Any

from adk.core.models import read_json_state
from adk.core.workspace_files import RESULTS_FILE
from adk.hypergraph import save
from adk.hypergraph.factors import factors_of, flat_results
from adk.hypergraph.oracles import run_fingerprint
from adk.orchestration import agent_texts as texts
from adk.orchestration.building.plan_facts import planned_interfaces
from adk.orchestration.planning.change import AMENDMENTS_PER_MODULE


class ExperimentDesignMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _full_experiment_run(self, when_code_verified: bool = True) -> None:
        """The full run when the results are a smoke run's (not `verified`) and, unless the thesis is about to be judged
        (`when_code_verified=False`), every module the experiment runs is verified. A failed full run keeps the smoke
        run's results (`impl`) and is not repeated on the same code."""
        h = self._project_h()
        run = h.edges.get("R:run") if h is not None else None
        if run is None or self._experiment_still_stubbed():
            return
        if all(h.vertices[m].state == "verified" for m, role in run.members.items() if role == "O" and m in h.vertices):
            return
        if when_code_verified and any(h.vertices[m].state != "verified" for m, role in run.members.items() if role in ("P", "C") and m in h.vertices):
            return
        code = run_fingerprint(self.workspace_dir, h)
        if self.__dict__.get("_full_run_failed_on") == code:
            return
        results = self.workspace_dir / RESULTS_FILE
        smoke = results.read_bytes() if results.is_file() else None
        print("  [EKSPERYMENT] pełny przebieg (wyniki pracy)...", flush=True)
        self._refresh_experiment_after_code(str(h.producer("R:run")), full=True)
        if self._last_experiment_error:
            self._full_run_failed_on = code
            if smoke is not None and not results.is_file():
                results.write_bytes(smoke)
            self.logger.log_event("FULL_RUN_FAILED", kept_smoke=smoke is not None)
            return
        self._review_design_of_results()

    def _review_design_of_results(self) -> None:
        """Flat measurements of the full run go to the planner; an amended design runs again (smoke, then full)."""
        h = self._project_h()
        path = self.workspace_dir / RESULTS_FILE
        if h is None or not path.is_file():
            return
        with open(path, encoding="utf-8", newline="") as handle:
            rows = list(csv.DictReader(handle))
        flat = flat_results(factors_of(h), rows)
        if not flat:
            return
        self.logger.log_event("FLAT_RESULTS", findings=flat)
        print(f"  [EKSPERYMENT] {len(flat)} pomiarów bez różnic: decyduje planista", flush=True)
        if self._amend_design(texts.flat_results_for_planner(flat)):
            parameters = str(h.edges["R:run"].spec.get("parameters") or "")
            self._refresh_experiment_after_code(parameters)
            self._full_experiment_run()

    def _amend_design(self, finding: str) -> bool:
        """`plan_change_guard` judges the parameters module on `finding`. An accepted amendment of a module of constants
        is the module (the plan's file, written like its stubs); once per finding, within `AMENDMENTS_PER_MODULE`."""
        h = self._project_h()
        module = str(h.edges["R:run"].spec.get("parameters") or "")
        counts = self.__dict__.setdefault("_amendments", {})
        asked = self.__dict__.setdefault("_design_findings", set())
        if f"I:{module}" not in h.edges or finding in asked or counts.get(module, 0) >= AMENDMENTS_PER_MODULE:
            return False
        asked.add(finding)
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        interfaces = planned_interfaces(h, blueprint)
        users = {
            e.id.removeprefix("I:"): e.spec.get("uses", {}).get(module, [])
            for e in h.edges.values() if e.type == "I" and module in e.spec.get("uses", {})
        }
        path = self.workspace_dir / module
        answer = self._call_agent(
            self.agents_dir / "planning" / "plan_change_guard.md",
            {
                "module": module, "interface": interfaces.get(module, ""), "repeated_findings": [finding],
                "previous_attempts": h.vertices[module].history, "rejected_writes": [], "used_by": users,
                "implementation": path.read_text(encoding="utf-8", errors="replace") if path.is_file() else "",
            },
            model_tier="LRM",
            provider=self.provider,
        )
        output: dict[str, Any] = answer.get("output") if isinstance(answer.get("output"), dict) else {}
        source, reason = str(output.get("interface") or ""), str(output.get("reason") or "")
        if str(output.get("decision") or "").upper() != "AMEND" or not source.strip() or not _constants_only(source):
            self.logger.log_event("SPEC_KEPT", module=module, rule="FLAT_RESULTS", reason=reason or answer.get("error"))
            return False
        if refused := self._apply_amendment(module, source, interfaces, blueprint, users):
            self.logger.log_event("SPEC_AMEND_REJECTED", module=module, rule="FLAT_RESULTS", violations=refused)
            return False
        counts[module] = counts.get(module, 0) + 1
        path.write_text(source, encoding="utf-8")
        h = self._project_h()
        h.vertices[module].history.append({"task_id": "DESIGN", "issues": [f"Interface of {module} amended by the planner: {reason}"]})
        save(h, self.hypergraph_path)
        self.logger.log_event("SPEC_AMENDED", module=module, rule="FLAT_RESULTS", reason=reason)
        print(f"  [PLAN ZMIENIONY] Projekt eksperymentu ({module}): {reason[:200]}", flush=True)
        return True


def _constants_only(source: str) -> bool:
    """A module of constants is its own interface: the harness can write it as the planner amended it."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return False
    return not any(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) for n in tree.body)
