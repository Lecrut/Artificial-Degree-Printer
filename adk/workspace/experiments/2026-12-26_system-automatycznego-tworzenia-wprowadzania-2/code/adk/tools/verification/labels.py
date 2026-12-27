"""The words a reader sees for the names of the code (§LXXXI): `LABELS` of the parameters module, `{"repair_ratio":
"Udział napraw"}`. The results keep the names (pointers and checks need them); tables and charts print the words."""

from __future__ import annotations

import ast
from pathlib import Path

from adk.core.workspace_files import BLUEPRINT_FILE, read_json_or

LABELS = "LABELS"


def labels_in(source: str) -> dict[str, str]:
    """The literal `LABELS` of a module's source, or {}."""
    try:
        tree = ast.parse(source or "")
    except SyntaxError:
        return {}
    for node in tree.body:
        target = node.target if isinstance(node, ast.AnnAssign) else node.targets[0] if isinstance(node, ast.Assign) else None
        if isinstance(target, ast.Name) and target.id == LABELS and node.value is not None:
            try:
                value = ast.literal_eval(node.value)
            except ValueError:
                return {}
            return {str(k): str(v).strip() for k, v in value.items() if str(v).strip()} if isinstance(value, dict) else {}
    return {}


def labels_of(workspace: Path) -> dict[str, str]:
    """The labels of the project in `workspace`: those of the parameters module its blueprint names."""
    blueprint = read_json_or(workspace / BLUEPRINT_FILE, {})
    parameters = str(blueprint.get("parameters") or "") if isinstance(blueprint, dict) else ""
    for path in (workspace / parameters, workspace / "code" / parameters) if parameters.endswith(".py") else ():
        if path.is_file():
            return labels_in(path.read_text(encoding="utf-8", errors="replace"))
    return {}


def shown(name: str, labels: dict[str, str]) -> str:
    """What the reader sees for `name`: its label, else the name with spaces instead of underscores."""
    return labels.get(name) or name.replace("_", " ")


def labels_missing(source: str, names: list[str]) -> list[str]:
    """The `names` without a label that is words (another identifier is none)."""
    labels = labels_in(source)
    return [n for n in dict.fromkeys(names) if not labels.get(n) or "_" in labels[n]]
