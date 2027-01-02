"""Paths the project reads that are not there: a hint for a metric that is 0 in every run (19.12: `parameters.py` pointed its
results directory at a folder the workspace did not have, every loader found nothing and every metric was 0).

Counted from the syntax trees, never judged: a string constant that names a path (assigned to a name ending in DIR, PATH,
FILE, ROOT or FOLDER, or the first argument of `open`, `Path`, `read_csv`, ...) and that is no file or folder of the
workspace, or a folder with no file in it. A hint for whoever repairs the module, never a finding of its own."""

from __future__ import annotations

import ast
import re
from collections.abc import Collection
from pathlib import Path

SKIP_PARTS = {"logs", "__pycache__", "figures", ".git", ".venv", "venv", "site-packages"}
_PATH_NAME = re.compile(r"(DIR|PATH|FILE|ROOT|FOLDER)S?$")
_OUTPUT_NAME = re.compile(r"OUT|FIGURE|PLOT|LOG|CACHE|TMP|TEMP|SAVE")  # a name that says the path is written, not read
_READERS = {"open", "Path", "read_csv", "read_json", "read_parquet", "load", "loadtxt", "listdir", "glob", "rglob", "isfile", "isdir"}
_WRITE_MODE = re.compile(r"[wax]")


def _name(node: ast.expr) -> str:
    return node.attr if isinstance(node, ast.Attribute) else node.id if isinstance(node, ast.Name) else ""


def _literal(node: ast.expr | None) -> str:
    """The string a path constant holds: `"a/b"` or `Path("a/b")`; nothing for anything computed."""
    if isinstance(node, ast.Call) and _name(node.func) == "Path" and node.args:
        node = node.args[0]
    return node.value if isinstance(node, ast.Constant) and isinstance(node.value, str) else ""


def _looks_like_path(text: str) -> bool:
    return bool(text) and "\n" not in text and len(text) < 200 and (("/" in text and " " not in text) or re.search(r"\.\w{2,5}$", text) is not None)


def _reads(node: ast.AST) -> tuple[list[str], str]:
    """(path literals, kind of use) of an assignment to a path constant or a call that reads a path, else empty."""
    target = node.targets[0] if isinstance(node, ast.Assign) and len(node.targets) == 1 else node.target if isinstance(node, ast.AnnAssign) else None
    if isinstance(node, (ast.Assign, ast.AnnAssign)) and target is not None and (name := _name(target)):
        several = isinstance(node.value, (ast.List, ast.Tuple))
        # One LOG_FILE is written; a list of LOG_FILES is read (27.12: the logs the author brought).
        shown = name.upper().replace("LOG", "") if several else name.upper()
        if _PATH_NAME.search(name.upper()) and not _OUTPUT_NAME.search(shown):
            return [_literal(v) for v in (node.value.elts if isinstance(node.value, (ast.List, ast.Tuple)) else [node.value])], name
    elif isinstance(node, ast.Call) and node.args and _name(node.func) in _READERS:
        mode = node.args[1].value if len(node.args) > 1 and isinstance(node.args[1], ast.Constant) else ""
        if not (isinstance(mode, str) and _WRITE_MODE.search(mode)):
            return [_literal(node.args[0])], _name(node.func)
    return [], ""


def missing_inputs(workspace: Path, limit: int = 5, modules: Collection[str] = ()) -> list[str]:
    """`module: NAME = 'path'` for a path the project's modules read that is missing or an empty folder in `workspace`.
    With `modules` only those: the author's own code reads paths of its own (27.12: five of them filled the hint)."""
    found: dict[str, None] = {}
    named: set[tuple[Path, str]] = set()  # a constant `X = Path("a")` is its assignment, not also the call inside it
    for py in sorted(workspace.rglob("*.py")) if workspace.is_dir() else []:
        rel = py.relative_to(workspace)
        if SKIP_PARTS & set(rel.parts) or py.name.startswith("test_") or py.name.endswith("_test.py") or (modules and rel.as_posix() not in modules):
            continue
        try:
            tree = ast.parse(py.read_text(encoding="utf-8", errors="replace"))
        except (SyntaxError, ValueError):
            continue
        for node in ast.walk(tree):
            paths, use = _reads(node)
            for path in paths:
                if not _looks_like_path(path) or (rel, path) in named:
                    continue
                named.add((rel, path))
                there = [p for p in (workspace / path, py.parent / path, Path(path) if Path(path).is_absolute() else None) if p and p.exists()]
                empty = bool(there) and all(p.is_dir() and not any(f.is_file() for f in p.rglob("*")) for p in there)
                if not there or empty:
                    found[f"{rel.as_posix()}: {use} = {path!r}" + (" (no file in it)" if empty else "")] = None
    return list(found)[:limit]
