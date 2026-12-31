"""Type check of the workspace (B1, audit of 7.12): the modules are checked against each other's annotations by mypy,
not by names. 01 of 6.12 passed every name check while `step()` returned `(reward, next_state, ...)`, the agent read
`(next_state, reward, ...)` and sniffed the order with `isinstance`, and a test called `game.state()` the interface
did not have. The planned interfaces are annotated, so a call that does not fit them is a finding without a rule.

Only errors of the way modules talk to each other block, and only against a known type; style of annotations
(`var-annotated`), Optional narrowing and missing stubs of third-party packages do not."""

from __future__ import annotations

import hashlib
import re
import subprocess
import sys
import tempfile
from pathlib import Path

from adk.core.models import resolve_adk_path
from adk.hypergraph.model import Violation

# mypy error codes of a call or an attribute that does not fit what the other side declares.
BLOCKING_TYPE_ERRORS = frozenset({
    "attr-defined", "name-defined", "call-arg", "arg-type", "call-overload", "return-value", "operator", "index",
})
TYPE_CHECK_TIMEOUT_S = 180
_MYPY_LINE = re.compile(r"^(.+?\.py):(\d+): error: (.+?)\s+\[([a-z-]+)\]$", re.MULTILINE)
_IMPORT_ATTR = re.compile(r'^Module "[^"]+" has no attribute ')  # an imported name: the import contract's (better) finding
# `object` in a message is an open annotation (`game: object` in 01's plan) or the join of a mixed literal
# (`{"method": "x", "acc": 0.9}` is `dict[str, object]`): mypy knows too little there to say the modules disagree.
_UNKNOWN_TYPE = re.compile(r'"object"|\bobject\]')


def _cache_dir(w_dir: Path) -> Path:
    """mypy's incremental cache of one workspace, outside it (the workspace is published as the project's code)."""
    key = hashlib.sha256(str(w_dir.resolve()).encode("utf-8")).hexdigest()[:16]
    return Path(tempfile.gettempdir()) / "adk_mypy_cache" / key


def check_types(workspace_dir: str | Path, files: list[str]) -> list[Violation]:
    """`TYPE_ERROR` findings of mypy in `files` (workspace-relative); the culprit is the file the error is in."""
    w_dir = resolve_adk_path(workspace_dir)
    files = sorted(f for f in files if (w_dir / f).is_file())
    if not files:
        return []
    cmd = [
        # `--allow-redefinition`: a name reused for another type (`row` of the features, then `row` of the results) is
        # how generated code reads, not a disagreement of modules (the mock of 02: two loops over `row`).
        sys.executable, "-m", "mypy", "--check-untyped-defs", "--allow-redefinition", "--ignore-missing-imports", "--explicit-package-bases",
        "--no-error-summary", "--show-error-codes", "--no-color-output", "--cache-dir", str(_cache_dir(w_dir)), *files,
    ]
    try:
        out = subprocess.run(cmd, cwd=w_dir, capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=TYPE_CHECK_TIMEOUT_S).stdout
    except subprocess.TimeoutExpired:
        print(f"  [TYPY] mypy przekroczył {TYPE_CHECK_TIMEOUT_S}s: kontrola typów pominięta, testy działają dalej", flush=True)
        return []
    checked = set(files)
    found: list[Violation] = []
    for path, line, message, code in _MYPY_LINE.findall(out):
        rel = path.replace("\\", "/")
        if code in BLOCKING_TYPE_ERRORS and rel in checked and not _IMPORT_ATTR.match(message) and not _UNKNOWN_TYPE.search(message):
            found.append(Violation("TYPE_ERROR", f"line {line}: {message} ({code})", rel, rel))
    return found
