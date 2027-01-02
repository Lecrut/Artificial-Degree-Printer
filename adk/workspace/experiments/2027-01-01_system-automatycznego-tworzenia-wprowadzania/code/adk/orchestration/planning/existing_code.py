"""Code the workspace already has is its own specification: an existing module the plan imports joins the plan
with its source (brownfield projects)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from adk.core.workspace_files import is_test_file
from adk.hypergraph.model import module_import_path
from adk.orchestration.planning.interfaces import _plan_interfaces


# `import m` / `from m import x`.
_IMPORT_LINE = re.compile(r"^\s*(?:>>>\s*)?(?:from\s+([\w.]+)\s+import|import\s+([\w.]+))", re.MULTILINE)


def _with_existing(plan_out: dict[str, Any], existing: dict[str, str] | None) -> dict[str, Any]:
    """The plan with every existing workspace module its planned interfaces import added with its own source as its interface: code that is already there is its own specification (2026-11-21, 03: the
    plan imported the baseline `core` without declaring it, and three patches failed on "neither planned nor
    installed"). Not what those import in turn: `from adk.orchestrator import ...` brought 108 modules and 1.1 million
    characters of the author's project into the plan (22.12); H knows them without it (`add_existing_code`)."""
    if not existing:
        return plan_out
    interfaces = dict(_plan_interfaces(plan_out))
    # A bare file name is only a fallback: a planned module is what its import names, however many files of the author
    # share the name (22.12: `parameters` was taken for the one of an old benchmark, and every plan was rejected).
    names = {Path(rel).stem: rel for rel in existing} | {module_import_path(rel): rel for rel in [*existing, *interfaces]}
    found: dict[str, str] = {}
    for planned, source in interfaces.items():
        if existing.get(planned) == source:
            continue
        for dotted, plain in _IMPORT_LINE.findall(source):
            rel = names.get(dotted or plain)
            if rel and rel not in interfaces and not is_test_file(rel):
                found[rel] = existing[rel]
    return {**plan_out, "interfaces": {**interfaces, **found}} if found else plan_out
