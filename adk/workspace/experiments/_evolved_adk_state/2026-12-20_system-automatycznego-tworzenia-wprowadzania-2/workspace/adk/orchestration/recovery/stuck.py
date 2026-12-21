"""A repair that changed nothing (§LXXIII.3): the same error after the author's repair is a sign that the author looks
at the wrong side of an interface, not that it needs the same material again.

04 of 13.12: a shape mismatch between `fedprox.py` and its caller failed 11 times; every repair went to the file the
verdict named, with the whole rejected answer of the last attempt (the tester's payload: 14k characters of it) and
never the code on the other side of the call. On the same error twice the next attempt sees both sides of the call
(the functions of the last two workspace files of the traceback) and goes to the other side when that is a module;
the rejected answer is left out (the vertex's history already says, in a line each, how the attempts ended)."""
from __future__ import annotations
import ast
import re
from pathlib import Path
from typing import Any
_FRAME = re.compile('File "([^"]+)", line (\\d+), in ([\\w<>.]+)')

def _rel(raw: str, workspace: Path) -> str | None:
    path = raw.replace('\\', '/')
    root = workspace.resolve().as_posix().rstrip('/') + '/'
    if path.lower().startswith(root.lower()):
        return path[len(root):]
    if '/workspace/' in path:
        tail = path.rsplit('/workspace/', 1)[1]
        return tail if (workspace / tail).is_file() else None
    return path if (workspace / path).is_file() else None

def _enclosing(workspace: Path, rel: str, line: int) -> str | None:
    """`function` or `Class.method` of the workspace file that holds `line`."""
    try:
        tree = ast.parse((workspace / rel).read_text(encoding='utf-8', errors='replace'))
    except (SyntaxError, OSError):
        return None
    found: str | None = None

    def walk(nodes: list[ast.stmt], prefix: str) -> None:
        nonlocal found
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.lineno <= line <= (node.end_lineno or node.lineno):
                if not isinstance(node, ast.ClassDef):
                    found = f'{prefix}{node.name}'
                walk(node.body, f'{prefix}{node.name}.')
    walk(tree.body, '')
    return found

def interface_sides(issues: list[str], workspace: Path) -> list[dict[str, Any]]:
    """The caller and the callee of the failing call: the deepest frame in each of the last two workspace files of the
    traceback in `issues` (caller first). [] when the traceback stays in one file."""
    frames: list[tuple[str, int]] = []
    for issue in issues:
        for m in _FRAME.finditer(str(issue)):
            rel = _rel(m.group(1), workspace)
            if rel is not None and (not rel.startswith(('.venv/', 'site-packages/'))):
                frames.append((rel, int(m.group(2))))
    last: dict[str, int] = {}
    order: list[str] = []
    for rel, line in frames:
        last[rel] = line
        order = [f for f in order if f != rel] + [rel]
    if len(order) < 2:
        return []
    sides = []
    for rel in order[-2:]:
        symbol = _enclosing(workspace, rel, last[rel])
        sides.append({'file': rel, 'line': last[rel], 'symbol': symbol})
    return sides

def detect_dead_point(file: str, signature: str, history: list[dict[str, Any]]) -> bool:
    """Return True when *signature* appears in at least 2 consecutive history entries for *file*."""
    consecutive = 0
    for entry in history:
        if entry.get('file') == file:
            if entry.get('signature') == signature:
                consecutive += 1
                if consecutive >= 2:
                    return True
            else:
                consecutive = 0
        else:
            consecutive = 0
    return False
