"""Controlled change of the plan during a run (Audit VII B4): when the same breach of σ comes back on one vertex,
the planner judges the specification, not the coder's next attempt. The plan stays the source of truth: it changes
only here (or by a builder's explicit `contract_change`), every change is validated like the plan itself, logged
as `SPEC_AMENDED`, and a name other modules use is never removed."""

from __future__ import annotations

import ast
import difflib
import re
from typing import Any

from adk.orchestration.building.plan_facts import planned_interfaces
from adk.core.models import read_json_state
from adk.core.workspace_files import marked_results
from adk.orchestration import agent_texts as texts
from adk.hypergraph import code_violations, save
from adk.hypergraph.build import spec_from_stub
from adk.hypergraph.model import module_import_path
from adk.orchestration.planning.spec import factor_problems
from adk.tools.verification.hypothesis import hypothesis_methods

# Findings that compare the workspace with σ: when one of them repeats, σ itself may be wrong.
_SPEC_RULES = ("API_MISSING", "API_KIND", "API_SIGNATURE", "TEST_OUTSIDE_SPEC", "IMPORT_OUTSIDE_SPEC", "TYPE_ERROR")
_FINDING = re.compile(rf"\b({'|'.join(_SPEC_RULES)}) \[([^\]]+)\]")
AMENDMENTS_PER_MODULE = 2  # per run: after that the module's tasks fail as gaps, the plan is not rewritten forever
ARBITER_FILE_CHARS = 12000  # a test or an implementation shown to the arbiter


def _spec_findings(issues: list[Any]) -> set[tuple[str, str]]:
    return {(m.group(1), m.group(2)) for issue in issues for m in _FINDING.finditer(str(issue))}


def _returns(source: str) -> dict[str, str]:
    """Return annotations of the public functions and methods of an interface source."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    found: dict[str, str] = {}
    for node in tree.body:
        funcs = [node] if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) else []
        owner = ""
        if isinstance(node, ast.ClassDef):
            owner, funcs = f"{node.name}.", [n for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        for f in funcs:
            if not f.name.startswith("_") or f.name == "__init__":
                found[owner + f.name] = ast.unparse(f.returns) if f.returns else ""
    return found


def _contract_changed(old_spec: dict[str, Any], new_spec: dict[str, Any], old_source: str, new_source: str) -> bool:
    """A change of the call contract (symbols, parameters, return annotations); a new docstring alone is not one."""
    return old_spec.get("symbols") != new_spec.get("symbols") or _returns(old_source) != _returns(new_source)


_READS = re.compile(r"TEST_OUTSIDE_SPEC \[[^\]]+\]: reads (.+?), which the interface does not declare")


def _typos(issues: list[Any], interface: str) -> list[str]:
    """`read (did you mean declared?)` for every undeclared name a test reads that is a near miss of a name the
    interface has (any identifier in its source: parameters and `self.x` count)."""
    try:
        tree = ast.parse(interface)
    except SyntaxError:
        return []
    known = {getattr(n, attr) for n in ast.walk(tree) for attr in ("id", "attr", "arg", "name") if isinstance(getattr(n, attr, None), str)}
    found: list[str] = []
    for m in (m for issue in issues for m in _READS.finditer(str(issue))):
        for read in (r.strip() for r in m.group(1).split(",")):
            last = read.rsplit(".", 1)[-1]
            close = [c for c in difflib.get_close_matches(last, known, n=1, cutoff=0.75) if c != last]
            if close and f"{read} (did you mean `{close[0]}`?)" not in found:
                found.append(f"{read} (did you mean `{close[0]}`?)")
    return found


class PlanChangeMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _amend_spec_if_wrong(self, failed_file: str, issues: list[Any], task_id: str) -> bool:
        """Ask the planner to judge σ when a breach of it repeats on the same vertex. True when σ was amended."""
        h = self._project_h()
        if h is None:
            return False
        now = _spec_findings(issues)
        owner = h.owner_of(failed_file)
        history = h.vertices[owner].history if owner is not None else []
        before = _spec_findings([i for entry in history[:-1] for i in entry.get("issues", [])])
        repeated = now & before
        if not repeated:
            return False
        rule, where = sorted(repeated)[0]
        # The interface to judge: the module itself, or for a test the module it tests.
        module = h.tested_module(where) if where in h.vertices and h.vertices[where].kind == "test" else where
        if f"I:{module}" not in h.edges:
            return False
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        interfaces = planned_interfaces(h, blueprint)
        typos = _typos(issues, interfaces.get(module, "")) if rule == "TEST_OUTSIDE_SPEC" else []
        if typos:
            # A test misspelling a declared name is the test's error, not a gap in σ (2026-11-20, 02: `no_std` for
            # `noise_std` became an alias in the interface). Nothing to ask the planner.
            h.vertices[owner or module].history.append({"task_id": "PLAN", "issues": [texts.test_name_typo(typos)]})
            save(h, self.hypergraph_path)
            self.logger.log_event("SPEC_KEPT", module=module, rule=rule, task_id=task_id, reason=f"typo: {typos}")
            return False
        counts = self.__dict__.setdefault("_amendments", {})
        if counts.get(module, 0) >= AMENDMENTS_PER_MODULE:
            return False
        counts[module] = counts.get(module, 0) + 1
        users = {
            e.id.removeprefix("I:"): e.spec.get("uses", {}).get(module, [])
            for e in h.edges.values()
            if e.type == "I" and module in e.spec.get("uses", {})
        }
        implementation = (self.workspace_dir / module).read_text(encoding="utf-8", errors="replace") if (self.workspace_dir / module).is_file() else ""
        answer = self._call_agent(
            self.agents_dir / "planning" / "plan_change_guard.md",
            {
                "module": module,
                "interface": interfaces.get(module, ""),
                "repeated_findings": [str(i) for i in issues if any(f"{r} [" in str(i) for r, _ in repeated)][:4],
                "previous_attempts": history,
                # F1: every refusal of this module by rule, not only the last two (01 of 4.12: `SPEC_KEPT` twice).
                "rejected_writes": self._rejected_writes(owner or module),
                "used_by": users,
                "implementation": implementation,
            },
            model_tier="LRM",
            provider=self.provider,
        )
        if answer.get("status") != "ok":
            # No verdict is no "kept by the planner": the next attempt is not told the interface stands, and the
            # question may be asked again.
            counts[module] -= 1
            self.logger.log_event("SPEC_GUARD_UNANSWERED", module=module, rule=rule, task_id=task_id, error=answer.get("error"))
            return False
        output = answer.get("output")
        output = output if isinstance(output, dict) else {}
        reason = str(output.get("reason") or "")
        if str(output.get("decision") or "").upper() != "AMEND" or not str(output.get("interface") or "").strip():
            # The next attempt sees the verdict: the interface stands, and why the implementation misses it.
            h.vertices[owner or module].history.append({"task_id": "PLAN", "issues": [f"Interface of {module} kept by the planner: {reason}"]})
            save(h, self.hypergraph_path)
            self.logger.log_event("SPEC_KEPT", module=module, rule=rule, task_id=task_id, reason=reason)
            return False
        refused = self._apply_amendment(module, str(output["interface"]), interfaces, blueprint, users)
        if refused:
            self.logger.log_event("SPEC_AMEND_REJECTED", module=module, task_id=task_id, violations=refused)
            return False
        h.vertices[owner or module].history.append({"task_id": "PLAN", "issues": [f"Interface of {module} amended by the planner: {reason}"]})
        save(h, self.hypergraph_path)
        self.logger.log_event("SPEC_AMENDED", module=module, rule=rule, task_id=task_id, reason=reason)
        print(f"  [PLAN ZMIENIONY] Interfejs {module} poprawiony przez planistę: {reason[:200]}", flush=True)
        return True

    def _arbitrate(self, failed_file: str, issues: list[Any], task_id: str) -> dict[str, str]:
        """The same failure came back after its author's repair (§LXVII.9 N2): `plan_change_guard`, the judge of σ breaches,
        is asked which artifact is wrong, with the dependencies, the critic's warnings and the test besides.
        `AMEND` changes the plan here (this module's interface or a dependency's); `TEST` and `CODE` return the culprit
        file for the next attempt. Once per (module, failure). {} when not asked or no usable verdict.

        10.12: `N_STATES = 5478` against a base-3 state code (01), a test's hand-computed path cost (03) and a shape the
        plan left open (02) each ended in "same error, stop repairing" with the plan never questioned."""
        h = self._project_h()
        owner = h.owner_of(failed_file) if h is not None else None
        if owner is None:
            return {}
        module = h.tested_module(owner) if h.vertices[owner].kind == "test" else owner
        signature = "\n".join(sorted({str(i)[:120] for i in issues}))
        asked = self.__dict__.setdefault("_arbitrated", set())
        if module is None or f"I:{module}" not in h.edges or (module, signature) in asked:
            return {}
        asked.add((module, signature))
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        interfaces = planned_interfaces(h, blueprint)
        deps = sorted(d for d in h.edges[f"I:{module}"].spec.get("uses", {}) if d in interfaces)
        tests = [t for test in h.tests_of(module) for t in h.files_of(test) if any(t.rsplit("/", 1)[-1] in str(i) for i in issues)]
        warnings = blueprint.get("critic_warnings") or {}

        def _read(rel: str) -> str:
            path = self.workspace_dir / rel
            return path.read_text(encoding="utf-8", errors="replace")[:ARBITER_FILE_CHARS] if path.is_file() else ""

        answer = self._call_agent(
            self.agents_dir / "planning" / "plan_change_guard.md",
            {
                "module": module,
                "interface": interfaces.get(module, ""),
                "dependencies": {d: interfaces[d] for d in deps},
                "critic_warnings": {m: warnings[m] for m in (module, *deps) if warnings.get(m)},
                "repeated_findings": [str(i) for i in issues][:4],
                "test": _read(tests[0]) if tests else "",
                "implementation": _read(module),
                "previous_attempts": h.vertices[owner].history[-6:],
                "used_by": {
                    e.id.removeprefix("I:"): e.spec.get("uses", {}).get(module, [])
                    for e in h.edges.values()
                    if e.type == "I" and module in e.spec.get("uses", {})
                },
                "rejected_writes": self._rejected_writes(owner),
            },
            model_tier="LRM",
            provider=self.provider,
        )
        output = answer.get("output") if answer.get("status") == "ok" else None
        output = output if isinstance(output, dict) else {}
        decision = str(output.get("decision") or "").upper().replace("KEEP", "CODE")  # KEEP: the interface stands
        reason = str(output.get("reason") or "")
        if decision not in ("AMEND", "TEST", "CODE"):
            self.logger.log_event("ARBITER_UNANSWERED", module=module, task_id=task_id, error=answer.get("error"))
            return {}
        self.logger.log_event("ARBITER_VERDICT", module=module, decision=decision, task_id=task_id, reason=reason)
        print(f"  [ARBITER] {module}: {decision} — {reason[:200]}", flush=True)
        if decision == "TEST":
            if not tests:
                return {}
            h.vertices[owner].history.append({"task_id": "ARBITER", "issues": [texts.arbiter_blames_test(tests[0], reason)]})
            save(h, self.hypergraph_path)
            return {"decision": "TEST", "file": tests[0], "reason": reason}
        if decision == "CODE":
            h.vertices[owner].history.append({"task_id": "ARBITER", "issues": [texts.arbiter_blames_code(module, reason)]})
            save(h, self.hypergraph_path)
            return {"decision": "CODE", "file": module, "reason": reason}
        target = str(output.get("module") or module)
        counts = self.__dict__.setdefault("_amendments", {})
        if target not in (module, *deps) or not str(output.get("interface") or "").strip() or counts.get(target, 0) >= AMENDMENTS_PER_MODULE:
            self.logger.log_event("SPEC_AMEND_REJECTED", module=target, task_id=task_id, violations=["not an amendable module or no interface"])
            return {}
        users = {
            e.id.removeprefix("I:"): e.spec.get("uses", {}).get(target, [])
            for e in h.edges.values()
            if e.type == "I" and target in e.spec.get("uses", {})
        }
        refused = self._apply_amendment(target, str(output["interface"]), interfaces, blueprint, users)
        if refused:
            self.logger.log_event("SPEC_AMEND_REJECTED", module=target, task_id=task_id, violations=refused)
            return {}
        counts[target] = counts.get(target, 0) + 1
        h = self._project_h()
        h.vertices[owner].history.append({"task_id": "ARBITER", "issues": [f"Interface of {target} amended by the arbiter: {reason}"]})
        save(h, self.hypergraph_path)
        self.logger.log_event("SPEC_AMENDED", module=target, rule="ARBITER", task_id=task_id, reason=reason)
        print(f"  [PLAN ZMIENIONY] Interfejs {target} poprawiony przez arbitra: {reason[:200]}", flush=True)
        return {"decision": "AMEND", "file": target, "reason": reason}  # a dependency amended: its author goes next

    def _reopen_test_review(self, h: Any, module: str) -> None:
        """σ of `module` changed in substance: its tests were written against the old interface. Each may be reviewed
        once more (for this version of σ) when the module fails on it; the reviewed mark of the old version goes."""
        reviewed = self.__dict__.setdefault("_reviewed_tests", set())
        pending = self.__dict__.setdefault("_pending_review", set())
        for test in h.tests_of(module):
            reviewed.discard((module, test))
            pending.add((module, test))

    def _apply_amendment(
        self, module: str, source: str, interfaces: dict[str, str], blueprint: dict[str, Any], users: dict[str, list[str]]
    ) -> list[str]:
        """Validate the new interface like the plan (stubs import, entrypoint) and apply it to σ and the
        blueprint. Returns the reasons it was refused."""
        h = self._project_h()
        candidate = {**interfaces, module: source}
        # The numbers of the amended module only: the others passed the plan or are given code it kept (13.12, 03 of
        # 12.12: `math.sqrt(2.0)` in the benchmark's `core.py` would refuse every amendment of any module).
        violations = [str(v) for v in code_violations(
            candidate, str(blueprint.get("entrypoint") or ""), str(blueprint.get("plots") or ""), blueprint.get("metrics"),
            hypothesis_methods(blueprint.get("hypothesis")), kept=set(candidate) - {module}, own=self._author_sources(),
        )[1] if v.rule != "SETTING_UNREAD"]  # a plan-wide finding: the fusion of the plan judges it
        modules = {module_import_path(e.id.removeprefix("I:")): e.id.removeprefix("I:") for e in h.edges.values() if e.type == "I"}
        try:
            new = spec_from_stub(module, source, modules)
        except SyntaxError as exc:
            return [f"INTERFACE_DOES_NOT_PARSE: {exc}"]
        violations += [
            f"{user} uses {name} from {module}; the amendment removes it"
            for user, names in users.items()
            for name in names
            if name not in new["symbols"] and name != "*"
        ]
        if module == str(blueprint.get("parameters") or ""):
            violations += factor_problems(source, bool(marked_results(self.workspace_dir)))  # an amendment keeps the design checkable (§LXXIII.7)
        if violations:
            return violations
        edge = h.edges[f"I:{module}"]
        if _contract_changed(edge.spec, new, interfaces.get(module, ""), source):
            self._reopen_test_review(h, module)
        blueprint["interfaces"] = candidate
        self._set_interface(h, module, source, blueprint)  # σ, its users and the blueprint's copy (§LXVI H1)
        # A new contract starts the small model again (§XXIX D6): the failures counted against the old one say nothing
        # about it. This is the only way in for `SPEC_AMENDED` and for an interface the re-plan changes.
        for vertex in (module, *h.tests_of(module)):
            h.vertices[vertex].failures = 0
        return []
