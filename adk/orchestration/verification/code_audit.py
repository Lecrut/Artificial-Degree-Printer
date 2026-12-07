"""The code auditor (§LIX.2 pt 3): what a module's tests cannot see. A module can pass its tests and contracts and still
compute something wrong: a test fitted to the code, a hardcoded result, a swallowed exception, test data in training,
a metric computed other than its name says (04 of 5.12: FedAvg added whole weights as updates, found only by the final
review). The auditor reads a module once its tests pass, before it is verified.

Its findings are opinions until code stands behind them: a known type, and a function that exists in the file named
(the module or one of its tests). Such a finding fails the task like a test; a vertex is blocked once per run, after
that its findings are warnings (§XI B0: 2026-11-18, a blocking model auditor failed 24 defenses by rewording pytest)."""

from __future__ import annotations

import ast
import hashlib
from typing import Any

from adk.core.models import read_json_state
from adk.hypergraph import Hypergraph
from adk.hypergraph.oracles import is_stub
from adk.orchestration import agent_texts as texts
from adk.orchestration.building.interface_view import interface_view

CODE_AUDIT_TYPES = (
    "test_fits_code", "hardcoded_result", "swallowed_error", "test_data_leak", "metric_mismatch", "not_the_planned_method",
)
AUDIT_SOURCE_CHARS = 12000  # of the module and of each of its tests
AUDIT_BLOCKS_PER_VERTEX = 1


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


def audit_findings(output: Any, module: str, sources: dict[str, str]) -> list[str]:
    """The findings the harness stands behind: a known type, a problem and its fix, a function the named file defines.
    `sources`: the module and its tests by path. A test fitted to the code is the test's, so it names a test."""
    out = output if isinstance(output, dict) else {}
    found: list[str] = []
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
        if text not in found:
            found.append(text)
    return found


class CodeAuditMixin:
    """Part of NeuroSymbolicOrchestrator (through VerificationMixin); relies on the attributes set in its __init__."""

    def _code_audit(self, task: dict[str, Any], module: str, h: Hypergraph | None) -> tuple[list[str], list[str]]:
        """(blocking findings, overruled findings) of the code auditor on a module whose tests and contracts passed.
        A file read before at the same content is not read again."""
        if h is None or module not in h.vertices or h.vertices[module].kind not in ("code", "entry"):
            return [], []
        path = self.workspace_dir / module
        source = path.read_text(encoding="utf-8", errors="replace") if path.is_file() else ""
        if not source.strip() or is_stub(source):
            return [], []
        tests = {t: (self.workspace_dir / t).read_text(encoding="utf-8", errors="replace") for t in h.tests_of(module) if (self.workspace_dir / t).is_file()}
        fingerprint = hashlib.sha256("\0".join([source, *(tests[t] for t in sorted(tests))]).encode("utf-8")).hexdigest()
        seen: dict[str, str] = self.__dict__.setdefault("_code_audit_seen", {})
        if seen.get(module) == fingerprint:
            return [], []
        seen[module] = fingerprint
        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        planned = str(((blueprint.get("interfaces") or {}) if isinstance(blueprint, dict) else {}).get(module) or "")
        run = h.edges.get("R:run")
        answer = self._call_agent(
            self.agents_dir / "verification" / "code_auditor.md",
            {
                "file": module,
                "source": source[:AUDIT_SOURCE_CHARS],
                "planned_interface": interface_view(planned) if planned else "",
                "tests": {t: s[:AUDIT_SOURCE_CHARS] for t, s in tests.items()},
                **({"experiment_metrics": run.spec.get("metrics", [])} if run is not None and module in run.members else {}),
            },
            model_tier="LRM",
            provider=self.provider,
        )
        found = audit_findings(answer.get("output") if answer.get("status") == "ok" else None, module, {module: source, **tests})
        blocked: dict[str, int] = self.__dict__.setdefault("_code_audit_blocks", {})
        over = bool(found) and blocked.get(module, 0) >= AUDIT_BLOCKS_PER_VERTEX
        self.logger.log_event("CODE_AUDITED", task_id=task.get("task_id"), file=module, findings=found, overruled=over)
        if not found or over:
            return [], found
        blocked[module] = blocked.get(module, 0) + 1
        return found, []
