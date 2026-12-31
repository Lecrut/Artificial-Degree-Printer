"""Findings as the repairing agent needs them (Audit §XI, B0-B2): each one names its file, the symbol and the line
of code it is about, without the noise of the tool that found it, and each one once.

2026-11-18: "config.py:28:32 F821 Undefined name `self`" named no function and showed no code; three repairs of
config.py changed other symbols than the one with the error.

Only deterministic findings come here (B0): the verification keeps the opinions of model auditors as warnings."""

from __future__ import annotations

import ast
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Callable

from adk.core.workspace_files import is_test_file
from adk.orchestration import agent_texts as texts

_RUFF = re.compile(r"^(?P<file>[^\s:][^:\n]*\.py):(?P<line>\d+):(?P<col>\d+): (?P<code>[A-Z]+\d+) (?P<msg>.+)$", re.M)
_PYTEST_SECTION = re.compile(r"\n_{3,} (.+?) _{3,}\n")
_PYTEST_FRAME = re.compile(r"^(?P<file>[^\s:][^:\n]*\.py):(?P<line>\d+): in (?P<func>\S+)$", re.M)
_PYTEST_EXC = re.compile(r"^E\s+(?P<exc>[A-Za-z_][\w.]*(?:Error|Exception|Exit|Interrupt)\b.*)$", re.M)
# A failed bare `assert` has no exception line, only its values: `E   assert -1.0 == 0.0`, maybe `E    +  where 2 = len(xs)`.
_PYTEST_ASSERT = re.compile(r"^E\s+(?P<values>assert .+)$(?:\nE\s+\+\s+(?P<where>where .+)$)?", re.M)
_ASSERT_CHARS = 160  # an assert on an array prints the whole array
_TB_FRAME = re.compile(r'^\s*File "(?P<file>[^"]+)", line (?P<line>\d+), in (?P<func>\S+)$', re.M)
_TB_EXC = re.compile(r"^(?P<exc>[A-Za-z_][\w.]*(?:Error|Exception|Exit|Interrupt|Warning)\b.*)$", re.M)
_RULE = re.compile(r"^(?P<rule>[A-Z][A-Z_]+) \[(?P<file>[^\]]+)\]: (?P<detail>.*)$", re.S)
_SYMBOL_IN_DETAIL = re.compile(r"^- (?P<symbol>[A-Za-z_][\w.]*): ", re.M)


@dataclass(frozen=True)
class Finding:
    source: str  # ruff | pytest | spec | experiment | other
    text: str
    file: str = ""
    symbol: str = ""
    line: int = 0
    code: str = ""

    def __str__(self) -> str:
        place = self.file
        if self.symbol:
            place += f" > {self.symbol}"
        if self.line:
            place += f", line {self.line}"
        if self.code:
            place += f": `{self.code}`"
        return f"{place} -- {self.text}" if place else self.text


def locate(workspace: Path, rel: str, line: int) -> tuple[str, str]:
    """(innermost function/class around `line` as `Class.method`, the code on that line) of a workspace file."""
    path = workspace / rel
    if not path.is_file():
        return "", ""
    source = path.read_text(encoding="utf-8", errors="replace")
    lines = source.splitlines()
    code = lines[line - 1].strip() if 0 < line <= len(lines) else ""
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return "", code

    def _walk(nodes: list[ast.stmt], prefix: str) -> str:
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and node.lineno <= line <= (node.end_lineno or node.lineno):
                name = f"{prefix}{node.name}"
                return _walk(node.body, f"{name}.") or name
        return ""

    return _walk(tree.body, ""), code


def _relative(raw: str, workspace: Path) -> str:
    """Workspace-relative path of a file a tool printed, or "" for a file outside the workspace."""
    text = raw.replace("\\", "/").strip()
    root = workspace.resolve().as_posix()
    if text.startswith(root + "/"):
        return text[len(root) + 1:]
    if "/workspace/" in text:
        text = text.rsplit("/workspace/", 1)[-1]
    if text.startswith("/") or re.match(r"^[A-Za-z]:/", text) or "site-packages" in text:
        return ""
    return text if (workspace / text).is_file() else ""


def _from_ruff(
    issue: str, workspace: Path, hints: Callable[[str], dict[str, str]] | None = None,
    own: Callable[[str], dict[str, str]] | None = None,
) -> list[Finding]:
    found = []
    for m in _RUFF.finditer(issue.removeprefix("Ruff lint failure:").lstrip()):
        rel = _relative(m["file"], workspace) or m["file"]
        symbol, code = locate(workspace, rel, int(m["line"]))
        text = f"{m['code']} {m['msg'].strip()}"
        name = re.match(r"Undefined name `(\w+)`", m["msg"].strip()) if m["code"] == "F821" and (hints or own) else None
        line = hints(rel).get(name.group(1)) if name and hints else None  # D2: the one import line, as a hint
        declared = own(rel).get(name.group(1)) if own and name and not line else None  # U5: a constant of the file itself
        text += texts.IMPORT_HINT.format(line) if line else texts.OWN_NAME_HINT.format(declared) if declared else ""
        found.append(Finding("ruff", text, rel, symbol, int(m["line"]), code))
    return found


def _from_pytest(issue: str, workspace: Path) -> list[Finding]:
    """One finding per failed test: the deepest frame in the workspace (the code that raised, else the test) and
    the exception line."""
    parts = _PYTEST_SECTION.split(issue)
    found = []
    for name, body in zip(parts[1::2], parts[2::2]):
        frames = [(f, rel) for f in _PYTEST_FRAME.finditer(body) if (rel := _relative(f["file"], workspace))]
        excs = _PYTEST_EXC.findall(body)
        exc = _with_assert_values(excs[-1].strip() if excs else "", body)
        if not frames:
            found.append(Finding("pytest", f"{name.strip()}: {exc}"))
            continue
        frame, rel = frames[-1]
        symbol, code = locate(workspace, rel, int(frame["line"]))
        text = f"{name.strip()}: {exc}"
        # The code that raised was called from another module (not the test): the argument may be what is wrong.
        if len(frames) > 1 and frames[-2][1] != rel:
            caller_frame, caller = frames[-2]
            _symbol, call = locate(workspace, caller, int(caller_frame["line"]))
            hint = texts.TEST_CALL_HINT if is_test_file(caller) else texts.CALL_SITE_HINT
            text += hint.format(caller, caller_frame["line"], call)
        found.append(Finding("pytest", text, rel, symbol or frame["func"], int(frame["line"]), code))
    return found


def _with_assert_values(exc: str, body: str) -> str:
    """The exception line of a failed test with the values its `assert` compared. 01 of 8.12: pytest printed
    `assert -1.0 == 0.0`, the agent read only `failed` and never learned the reward was a loss."""
    m = _PYTEST_ASSERT.search(body) if not exc or exc.startswith("AssertionError") else None
    if m is None:
        return exc or "failed"
    values = m["values"].strip() + (f" ({m['where'].strip()})" if m["where"] else "")
    if len(values) > _ASSERT_CHARS:
        values = values[: _ASSERT_CHARS - 3] + "..."
    return f"{exc} ({values})" if exc else values


def _from_traceback(issue: str, workspace: Path) -> list[Finding]:
    """A traceback of the experiment: the deepest frame in the workspace and the last exception line. The head of a
    chained traceback is the library's frames (the mock of 03, 30.11: pandas' `get_loc`, and the 800 characters the
    coder saw ended before `KeyError: 'grid_size'`)."""
    if "Traceback (most recent call last)" not in issue:
        return []
    frames = [(f, rel) for f in _TB_FRAME.finditer(issue) if (rel := _relative(f["file"], workspace))]
    excs = _TB_EXC.findall(issue)
    exc = excs[-1].strip() if excs else issue.strip().splitlines()[-1].strip()
    if not frames:
        return [Finding("experiment", exc)]
    frame, rel = frames[-1]
    symbol, code = locate(workspace, rel, int(frame["line"]))
    return [Finding("experiment", exc, rel, symbol or frame["func"], int(frame["line"]), code)]


def _from_rule(issue: str) -> list[Finding]:
    """`RULE [file]: detail` of the spec gate and the oracles; per-example lines (`- Symbol: ...`) name symbols."""
    m = _RULE.match(issue.strip())
    if m is None:
        return []
    symbols = _SYMBOL_IN_DETAIL.findall(m["detail"])
    detail = m["detail"].strip()
    if len(set(symbols)) == 1:
        return [Finding("spec", f"{m['rule']}: {detail}", m["file"], symbols[0])]
    return [Finding("spec", f"{m['rule']}: {detail}", m["file"])]


def repair_findings(
    issues: list[object], workspace: Path, hints: Callable[[str], dict[str, str]] | None = None,
    own: Callable[[str], dict[str, str]] | None = None,
) -> list[Finding]:
    """The deterministic findings of a verification, located and each once; `hints(rel)` gives the import line of
    a name file `rel` uses undefined, `own(rel)` the constants its own planned interface declares."""
    found: list[Finding] = []
    for raw in issues:
        issue = str(raw)
        if issue.startswith("Ruff lint failure"):
            found += _from_ruff(issue, workspace, hints, own) or [Finding("ruff", issue[:600])]
        elif issue.startswith("Pytest failure") and "no tests ran" not in issue:
            found += _from_pytest(issue, workspace) or [Finding("pytest", issue[:800])]
        else:
            found += _from_rule(issue) or _from_traceback(issue, workspace) or [Finding("other", issue[:800])]
    unique: dict[tuple[str, str, int, str], Finding] = {}
    for f in found:
        unique.setdefault((f.file, f.symbol, f.line, f.text), f)
    return list(unique.values())


def headlines(issues: list[object], workspace: Path, limit: int = 4) -> list[str]:
    """What a person reads in the log instead of the first issue's raw text (pytest's own first line is its progress
    bar, `.FF..`): at most `limit` findings, each `file > symbol, line: code -- test: exception`."""
    return [str(f)[:300] for f in repair_findings(issues, workspace)[:limit]]


def focus_symbols(findings: list[Finding], target: str) -> list[str]:
    """The symbols of `target` a repair has to change: those the findings name (a method keeps its class prefix)."""
    return sorted({f.symbol for f in findings if f.file == target and f.symbol})


def without_symbols(source: str, symbols: dict[str, str]) -> str:
    """`source` with the code of each symbol replaced by a one-line comment: the repair already carries that code in
    `repair_focus`, and the whole file next to it sent it twice (§XXXVIII.2). The rest of the file stays: imports, the
    neighbours the symbol calls."""
    for name, code in sorted(symbols.items(), key=lambda item: -len(item[1])):
        if code:
            source = source.replace(code, f"# the code of `{name}` is in `task.repair_focus.symbols`", 1)
    return source


def symbol_sources(workspace: Path, rel: str, symbols: list[str]) -> dict[str, str]:
    """Current source of each symbol (`name` or `Class.method`) of a workspace file."""
    path = workspace / rel
    if not path.is_file() or not symbols:
        return {}
    source = path.read_text(encoding="utf-8", errors="replace")
    try:
        tree = ast.parse(source)
    except SyntaxError:
        return {}
    out: dict[str, str] = {}

    def _walk(nodes: list[ast.stmt], prefix: str) -> None:
        for node in nodes:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
                name = f"{prefix}{node.name}"
                if name in symbols:
                    out[name] = ast.get_source_segment(source, node) or ""
                if isinstance(node, ast.ClassDef):
                    _walk(node.body, f"{name}.")

    _walk(tree.body, "")
    return out
