"""The code auditor (§LIX.2 pt 3): what a module's tests cannot see. A module can pass its tests and contracts and still
compute something wrong: a test fitted to the code, a hardcoded result, a swallowed exception, test data in training,
a metric computed other than its name says (04 of 5.12: FedAvg added whole weights as updates, found only by the final
review). The auditor reads a module once its tests pass, before it is verified.

Its findings are opinions until code stands behind them: a known type, and a function that exists in the file named
(the module or one of its tests). Such a finding fails the task like a test and stays open (C, audit of 7.12) until a
later reading of the module closes it: `fixed`, or `withdrawn` with a reason. The next reading gets the open findings
to judge first, so the audit converges instead of drawing a new opinion each round. Before, a vertex was blocked once
per run and its later findings were warnings (§XI B0): 02 of 6.12 lost "F1 is computed with a z-score threshold on
probabilities" that way, and the thesis reported F1 = 0.

It did not converge either (11.12): fedavg.py of 04 got 13 findings in a row, "read mu from the parameters" and "mu
from the parameters breaks FedAvg" by turns, and a quarter of all failed verdicts were the auditor's. So the findings
of a module fail its task for `BLOCKING_READINGS` readings (per planned interface); after that they are still judged,
but as warnings. A `setting_outside_parameters` blocks only where the harness counted a number of the module outside
the parameters: a setting no code reads is a fault of the plan, not of the module (03: core.py and GRID_SIZE)."""

from __future__ import annotations

import ast
import hashlib
import json
import re
from typing import Any

from adk.orchestration.building.plan_facts import plan_setting, planned_interfaces
from adk.core.models import read_json_state
from adk.hypergraph import Hypergraph
from adk.hypergraph.oracles import MAGIC_LISTED, is_stub, magic_numbers
from adk.orchestration import agent_texts as texts
from adk.orchestration.building.interface_view import interface_view
from adk.tools.verification.contract_check import code_reads, workspace_trees

CODE_AUDIT_TYPES = (
    "test_fits_code", "hardcoded_result", "swallowed_error", "test_data_leak", "metric_mismatch", "not_the_planned_method",
    "setting_outside_parameters",
)
AUDIT_SOURCE_CHARS = 12000  # of the module and of each of its tests
BLOCKING_READINGS = 2  # readings of a module, under one planned interface, whose open findings fail its task
_CLOSED = ("fixed", "withdrawn")
_AUDITED_FILE = re.compile(r"^CODE_AUDIT \w+ \[(\S+?\.py) > ")  # `texts.code_audit_finding`


def audited_file(issue: object) -> str | None:
    """The file a code auditor's finding names (the module or one of its tests); None for any other issue."""
    match = _AUDITED_FILE.match(str(issue))
    return match.group(1) if match else None


def defined_functions(source: str) -> set[str]:
    """Functions, classes and methods (`Class.method`, also the bare method name) a file defines."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            names.add(node.name)
        elif isinstance(node, ast.ClassDef):
            names.add(node.name)
            for item in node.body:
                if isinstance(item, (ast.FunctionDef, ast.AsyncFunctionDef)):
                    names |= {item.name, f"{node.name}.{item.name}"}
    return names


def numbers_outside_parameters(source: str) -> list[str]:
    """`line N: value` of the numbers without a name and `line N: NAME = value` of the numeric constants of a module
    that is not the parameters module: facts for the auditor, which judges which of them are settings of the research
    (B2, audit of 7.12: `TUNED_ALPHA = 0.3` in 01's experiment passed every check, a table of board lines was refused)."""
    try:
        tree = ast.parse(source)
        found = magic_numbers(source)
    except SyntaxError:
        return []
    for node in tree.body:
        targets = node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else []
        value = getattr(node, "value", None)
        if isinstance(value, ast.Constant) and isinstance(value.value, (int, float)) and not isinstance(value.value, bool):
            found += [f"line {node.lineno}: {t.id} = {value.value}" for t in targets if isinstance(t, ast.Name) and t.id.lstrip("_").isupper()]
    return found[:MAGIC_LISTED]


def unread_parameters(workspace: Any, parameters: str) -> list[str]:
    """The settings of the parameters module no code of the project reads (a test's read is not the experiment's)."""
    trees = workspace_trees(workspace)
    if parameters not in trees:
        return []
    read = code_reads(trees)
    return [
        t.id for node in trees[parameters].body
        for t in (node.targets if isinstance(node, ast.Assign) else [node.target] if isinstance(node, ast.AnnAssign) else [])
        if isinstance(t, ast.Name) and t.id.isupper() and t.id not in read
    ]


def audit_findings(output: Any, module: str, sources: dict[str, str]) -> list[str]:
    """The findings the harness stands behind: a known type, a problem and its fix, a function the named file defines.
    `sources`: the module and its tests by path. A test fitted to the code is the test's, so it names a test."""
    return [f["text"] for f in _usable_findings(output, module, sources)]


def _usable_findings(output: Any, module: str, sources: dict[str, str]) -> list[dict[str, str]]:
    out = output if isinstance(output, dict) else {}
    found: list[dict[str, str]] = []
    for raw in out.get("findings") or []:
        if not isinstance(raw, dict):
            continue
        kind, file = str(raw.get("type") or ""), str(raw.get("file") or module).replace("\\", "/")
        function = str(raw.get("function") or "").strip()
        problem, fix = str(raw.get("problem") or "").strip(), str(raw.get("fix") or "").strip()
        if kind not in CODE_AUDIT_TYPES or not problem or not fix or file not in sources:
            continue
        if (kind == "test_fits_code") == (file == module) or function not in defined_functions(sources[file]):
            continue
        text = texts.code_audit_finding(kind, file, function, problem, fix)
        if text not in [f["text"] for f in found]:
            found.append({"type": kind, "file": file, "function": function, "problem": problem, "fix": fix, "text": text})
    return found


class CodeAuditMixin:
    """Part of NeuroSymbolicOrchestrator (through VerificationMixin); relies on the attributes set in its __init__."""

    def _code_audit(self, task: dict[str, Any], module: str, h: Hypergraph | None) -> tuple[list[str], list[str]]:
        """(open findings, findings withdrawn now) of the code auditor on a module whose tests and contracts passed.
        A file read before at the same content is not read again: its open findings stand."""
        if h is None or module not in h.vertices or h.vertices[module].kind not in ("code", "entry"):
            return [], []
        path = self.workspace_dir / module
        source = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
        if not source.strip() or is_stub(source):
            return [], []
        tests = {t: (self.workspace_dir / t).read_text(encoding="utf-8", errors="replace") for t in h.tests_of(module) if (self.workspace_dir / t).is_file()}
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        planned = planned_interfaces(h, blueprint).get(module) or ""
        fingerprint = hashlib.sha256("\0".join([planned, source, *(tests[t] for t in sorted(tests))]).encode("utf-8")).hexdigest()
        seen: dict[str, str] = self.__dict__.setdefault("_code_audit_seen", {})
        ledger: dict[str, list[dict[str, str]]] = self.__dict__.setdefault("_code_audit_open", {})
        # Open findings were raised against one version of the planned interface: a new one (amendment, re-plan,
        # redesign) settles them, and the module is read afresh against it. 01 of 9.12 kept "the plan says
        # 'alpha=0.1;gamma=0.9'" open through two redesigns that no longer said so, and the findings only grew.
        plan = hashlib.sha256(planned.encode("utf-8")).hexdigest()[:16]
        plans: dict[str, str] = self.__dict__.setdefault("_code_audit_plan", {})
        readings: dict[str, int] = self.__dict__.setdefault("_code_audit_readings", {})
        if plans.get(module, plan) != plan:
            readings[module] = 0
            if ledger.get(module):
                self.logger.log_event("CODE_AUDIT_RESET", task_id=task.get("task_id"), file=module, dropped=[f["text"] for f in ledger[module]])
                ledger[module] = []
        plans[module] = plan
        still = list(ledger.get(module, []))
        if seen.get(module) == fingerprint:
            return self._audit_verdict(module, [f["text"] for f in still], [])
        seen[module] = fingerprint
        parameters = str(plan_setting(h, blueprint, "parameters"))
        numbers = numbers_outside_parameters(source) if module != parameters else []
        unread = unread_parameters(self.workspace_dir, parameters) if parameters else []
        run = h.edges.get("R:run")
        answer = self._call_agent(
            self.agents_dir / "verification" / "code_auditor.md",
            {
                "file": module,
                "source": source[:AUDIT_SOURCE_CHARS],
                "planned_interface": interface_view(planned) if planned else "",
                "tests": {t: s[:AUDIT_SOURCE_CHARS] for t, s in tests.items()},
                **({"experiment_metrics": run.spec.get("metrics", [])} if run is not None and module in run.members else {}),
                **({"parameters_module": parameters} if numbers or unread else {}),
                **({"numbers_outside_parameters": numbers} if numbers else {}),
                **({"unread_parameters": unread} if unread else {}),
                **({"open_findings": [{k: f[k] for k in ("id", "type", "file", "function", "problem", "fix")} for f in still]} if still else {}),
            },
            model_tier="LRM",
            provider=self.provider,
        )
        if answer.get("status") != "ok":
            # Not read is not "nothing found" (A): the module is not verified now and is read again at its next attempt.
            del seen[module]
            self.logger.log_event("CODE_AUDIT_UNANSWERED", task_id=task.get("task_id"), file=module, error=answer.get("error"))
            return [texts.code_audit_unanswered(module), *(f["text"] for f in still)], []
        output = answer.get("output") if isinstance(answer.get("output"), dict) else {}
        verdicts = {
            str(v.get("id")): str(v.get("status") or "").lower()
            for v in output.get("open_findings_status") or [] if isinstance(v, dict)
        }
        withdrawn = [f["text"] for f in still if verdicts.get(f["id"]) == "withdrawn"]
        closed = [f["id"] for f in still if verdicts.get(f["id"]) in _CLOSED]
        still = [f for f in still if f["id"] not in closed]  # an open finding left without a verdict stays open
        numbering = self.__dict__.setdefault("_code_audit_ids", {})
        unbacked: list[str] = []  # a setting the harness counted no number for: the plan's fault, a warning
        for f in _usable_findings(output, module, {module: source, **tests}):
            if f["type"] == "setting_outside_parameters" and not numbers:
                unbacked.append(f["text"])
            elif f["text"] not in [s["text"] for s in still]:
                numbering[module] = numbering.get(module, 0) + 1
                still.append({**f, "id": f"A{numbering[module]}"})
        ledger[module] = still
        if still:
            readings[module] = readings.get(module, 0) + 1
        self.logger.log_event(
            "CODE_AUDITED", task_id=task.get("task_id"), file=module, findings=[f["text"] for f in still], closed=closed, withdrawn=withdrawn,
            open=still, last_id=numbering.get(module, 0), plan=plan, readings=readings.get(module, 0), unbacked=unbacked,
        )
        return self._audit_verdict(module, [f["text"] for f in still], [*withdrawn, *unbacked])

    def _audit_verdict(self, module: str, open_findings: list[str], warnings: list[str]) -> tuple[list[str], list[str]]:
        """(blocking, warnings): the open findings block for the first `BLOCKING_READINGS` readings, then warn."""
        if self.__dict__.get("_code_audit_readings", {}).get(module, 0) > BLOCKING_READINGS:
            return [], [*warnings, *open_findings]
        return open_findings, warnings

    def _restore_code_audit_state(self) -> None:
        """The open findings and their numbering, from the run's history on resume: they lived only in memory, so a
        resumed run read every module afresh and could raise again what an earlier reading had already settled. What
        was read is not restored: every module is read again, with its open findings to judge first."""
        path = self.logger.events_path
        events = [json.loads(line) for line in path.read_text(encoding="utf-8").splitlines() if line.strip()] if path.is_file() else []
        ledger: dict[str, list[dict[str, str]]] = {}
        numbering: dict[str, int] = {}
        plans: dict[str, str] = {}
        readings: dict[str, int] = {}
        for e in events:
            if e.get("event") == "CODE_AUDITED" and isinstance(e.get("open"), list):
                ledger[str(e.get("file"))] = [f for f in e["open"] if isinstance(f, dict)]
                numbering[str(e.get("file"))] = int(e.get("last_id") or 0)
                readings[str(e.get("file"))] = int(e.get("readings") or 0)
                if e.get("plan"):
                    plans[str(e.get("file"))] = str(e["plan"])
            elif e.get("event") == "CODE_AUDIT_RESET":
                ledger[str(e.get("file"))] = []
        self._code_audit_open = {m: f for m, f in ledger.items() if f}
        self._code_audit_ids = numbering
        self._code_audit_plan = plans
        self._code_audit_readings = readings
