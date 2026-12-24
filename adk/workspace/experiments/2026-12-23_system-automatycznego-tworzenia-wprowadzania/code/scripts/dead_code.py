"""Symbols of `adk/` nothing uses: functions, classes, methods and module constants whose name appears nowhere but at
their own definition. A second list: used only by tests (the harness itself never calls them).

Names are matched as words in all .py files of adk/, tests/, scripts/ and main.py, and in the viewer's sources (it
reads some names over the API). A name used through getattr/strings shows as used only when the string is spelled out.

    python scripts/dead_code.py
"""

from __future__ import annotations

import ast
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SKIP_DIRS = {"workspace", "__pycache__", "node_modules", ".nuxt", ".output", "_evolved_adk_state"}


def _files(base: Path, suffixes: tuple[str, ...]) -> list[Path]:
    return [p for p in base.rglob("*") if p.suffix in suffixes and not SKIP_DIRS & set(p.parts)] if base.exists() else []


def _definitions(path: Path) -> list[tuple[str, int, str]]:
    tree = ast.parse(path.read_text(encoding="utf-8"))
    out: list[tuple[str, int, str]] = []
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            out.append((node.name, node.lineno, "class" if isinstance(node, ast.ClassDef) else "def"))
            if isinstance(node, ast.ClassDef):
                out += [(n.name, n.lineno, "method") for n in node.body if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]
        elif isinstance(node, (ast.Assign, ast.AnnAssign)):
            targets = node.targets if isinstance(node, ast.Assign) else [node.target]
            out += [(t.id, node.lineno, "const") for t in targets if isinstance(t, ast.Name)]
    return [d for d in out if not (d[0].startswith("__") and d[0].endswith("__"))]


def _counts(paths: list[Path]) -> Counter:
    c: Counter = Counter()
    for p in paths:
        c.update(re.findall(r"[A-Za-z_][A-Za-z0-9_]*", p.read_text(encoding="utf-8", errors="replace")))
    return c


def main() -> None:
    adk = _files(ROOT / "adk", (".py",))
    harness = _counts(adk + _files(ROOT / "scripts", (".py",)) + [ROOT / "main.py"] + _files(ROOT / "viewer", (".ts", ".vue")))
    tests = _counts(_files(ROOT / "tests", (".py",)))
    dead, test_only = [], []
    for path in adk:
        for name, line, kind in _definitions(path):
            if name in ("main", "__all__") or name.startswith("test_"):
                continue
            where = f"{path.relative_to(ROOT).as_posix()}:{line}"
            if harness[name] <= 1 and tests[name] == 0:
                dead.append((where, kind, name))
            elif harness[name] <= 1:
                test_only.append((where, kind, name))
    print(f"Unused anywhere ({len(dead)}):")
    for where, kind, name in sorted(dead):
        print(f"  {where:60} {kind:6} {name}")
    print(f"\nUsed only by tests ({len(test_only)}):")
    for where, kind, name in sorted(test_only):
        print(f"  {where:60} {kind:6} {name}")


if __name__ == "__main__":
    sys.exit(main())
