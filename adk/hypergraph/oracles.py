"""Deterministic oracles Φ that need execution (Audit VI §VII.12.7). The static part of Φ_I is `observe.diff`."""

from __future__ import annotations

import ast
import hashlib
import os
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path
from typing import Any

from adk.hypergraph.model import Hypergraph, Violation
from adk.tools.verification.contract_check import stub_source

_ALLOWED_ON_STUBS = ("NotImplementedError",)

# §XLI.5 B2: a number in project code is a named module (or class) constant. Whether an agent learns in 10 steps or in
# 10 000 is a decision of the research: it must have a name the thesis can point at and a redesign can change.
_PLAIN_NUMBERS = {0, 1}  # and -1, which is `-` applied to 1
_PLAIN_EXPONENTS = {2, 0.5}
MAGIC_LISTED = 40  # every place in one message: a figures module has dozens, and a short list cost one retry per page


def _is_constant_name(target: ast.AST) -> bool:
    names = [target] if isinstance(target, ast.Name) else list(target.elts) if isinstance(target, ast.Tuple) else []
    return bool(names) and all(isinstance(n, ast.Name) and n.id.isupper() for n in names)


def _name_of(node: ast.AST) -> str:
    """`pi` of `pi`, `np.pi` or `math.pi`; empty for anything else."""
    return node.id if isinstance(node, ast.Name) else node.attr if isinstance(node, ast.Attribute) else ""


def magic_numbers(source: str) -> list[str]:
    """`line N: value` of every number that is not a named constant: allowed are 0, 1, -1, the exponents `** 2` and
    `** 0.5`, `2 * pi`, a number compared with `.ndim`, booleans, and any value assigned to an UPPER_CASE name at module or class level (`SEEDS = [0, 1, 2]`)."""
    nodes = sorted(magic_number_nodes(ast.parse(source)), key=lambda n: (n.lineno, n.col_offset))
    return list(dict.fromkeys(f"line {node.lineno}: {node.value}" for node in nodes))


def magic_number_nodes(tree: ast.Module) -> list[ast.Constant]:
    """The number constants of `tree` that `magic_numbers` reports."""
    exempt: set[int] = set()
    scopes = [tree.body] + [node.body for node in ast.walk(tree) if isinstance(node, ast.ClassDef)]
    for body in scopes:
        for stmt in body:
            targets = stmt.targets if isinstance(stmt, ast.Assign) else [stmt.target] if isinstance(stmt, ast.AnnAssign) else []
            if targets and stmt.value is not None and all(_is_constant_name(t) for t in targets):
                exempt.update(id(n) for n in ast.walk(stmt.value))
    for node in ast.walk(tree):
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Pow) and isinstance(node.right, ast.Constant):
            if node.right.value in _PLAIN_EXPONENTS:
                exempt.add(id(node.right))
        # Mathematics, not a decision of the research (02 of 29.11: 13 of 22 refusals were `x.ndim == 2` and `2 * np.pi`).
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.Mult):
            for number, other in ((node.left, node.right), (node.right, node.left)):
                if isinstance(number, ast.Constant) and number.value == 2 and _name_of(other) == "pi":
                    exempt.add(id(number))
        if isinstance(node, ast.Compare) and any(_name_of(side) == "ndim" for side in (node.left, *node.comparators)):
            exempt.update(id(side) for side in (node.left, *node.comparators) if isinstance(side, ast.Constant))
        # An index picks a position of a structure (`row[2]`, `a[:, 3]`), it is not a value of the research (02 of
        # 5.12: `d[2]` of a tuple stopped the run, §LVIII H1). Slice bounds (`x[:500]`) stay numbers.
        if isinstance(node, ast.Subscript):
            for item in node.slice.elts if isinstance(node.slice, ast.Tuple) else [node.slice]:
                item = item.operand if isinstance(item, ast.UnaryOp) and isinstance(item.op, ast.USub) else item
                if isinstance(item, ast.Constant) and isinstance(item.value, int):
                    exempt.add(id(item))
    found: list[ast.Constant] = []  # `-1` is `USub(1)`: its constant is the plain 1
    for node in ast.walk(tree):
        if not isinstance(node, ast.Constant) or id(node) in exempt:
            continue
        value = node.value
        if isinstance(value, bool) or not isinstance(value, (int, float)) or value in _PLAIN_NUMBERS:
            continue
        found.append(node)
    return found


def _empty_body(node: ast.AST) -> bool:
    """A body of nothing but a docstring, `...`, `pass` or one `raise NotImplementedError`."""
    body = [s for s in node.body if not (isinstance(s, ast.Expr) and isinstance(s.value, ast.Constant)) and not isinstance(s, ast.Pass)]
    return not body or (len(body) == 1 and isinstance(body[0], ast.Raise) and "NotImplementedError" in ast.unparse(body[0]))


def stub_functions(source: str) -> list[str]:
    """Functions and methods (`Class.method`) without an implementation: their body (besides the docstring) is
    empty, `...`, `pass` or only `raise NotImplementedError` (the e2e run: a body of `...` passed as implemented).

    Two designs are not stubs (2026-11-24, 01: `agents.py` was refused nine times for them): an abstract method of a
    base class (an ABC/Protocol, an `@abstractmethod`, or a class another class of the file inherits from), and a
    `pass` body of a method annotated `-> None` in a class that implements another method (a no-op such as
    `RandomAgent.update`). A class of stubs only, and `...`, stay stubs."""
    tree = ast.parse(source)
    classes = [n for n in ast.walk(tree) if isinstance(n, ast.ClassDef)]
    owner = {id(item): cls for cls in classes for item in cls.body}
    inherited = {ast.unparse(b) for cls in classes for b in cls.bases}

    def is_design(node: ast.AST, cls: ast.ClassDef | None) -> bool:
        if cls is None:
            return False
        bases = {ast.unparse(b).rpartition(".")[2] for b in cls.bases}
        if cls.name in inherited or bases & {"ABC", "Protocol"} or any("abstractmethod" in ast.unparse(d) for d in node.decorator_list):
            return True
        no_op = ast.unparse(node.returns) == "None" if node.returns is not None else False
        only_pass = any(isinstance(s, ast.Pass) for s in node.body) and not any(isinstance(s, ast.Raise) for s in node.body)
        siblings = [m for m in cls.body if m is not node and isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef))]
        return no_op and only_pass and any(not _empty_body(m) for m in siblings)

    found: list[str] = []
    for node in ast.walk(tree):
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and _empty_body(node):
            cls = owner.get(id(node))
            if not is_design(node, cls):
                found.append((f"{cls.name}." if cls else "") + node.name)
    return found


def _own_nodes(func: ast.AST) -> list[ast.AST]:
    """Nodes of a function's own body, without nested functions, lambdas and classes (their `return` is theirs)."""
    found: list[ast.AST] = []
    todo = list(getattr(func, "body", []))
    while todo:
        node = todo.pop()
        found.append(node)
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.Lambda, ast.ClassDef)):
            todo.extend(ast.iter_child_nodes(node))
    return found


def _asserts(nodes: list[ast.AST], helpers: set[str]) -> bool:
    for node in nodes:
        if isinstance(node, ast.Assert):
            return True
        if isinstance(node, ast.Call):
            name = node.func.attr if isinstance(node.func, ast.Attribute) else getattr(node.func, "id", "")
            owner = ast.unparse(node.func.value) if isinstance(node.func, ast.Attribute) else ""
            if name.startswith("assert") or name in helpers or (owner == "pytest" and name in ("raises", "warns", "approx", "fail")):
                return True
    return False


def assertionless_tests(source: str) -> list[str]:
    """Test functions (`test_*`, also in `Test*` classes) that check nothing: no `assert`, `pytest.raises/warns/approx/fail`,
    `assert_*` / `self.assert*` call and no call of a function of the same file that asserts. Pytest passes such a test
    (2026-11-22, 02: a test of comments only made `data_generation.py` with no `return` pass as verified)."""
    tree = ast.parse(source)
    funcs = [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
    helpers = {f.name for f in funcs if not f.name.startswith("test_") and any(isinstance(n, ast.Assert) for n in _own_nodes(f))}
    return [f.name for f in funcs if f.name.startswith("test_") and not _asserts(_own_nodes(f), helpers)]


def functions_without_return(source: str) -> list[str]:
    """Functions and methods whose annotation promises a value (not `None`, `NoReturn`, a generator, an abstract or
    overloaded one, a stub) but whose body has no `return <value>` and does not end with `raise`: they always return
    `None` (2026-11-22, 02: `generate_dataset -> Tuple[...]` ended after a loop; the experiment kept being rewritten)."""
    tree = ast.parse(source)
    owner = {id(item): f"{node.name}." for node in ast.walk(tree) if isinstance(node, ast.ClassDef) for item in node.body}
    found: list[str] = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) or node.returns is None:
            continue
        name = owner.get(id(node), "") + node.name
        annotation = ast.unparse(node.returns)
        decorators = " ".join(ast.unparse(d) for d in node.decorator_list)
        if _empty_body(node) or annotation in ("None", "NoReturn", "Never") or "abstractmethod" in decorators or "overload" in decorators:
            continue
        own = _own_nodes(node)
        if any(isinstance(n, (ast.Yield, ast.YieldFrom)) or (isinstance(n, ast.Return) and n.value is not None) for n in own):
            continue
        if node.body and isinstance(node.body[-1], ast.Raise):
            continue
        found.append(name)
    return found


def _new_magic(source: str, previous: str | None) -> list[str]:
    """The magic numbers this write added: a number already in the file before it (a baseline the task gave, an
    earlier version) is not the author's, so a partial edit is not refused for code it did not write."""
    found = magic_numbers(source)
    if not previous:
        return found
    try:
        before = Counter(f.split(": ", 1)[1] for f in magic_numbers(previous))
    except SyntaxError:
        return found
    kept: list[str] = []
    for finding in found:
        value = finding.split(": ", 1)[1]
        if before[value] > 0:
            before[value] -= 1
        else:
            kept.append(finding)
    return kept


def static_defects(workspace: str | Path, rel: str, h: Hypergraph, previous: str | None = None) -> list[Violation]:
    """Φ_I.5: a test without a single check, a function that promises a value and never returns one. Both pass
    pytest, so only the write gate can stop them from becoming `verified`."""
    vertex = h.vertices.get(rel)
    path = Path(workspace) / rel
    if vertex is None or not path.is_file():
        return []
    magic: list[str] = []
    try:
        source = path.read_text(encoding="utf-8")
        if vertex.kind == "test":
            names = assertionless_tests(source)
            rule, detail = "TEST_NO_ASSERTIONS", "these tests check nothing (no `assert`, `pytest.raises`, `pytest.approx`): "
        elif vertex.kind in ("code", "entry"):
            names = functions_without_return(source)
            rule, detail = "FUNCTION_NEVER_RETURNS", "the annotation promises a value, the body has no `return <value>` (is the answer cut off?): "
            magic = [] if rel == _figures_file(h) else _new_magic(source, previous)  # the figures module: at the end
        else:
            return []
    except SyntaxError:
        return []  # syntax is judged by ruff and pytest, with better messages
    found = [Violation(rule, detail + ", ".join(names), rel, rel)] if names else []
    if magic:
        found.append(Violation("MAGIC_NUMBER", magic_number_detail(magic), rel, rel))
    return found


def _figures_file(h: Hypergraph) -> str:
    """The declared figures module (`plots` of R:run), checked for magic numbers only at the end (§XLII.3.5)."""
    run = h.edges.get("R:run")
    return str(run.spec.get("plots") or "").partition(":")[0] if run is not None else ""


def figures_magic_numbers(workspace: str | Path, blueprint: Any) -> list[Violation]:
    """The final defense's check of the figures module (§XLII.3.5, decision of the user): its style numbers are not
    refused at every write — 02 and 03 of 28.11 spent 19 refusals on them — but the delivered module names them."""
    plots = str((blueprint or {}).get("plots") or "").partition(":")[0] if isinstance(blueprint, dict) else ""
    path = Path(workspace) / plots if plots else None
    if path is None or not path.is_file():
        return []
    try:
        magic = magic_numbers(path.read_text(encoding="utf-8"))
    except SyntaxError:
        return []
    return [Violation("MAGIC_NUMBER", magic_number_detail(magic) + " (the figures module is checked at the end)", plots, plots)] if magic else []


def magic_number_detail(magic: list[str]) -> str:
    """The finding for numbers without a name: where they are and what to do (§XLI.5 B2)."""
    listed = ", ".join(magic[:MAGIC_LISTED]) + (f" and {len(magic) - MAGIC_LISTED} more" if len(magic) > MAGIC_LISTED else "")
    return (
        f"numbers without a name ({listed}): give each value a module-level UPPER_CASE constant and use the name "
        "(a default parameter too: `steps: int = N_STEPS`; a constant assigned inside a function does not count); only "
        "0, 1, -1, the exponents `** 2`, `** 0.5`, `2 * np.pi` and a number compared with `.ndim` stay plain, "
        "because every number is a decision of the research the thesis points at"
    )


def is_stub(source: str) -> bool:
    """True while some function or method has no implementation (see `stub_functions`)."""
    return bool(stub_functions(source))


def validate_test_on_stubs(workspace: str | Path, test_rel: str, h: Hypergraph, timeout: int = 120) -> list[Violation]:
    """Φ_I.4: run a test file against the stubs of every planned module. Each test must fail only with
    `NotImplementedError` (or pass, e.g. on a declared constant). Anything else — a collection error, an
    ImportError, a NameError, a TypeError from a wrong call — is a defect of the test itself, found before any
    implementation exists (02, 2026-11-16: `np` without import, a wrong module path; the repairs went to the coder)."""
    root = Path(workspace)
    with tempfile.TemporaryDirectory(prefix="adk_test_on_stubs_") as tmp:
        sandbox = Path(tmp)
        for path in root.rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            rel = path.relative_to(root).as_posix()
            target = sandbox / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            vertex = h.vertices.get(rel)
            source = path.read_text(encoding="utf-8")
            if vertex is not None and vertex.kind in ("code", "entry"):
                source = stub_source(source) or source
            target.write_text(source, encoding="utf-8")
        for extra in ("conftest.py", "pytest.ini", "pyproject.toml"):
            if (root / extra).is_file() and not (sandbox / extra).exists():
                shutil.copy2(root / extra, sandbox / extra)
        report = sandbox / "_junit.xml"
        env = {**os.environ, "PYTHONPATH": str(sandbox)}
        try:
            subprocess.run(
                [sys.executable, "-m", "pytest", test_rel, "-q", "-p", "no:cacheprovider", "--import-mode=importlib",
                 f"--junitxml={report}", "--tb=line"],
                cwd=str(sandbox), env=env, capture_output=True, text=True, timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return [Violation("TEST_HANGS_ON_STUBS", f"did not finish in {timeout}s against the stubs", test_rel, test_rel)]
        if not report.exists():
            return [Violation("TEST_INVALID_ON_STUBS", "pytest produced no report (the file does not even collect)", test_rel, test_rel)]
        problems: list[str] = []
        for case in ET.parse(report).getroot().iter("testcase"):
            for outcome in [*case.findall("failure"), *case.findall("error")]:
                message = (outcome.get("message") or outcome.text or "").strip().splitlines()
                first = message[0] if message else "unknown failure"
                if not any(first.startswith(ok) or f"E   {ok}" in (outcome.text or "") for ok in _ALLOWED_ON_STUBS):
                    problems.append(f"{case.get('name') or 'collection'}: {first[:200]}")
    if not problems:
        return []
    return [Violation(
        "TEST_INVALID_ON_STUBS",
        "against the stubs a test may fail only with NotImplementedError; these fail for a reason of their own: "
        + "; ".join(problems[:6]),
        test_rel, test_rel,
    )]


# §XLII.3.2: appended to the module under test in a copy of the workspace. Every public function and method returns a
# neutral value of what it really computed (zeros of the same shape, False, 0, the same length); a marker file says that
# a neutral value differed from a real one at least once (else the tests could not have told them apart anyway).
_NEUTRALIZER = '''

# --- harness check: the neutral implementation (adk §XLII.3.2) ---
def _adk_neutral(value):
    try:
        import numpy as _adk_np
    except ImportError:
        _adk_np = None
    if _adk_np is not None and isinstance(value, _adk_np.ndarray):
        return _adk_np.zeros_like(value)
    if _adk_np is not None and isinstance(value, _adk_np.generic):
        return type(value)(0)
    if isinstance(value, bool):
        return False
    if isinstance(value, (int, float)):
        return type(value)(0)
    if isinstance(value, list):
        return [_adk_neutral(v) for v in value]
    if isinstance(value, tuple):
        return tuple(_adk_neutral(v) for v in value)
    if isinstance(value, dict):
        return {k: _adk_neutral(v) for k, v in value.items()}
    return value


def _adk_changed(before, after):
    try:
        import numpy as _adk_np
        if isinstance(before, _adk_np.ndarray):
            return bool(_adk_np.any(before != after))
    except Exception:
        pass
    try:
        return bool(before != after)
    except Exception:
        return False


def _adk_wrap(fn):
    import functools
    import os

    @functools.wraps(fn)
    def wrapper(*args, **kwargs):
        value = fn(*args, **kwargs)
        neutral = _adk_neutral(value)
        if _adk_changed(value, neutral):
            open(os.environ["ADK_NEUTRAL_MARK"], "a").close()
        return neutral
    return wrapper


import inspect as _adk_inspect

for _adk_name, _adk_obj in list(globals().items()):
    if _adk_name.startswith("_"):
        continue
    if _adk_inspect.isfunction(_adk_obj) and _adk_obj.__module__ == __name__:
        globals()[_adk_name] = _adk_wrap(_adk_obj)
    elif _adk_inspect.isclass(_adk_obj) and _adk_obj.__module__ == __name__:
        for _adk_m, _adk_f in list(vars(_adk_obj).items()):
            if not _adk_m.startswith("_") and _adk_inspect.isfunction(_adk_f):
                setattr(_adk_obj, _adk_m, _adk_wrap(_adk_f))
'''


def vacuous_tests(workspace: str | Path, test_rel: str, h: Hypergraph, timeout: int = 120) -> list[Violation]:
    """§XLII.3.2: the tests of a module pass even when every function of the module returns a neutral value of what it
    computed (zeros of the same shape, False, 0): they check the shape and the type, never the result. 02 of 28.11: nine
    tests of an anomaly detector passed for a detector that returned `False` everywhere, and its scores were 0.
    Judged only once the module has an implementation, and only when a neutral value really differed from a real one."""
    root = Path(workspace)
    module = h.tested_module(test_rel)
    module_file = root / module if module else None
    if module_file is None or not module_file.is_file() or is_stub(module_file.read_text(encoding="utf-8")):
        return []
    with tempfile.TemporaryDirectory(prefix="adk_neutral_") as tmp:
        sandbox = Path(tmp)
        for path in root.rglob("*.py"):
            if "__pycache__" in path.parts:
                continue
            rel = path.relative_to(root).as_posix()
            target = sandbox / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            source = path.read_text(encoding="utf-8")
            target.write_text(source + _NEUTRALIZER if rel == module else source, encoding="utf-8")
        for extra in ("conftest.py", "pytest.ini", "pyproject.toml"):
            if (root / extra).is_file() and not (sandbox / extra).exists():
                shutil.copy2(root / extra, sandbox / extra)
        report, mark = sandbox / "_junit.xml", sandbox / "_neutral_mark"
        env = {**os.environ, "PYTHONPATH": str(sandbox), "ADK_NEUTRAL_MARK": str(mark)}
        try:
            subprocess.run(
                [sys.executable, "-m", "pytest", test_rel, "-q", "-p", "no:cacheprovider", "--import-mode=importlib",
                 f"--junitxml={report}", "--tb=no"],
                cwd=str(sandbox), env=env, capture_output=True, text=True, timeout=timeout,
            )
        except subprocess.TimeoutExpired:
            return []  # a hang is judged by the real run
        if not report.exists() or not mark.exists():
            return []
        cases = list(ET.parse(report).getroot().iter("testcase"))
        failed = [c for c in cases if c.findall("failure") or c.findall("error")]
        skipped = [c for c in cases if c.findall("skipped")]
    if not cases or failed or len(skipped) == len(cases):
        return []
    return [Violation(
        "TEST_VACUOUS",
        f"every test passes when each function of {module} returns a neutral value of its result (zeros of the same "
        "shape, False, 0): the tests check the shape and the type, never what the code computes. Add a test of each "
        "behaviour that an implementation doing nothing fails (an obvious injected anomaly is detected, a known shortest "
        "path is found, a known value is returned for a known input)",
        test_rel, test_rel,
    )]


def run_fingerprint(workspace: str | Path, h: Hypergraph) -> str | None:
    """sha256 of the code the experiment runs: every code member of R with its helper files (Φ_R freshness; the
    original E2 contract: the data come from the current version of the code)."""
    if "R:run" not in h.edges:
        return None
    modules = sorted({
        rel
        for member, role in h.edges["R:run"].members.items()
        if role in ("P", "C") and h.vertices.get(member) is not None and h.vertices[member].kind in ("code", "entry")
        for rel in h.files_of(member)
    })
    digest = hashlib.sha256()
    for rel in modules:
        path = Path(workspace) / rel
        digest.update(rel.encode("utf-8") + b"\0" + (path.read_bytes() if path.is_file() else b"<missing>") + b"\0")
    return digest.hexdigest()
