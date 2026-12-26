"""Validation of the code part of a plan before any code exists (Audit VI A3, Audit VII B1-B3): the stubs of
every interface import, constants have their declared types, the entrypoint takes no arguments and runs every
planned module. Docstrings describe behaviour in words (2026-11-22: examples in the plan were unsatisfiable in 21 of
30 failed verdicts, so the plan no longer carries executable examples)."""

from __future__ import annotations

import ast
import importlib.util
import json
import re
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from adk.core.workspace_files import is_test_file
from adk.hypergraph.build import spec_from_stub
from adk.hypergraph.factors import SMOKE
from adk.hypergraph.model import Violation, module_import_path
from adk.hypergraph.oracles import magic_number_detail, magic_numbers
from adk.tools.verification.contract_check import stub_source
from adk.tools.verification.labels import LABELS


_IMPORT_PROBE = r"""
import importlib, json, sys, traceback
root, plan = sys.argv[1], json.loads(sys.argv[2])
sys.path.insert(0, root)
out = {}
_SIMPLE = {"list": list, "dict": dict, "tuple": tuple, "set": set, "int": int, "float": (int, float), "str": str, "bool": bool}


for rel, (dotted, consts) in plan.items():
    try:
        mod = importlib.import_module(dotted)
    except BaseException as exc:
        frames = [f.filename for f in traceback.extract_tb(exc.__traceback__) if f.filename.startswith(root)]
        origin = getattr(exc, "filename", None) if isinstance(exc, SyntaxError) else (frames[-1] if frames else None)
        out[rel] = {"error": f"{type(exc).__name__}: {exc}", "origin": origin}
        continue
    bad = []
    for name, declared in consts.items():
        expected = _SIMPLE.get((declared or "").split("[")[0].strip())
        if expected and not isinstance(getattr(mod, name, None), expected):
            bad.append(f"{name}: declared {declared}, value is {type(getattr(mod, name, None)).__name__}")
    out[rel] = {"const_mismatch": bad}
print(json.dumps(out))
"""


def _stub_problems(specs: dict[str, dict[str, Any]], interfaces: dict[str, str], own: dict[str, str]) -> list[Violation]:
    """Import every stub in a scratch directory: a plan whose interfaces do not even import (a name used without
    its import, a broken constant) used to become the skeleton and fail for an hour (Audit VI X2). The author's files
    (`own`) lie beside the stubs as they are; an import that dies inside one of them is no fault of the plan."""
    found: list[Violation] = []
    with tempfile.TemporaryDirectory(prefix="adk_stub_probe_") as tmp:
        root = Path(tmp).resolve()
        for rel, source in {**own, **{r: stub_source(s) or s for r, s in interfaces.items() if own.get(r) != s}}.items():
            target = root / rel
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_text(source, encoding="utf-8")
        plan = {
            rel: (spec["import"], {n: s.get("type") for n, s in spec["symbols"].items() if s["kind"] == "const"})
            for rel, spec in specs.items() if own.get(rel) != interfaces[rel]
        }
        try:
            proc = subprocess.run(
                [sys.executable, "-c", _IMPORT_PROBE, str(root), json.dumps(plan)],
                capture_output=True, text=True, timeout=120, cwd=str(root),
            )
        except subprocess.TimeoutExpired:
            return [Violation("STUB_PROBE_TIMEOUT", "importing the stubs took over 120 s")]
        try:
            results = json.loads(proc.stdout.strip().splitlines()[-1])
        except (IndexError, json.JSONDecodeError):
            return [Violation("STUB_PROBE_FAILED", (proc.stderr or proc.stdout)[-400:])]
        for rel, res in results.items():
            if res.get("error"):
                origin = res.get("origin")
                culprit = Path(origin).resolve().relative_to(root).as_posix() if origin and str(origin).startswith(str(root)) else rel
                if culprit in own and own[culprit] == interfaces.get(culprit, own[culprit]):
                    continue
                found.append(Violation("STUB_DOES_NOT_IMPORT", res["error"], rel, culprit))
            for mismatch in res.get("const_mismatch", []):
                found.append(Violation("CONSTANT_TYPE_MISMATCH", mismatch, rel, rel))
    # A failure inside one module is reported once, at the module where it happens.
    unique: dict[tuple[str, str | None], Violation] = {}
    for v in found:
        unique.setdefault((v.detail, v.culprit), v)
    return list(unique.values())


def _package_available(top: str) -> bool:
    if top in sys.stdlib_module_names:
        return True
    try:
        return importlib.util.find_spec(top) is not None
    except (ImportError, ValueError):
        return False


def _unused_by_entrypoint(specs: dict[str, dict[str, Any]], entry_file: str, plots_file: str = "") -> list[str]:
    """Planned code modules the experiment never imports (top level, transitively). 2026-11-17: the entrypoint in
    config.py imported nothing, the coder rewrote the game inside it, and the planned method never ran (83x)."""
    reached, frontier = {entry_file}, [entry_file]
    while frontier:
        for producer in specs.get(frontier.pop(), {}).get("uses", {}):
            if producer not in reached:
                reached.add(producer)
                frontier.append(producer)
    # The declared `plots` function is called by the harness after the experiment, not by the entrypoint.
    return sorted(rel for rel in specs if rel not in reached and rel != plots_file and Path(rel).name != "__init__.py")


def _declared_call(specs: dict[str, dict[str, Any]], declared: str, role: str) -> list[Violation]:
    """A `path.py:function` the harness calls without arguments (the entrypoint, the declared `plots`)."""
    file, _, func_name = declared.partition(":")
    if file not in specs:
        return [Violation(f"{role}_NOT_PLANNED", f"{file} has no interface in the plan", file)]
    func = specs[file]["symbols"].get(func_name or "")
    if not func or func["kind"] != "func":
        return [Violation(f"{role}_NOT_DECLARED", f"{file} declares no function `{func_name}`", file, file)]
    if func["required"]:
        return [Violation(
            f"{role}_HAS_ARGUMENTS",
            f"{func_name}({', '.join(func['required'])}): the harness calls it without arguments; "
            "read configuration inside the function",
            file, file,
        )]
    return []


_CODE_SPAN = re.compile(r"`([^`\n]+)`")


def _open_keywords(source: str) -> set[str]:
    """Functions and methods of an interface that take `**kwargs`: any keyword is theirs."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return set()
    found = {n.name for n in tree.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) and n.args.kwarg}
    for cls in (n for n in tree.body if isinstance(n, ast.ClassDef)):
        found |= {f"{cls.name}.{m.name}" for m in cls.body if isinstance(m, (ast.FunctionDef, ast.AsyncFunctionDef)) and m.args.kwarg}
    return found


def _docstring_references(
    rel: str, source: str, specs: dict[str, dict[str, Any]], modules: dict[str, str], interfaces: dict[str, str]
) -> list[Violation]:
    """Code a docstring of the interface spells out (`parameters.N_SAMPLES`, `run_training(n_episodes=…)`) that the
    planned interfaces do not declare. The coder copies the docstring as its contract and every way out is refused
    (02 of 29.11: `parameters.ZSCORE_THRESHOLD` undeclared → `IMPORT_OUTSIDE_SPEC`, `3.0` → `MAGIC_NUMBER`, the old
    file stayed and the run ended)."""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return []
    aliases: dict[str, str] = {}  # local name of a planned module -> its file
    imported: dict[str, tuple[str, str]] = {}  # local name -> (file, symbol) imported from a planned module
    for node in tree.body:
        if isinstance(node, ast.Import):
            aliases.update({(a.asname or a.name): modules[a.name] for a in node.names if a.name in modules})
        elif isinstance(node, ast.ImportFrom) and node.module in modules:
            imported.update({(a.asname or a.name): (modules[node.module], a.name) for a in node.names})
    own = specs.get(rel, {}).get("symbols", {})
    imported.update({name: (rel, name) for name, s in own.items() if s["kind"] in ("func", "class")})
    found: list[str] = []
    docs = [ast.get_docstring(n) or "" for n in ast.walk(tree) if isinstance(n, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef))]
    for span in (s for doc in docs for s in _CODE_SPAN.findall(doc)):
        try:
            expr = ast.parse(span.strip(), mode="eval")
        except SyntaxError:
            continue
        for node in ast.walk(expr):
            if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id in aliases:
                target = aliases[node.value.id]
                if node.attr not in specs.get(target, {}).get("symbols", {}):
                    found.append(
                        f"the docstring uses `{node.value.id}.{node.attr}`, which the interface of {target} does not declare: "
                        f"ask {target} for it (`needs`) or describe the step without it"
                    )
            if not isinstance(node, ast.Call):
                continue
            func = node.func
            if isinstance(func, ast.Name) and func.id in imported:
                target, name = imported[func.id]
            elif isinstance(func, ast.Attribute) and isinstance(func.value, ast.Name) and func.value.id in aliases:
                target, name = aliases[func.value.id], func.attr
            else:
                continue
            symbol = specs.get(target, {}).get("symbols", {}).get(name)
            if symbol and symbol["kind"] == "class":
                name, symbol = f"{name}.__init__", specs[target]["symbols"].get(f"{name}.__init__")
            if not symbol or symbol["kind"] not in ("func", "method") or name in _open_keywords(interfaces.get(target, "")):
                continue
            unknown = [k.arg for k in node.keywords if k.arg and k.arg not in symbol["params"]]
            if unknown:
                params = ", ".join(p for p in symbol["params"] if p not in ("self", "cls"))
                found.append(
                    f"the docstring calls `{name}` of {target} with {', '.join(unknown)}, which it does not take "
                    f"(its parameters: {params}): call it as declared or ask {target} for the parameter (`needs`)"
                )
    return [Violation("DOCSTRING_UNDECLARED", detail, rel, rel) for detail in dict.fromkeys(found)]


def _methods_without_self(source: str) -> list[str]:
    """`Class.method` of every method declared without `self`/`cls` first and without `@staticmethod`: the plan of 01
    of 4.12 declared `TicTacToeEnvironment.step(action)`, the stubs took no instance, and the gate rejected the
    coder's correct `step(self, action)` 15 times (§LVII.1, G1)."""
    found = []
    for cls in (n for n in ast.parse(source).body if isinstance(n, ast.ClassDef)):
        for m in (n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))):
            decorators = {ast.unparse(d).rpartition(".")[2] for d in m.decorator_list}
            first = (m.args.posonlyargs + m.args.args)[:1]
            if "staticmethod" not in decorators and not (first and first[0].arg in ("self", "cls")):
                found.append(f"{cls.name}.{m.name}")
    return found


def _attributes_that_are_methods(source: str) -> list[str]:
    """`Class.name` declared both as an attribute and as a method (not a property): 01 of 5.12 planned
    `epsilon: float` and `epsilon(self) -> float`; `API_KIND` then demanded an attribute at one write and a method at
    the next, and the instance's float hid the method (§LVIII H2)."""
    found = []
    for cls in (n for n in ast.parse(source).body if isinstance(n, ast.ClassDef)):
        attributes = {t.id for s in cls.body if isinstance(s, (ast.Assign, ast.AnnAssign))
                      for t in (s.targets if isinstance(s, ast.Assign) else [s.target]) if isinstance(t, ast.Name)}
        for m in (n for n in cls.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))):
            decorators = {ast.unparse(d).rpartition(".")[2] for d in m.decorator_list}
            if m.name in attributes and "property" not in decorators:
                found.append(f"{cls.name}.{m.name}")
    return found


_OPAQUE = ("object", "Any")


def _opaque_signatures(source: str) -> list[str]:
    """`name(param)` (or `name -> return`) of every public signature typed `object` or `Any`: 01 of 7.12 planned
    `QLearningAgent.train(game: object)` because the agent's module did not depend on the game's; the coder could call
    nothing on it that a type checker accepts, and the type check (B1) had to look away from every `object`."""
    found = []
    body = ast.parse(source).body
    scopes = [("", n) for n in body] + [(f"{c.name}.", m) for c in body if isinstance(c, ast.ClassDef) for m in c.body]
    for prefix, f in scopes:
        if not isinstance(f, (ast.FunctionDef, ast.AsyncFunctionDef)) or (f.name.startswith("_") and f.name != "__init__"):
            continue
        args = f.args.posonlyargs + f.args.args + f.args.kwonlyargs
        found += [f"{prefix}{f.name}({a.arg})" for a in args if a.annotation and ast.unparse(a.annotation).rpartition(".")[2] in _OPAQUE]
        if f.returns and ast.unparse(f.returns).rpartition(".")[2] in _OPAQUE:
            found.append(f"{prefix}{f.name} -> {ast.unparse(f.returns)}")
    return found


def _unread_settings(specs: dict[str, dict[str, Any]], interfaces: dict[str, str], kept: set[str] | frozenset[str]) -> list[Violation]:
    """Constants of a settings module (one that declares only constants) that no planned module imports and that the
    module itself does not use: a decision of the research that no code carries out, which the thesis then cites and
    is told that no code reads it (01 of 12.12: `NUM_SEEDS`, `EPSILON_END`, `EPSILON_DECAY`, 36 refusals of the writer)."""
    found: list[Violation] = []
    for rel, spec in specs.items():
        symbols = spec.get("symbols", {})
        if rel in kept or is_test_file(rel) or not symbols or any(s.get("kind") != "const" for s in symbols.values()):
            continue
        uses = [other["uses"][rel] for other_rel, other in specs.items() if other_rel != rel and rel in other["uses"]]
        if any("*" in names for names in uses):
            continue
        # A stub with `import parameters as p` shows no `p.NAME` yet, so a constant named anywhere in another interface
        # (its docstring, a default) counts as read (7.12, 02 and 03 import the whole module).
        others = "\n".join(source for other_rel, source in interfaces.items() if other_rel != rel)
        read = {n for names in uses for n in names} | {n for n in symbols if re.search(rf"\b{re.escape(n)}\b", others)}
        # The smoke run's overrides and the labels are read by the harness (`experiment_runner`, §LXXIII.7; `thesis_layout`, §LXXXI).
        unread = [n for n in symbols if n not in read and n not in (SMOKE, LABELS) and len(re.findall(rf"\b{re.escape(n)}\b", interfaces[rel])) < 2]
        if unread:
            found.append(Violation(
                "SETTING_UNREAD",
                f"{', '.join(unread)}: no planned module imports or names them. In the interface of the module that uses each "
                "(the experiment, the method), import it by name or name it in the docstring of the function that reads "
                "it (`config.X` in a body the plan does not show); drop a setting the research does not need",
                rel, rel,
            ))
    return found


def code_violations(
    interfaces: dict[str, str], entrypoint: str | None, plots: str | None = None, metrics: list[str] | None = None,
    methods: list[str] | None = None, kept: set[str] | frozenset[str] = frozenset(), own: dict[str, str] | None = None,
) -> tuple[dict[str, dict[str, Any]], list[Violation]]:
    """σ of every planned module and every reason the code part of the plan cannot work as written
    (invariants 2–5, 7–9 of §VII.12.10). `plots` is the optional declared figures function (§XIII F2); `metrics`
    the declared metrics and `methods` the methods of the hypothesis, each of which the entrypoint's interface has to
    name (the plan delivers the data it promises). `kept`: existing files the plan leaves as they are — their numbers
    are not decisions of this plan, and no planner can change that code (03 of 12.12: `math.sqrt(2.0)` in the given
    `core.py` rejected the whole plan three times). `own`: the author's files (path -> source). Those the plan leaves as
    they are only answer what the planned modules import: judged like a plan, `adk.orchestrator` of the author's project
    brought 152 violations no planner could repair (22.12)."""
    own = own or {}
    theirs = {rel for rel, source in interfaces.items() if own.get(rel) == source}
    kept = kept | theirs
    found: list[Violation] = []
    modules = {module_import_path(rel): rel for rel in interfaces}
    stems: dict[str, list[str]] = {}
    for rel in interfaces.keys() - theirs if theirs else interfaces:
        stems.setdefault(Path(rel).stem, []).append(rel)
    for stem, rels in stems.items():
        if len(rels) > 1 and stem != "__init__":
            found.append(Violation("DUPLICATE_MODULE", f"{', '.join(sorted(rels))} play the same role; keep one", rels[0]))
    specs: dict[str, dict[str, Any]] = {}
    for rel, source in interfaces.items():
        try:
            specs[rel] = spec_from_stub(rel, source, modules)
        except SyntaxError as exc:
            found.append(Violation("INTERFACE_DOES_NOT_PARSE", str(exc), rel, rel))
            continue
        if rel in theirs:
            continue
        # §XLI.5 B2: a default value of a parameter is a decision too; it gets a constant in the interface.
        # The figures module is checked at the end of the run, not in its plan (§XLII.3.5).
        if not is_test_file(rel) and rel not in kept and rel != (plots or "").partition(":")[0] and (magic := magic_numbers(source)):
            found.append(Violation("MAGIC_NUMBER", magic_number_detail(magic), rel, rel))
        if unbound := _methods_without_self(source):
            found.append(Violation(
                "METHOD_WITHOUT_SELF",
                f"{', '.join(unbound)} take no instance: write `self` (or `cls` with @classmethod) as the first parameter, "
                "or mark the method @staticmethod",
                rel, rel,
            ))
        if clashes := _attributes_that_are_methods(source):
            found.append(Violation(
                "ATTRIBUTE_IS_METHOD",
                f"{', '.join(clashes)} are declared both as an attribute and as a method; in Python the instance value "
                "hides the method. Keep one: rename the attribute (e.g. `_epsilon` or `epsilon_value`) or drop the method",
                rel, rel,
            ))
        if opaque := _opaque_signatures(source):
            found.append(Violation(
                "OPAQUE_TYPE",
                f"{', '.join(opaque)} typed `object`/`Any`: type it with what is passed. An object of another planned "
                "module (its class) is taken only by a module that depends on it; otherwise take the plain values it "
                "gives (a state, the valid actions) and let the module that imports both wire them",
                rel, rel,
            ))
    planned_tops = {dotted.split(".")[0] for dotted in [*modules, *map(module_import_path, own)]}
    for rel in specs.keys() - theirs if theirs else specs:
        found += _docstring_references(rel, interfaces[rel], specs, modules, interfaces)
    for rel, spec in specs.items():
        if rel in theirs:
            continue
        for producer, names in spec["uses"].items():
            if producer in theirs:  # its names, re-exported ones too, are tried by the import of the stubs
                continue
            missing = [n for n in names if n not in specs.get(producer, {}).get("symbols", {}) and n != "*"]
            if missing:
                found.append(Violation("USES_UNDECLARED", f"imports {', '.join(missing)} from {producer}, whose interface does not declare them", rel, rel))
        for top in spec["packages"]:
            if top not in planned_tops and not _package_available(top):
                found.append(Violation("PACKAGE_UNAVAILABLE", f"imports `{top}`, which is neither a planned module nor installed", rel, rel))
    found += _unread_settings(specs, interfaces, kept)
    entry_file, _, entry_func = (entrypoint or "").partition(":")
    if specs and not entry_file:
        found.append(Violation("NO_ENTRYPOINT", "the plan declares no experiment entrypoint (path.py:function)"))
    elif entry_file:
        found += _declared_call(specs, f"{entry_file}:{entry_func}", "ENTRYPOINT")
    if entry_file in interfaces:
        text = interfaces[entry_file].lower()
        found += [Violation(
            "METRIC_NOT_IN_ENTRYPOINT",
            f"the declared metric `{m}` is not named in the interface of {entry_file}: its docstring must say which "
            f"`results.csv` row (method, `{m}`) the experiment writes",
            entry_file, entry_file,
        ) for m in metrics or [] if str(m).strip().lower() not in text]
        # B4 (7.12): the methods of the hypothesis are declared names too, written as they are (`method` is matched exactly).
        found += [Violation(
            "METHOD_NOT_IN_ENTRYPOINT",
            f"the hypothesis compares the method `{m}`, which the interface of {entry_file} does not name: its docstring "
            f"must say that the experiment writes rows with `method` = `{m}`, spelled exactly so",
            entry_file, entry_file,
        ) for m in methods or [] if m not in interfaces[entry_file]]
    plots_file = (plots or "").partition(":")[0]
    if plots_file:
        found += _declared_call(specs, str(plots), "PLOTS")
    if entry_file in specs:
        # One finding per module: a patch that imports four of five is progress (2026-11-21, 02: one finding listing
        # all five changed its text, counted as "1 fixed, 1 new", and the better patch was rejected).
        found += [Violation(
            "ENTRYPOINT_DOES_NOT_USE",
            f"{entry_file} never imports {module} (directly or through other modules, at module top level): the "
            "experiment must run the planned method and baseline through their modules, not reimplement them",
            entry_file, entry_file,
        ) for module in _unused_by_entrypoint(specs, entry_file, plots_file)
            if module not in theirs or module not in specs.get(plots_file, {}).get("uses", {})]
    if specs and not any(v.rule in ("INTERFACE_DOES_NOT_PARSE", "DUPLICATE_MODULE") for v in found):
        found += _stub_problems(specs, interfaces, own)
    return specs, found
