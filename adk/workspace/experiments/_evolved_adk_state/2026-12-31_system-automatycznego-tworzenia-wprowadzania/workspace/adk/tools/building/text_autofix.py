r"""Mechanical repairs of a writer's text, made by the harness before the text is saved (§LXXIII.2).

The gate review of 12-13.12 (`scripts/failure_levels.py`): many findings sent to the writer were ones code can repair
without a model, and each one cost a repair call that often broke something else:
- `\ref_ast{game/constants.py:BOARD_SIZE}` when `BOARD_SIZE` is defined in one file only (30x, 24x, 18x in 01 of 13.12):
  the pointer is moved to that file;
- `\\alpha` (a JSON escape doubled): one backslash;
- `\ref{fig:a\_b}`: a label is a name, `fig:a_b`;
- `\alpha` outside math mode (7x in 04 of 12.12): `$\alpha$`, for symbols that take no argument only.
What needs judgement (which setting to cite, what the text means) stays with the writer and its critic."""

from __future__ import annotations

import ast
import re
from pathlib import Path

from adk.tools.building.diagram import plain_labels
from adk.tools.verification.ref_compiler import _MATH_REGIONS
from adk.tools.verification.test_runner import iter_workspace_python_files

_AST_POINTER = re.compile(r"\\ref_ast\{([^:}\n{]+):([^}\n{]+)\}")
_DOUBLED = re.compile(r"(?<!\\)\\\\(?=[A-Za-z])")
# Symbols that take no argument: wrapped alone (with a sub- or superscript) they are whole math.
_SYMBOL = re.compile(
    r"\\(?:alpha|beta|gamma|delta|epsilon|varepsilon|zeta|eta|theta|vartheta|kappa|lambda|mu|nu|xi|pi|rho|sigma"
    r"|tau|phi|varphi|chi|psi|omega|Gamma|Delta|Theta|Lambda|Xi|Pi|Sigma|Phi|Psi|Omega"
    r"|le|leq|ge|geq|neq|approx|cdot|times|infty|partial|nabla)(?![A-Za-z])(?:[_^](?:\{[^{}\n]*\}|[A-Za-z0-9]))*"
)


def _defined_in(workspace: Path) -> dict[str, list[str]]:
    """Top-level public name -> the workspace files that define it."""
    where: dict[str, list[str]] = {}
    for p in iter_workspace_python_files(workspace):
        rel = p.relative_to(workspace).as_posix()
        for n in _names_of(p):
            if not n.startswith("_"):
                where.setdefault(n, []).append(rel)
    return where


def _repoint(text: str, workspace: Path, fixes: list[str]) -> str:
    where: dict[str, list[str]] | None = None

    def fix(m: re.Match[str]) -> str:
        nonlocal where
        rel, sym = m.group(1).strip(), m.group(2).strip()
        head = sym.split(".")[0]
        if (workspace / rel).is_file() and head in _names_of(workspace / rel):
            return m.group(0)
        where = _defined_in(workspace) if where is None else where
        files = [f for f in where.get(head, []) if not f.startswith("tests/")]
        if len(files) != 1:
            return m.group(0)
        fixes.append(f"pointer {rel}:{sym} -> {files[0]}:{sym}")
        return "\\ref_ast{" + f"{files[0]}:{sym}" + "}"

    return _AST_POINTER.sub(fix, text)


def _names_of(path: Path) -> set[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8"))
    except (SyntaxError, UnicodeDecodeError, OSError):
        return set()
    names: set[str] = set()
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            names.add(node.name)
        elif isinstance(node, ast.Assign):
            names |= {t.id for t in node.targets if isinstance(t, ast.Name)}
        elif isinstance(node, ast.AnnAssign) and isinstance(node.target, ast.Name):
            names.add(node.target.id)
    return names


def _wrap_bare_symbols(text: str, fixes: list[str]) -> str:
    out: list[str] = []
    last = 0
    for region in [*_MATH_REGIONS.finditer(text), None]:
        stop = region.start() if region else len(text)
        prose = text[last:stop]
        wrapped = _SYMBOL.sub(lambda m: (fixes.append(f"math {m.group(0)}") or "") + f"${m.group(0)}$", prose)
        out.append(wrapped)
        if region:
            out.append(region.group(0))
            last = region.end()
    return "".join(out)


def autofix_text(text: str, workspace: Path) -> tuple[str, list[str]]:
    """`text` with the mechanical repairs made, and what was repaired."""
    fixes: list[str] = []
    if _DOUBLED.search(text):
        fixes.append("doubled backslash")
        text = _DOUBLED.sub(lambda _m: "\\", text)
    if (plain := plain_labels(text)) != text:
        fixes.append("escaped label")
        text = plain
    text = _wrap_bare_symbols(text, fixes)
    text = _repoint(text, workspace, fixes)
    return text, fixes
