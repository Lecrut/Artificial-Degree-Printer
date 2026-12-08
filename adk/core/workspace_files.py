"""Names of the workspace files the harness reads and writes, and the small readers every layer shares."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

THESIS_FILE = "thesis.md"
RESULTS_FILE = "results.csv"  # the harness contract: the entrypoint writes it in the workspace root (§XIII.6)
BLUEPRINT_FILE = "academic_blueprint.json"


def is_test_file(rel: str | Path) -> bool:
    """A pytest file: `test_*.py` or `*_test.py` (pytest's own default patterns)."""
    name = Path(rel).name
    return name.endswith(".py") and (name.startswith("test_") or name.endswith("_test.py"))


def read_json_or(path: Path, default: Any) -> Any:
    """The parsed JSON file, or `default` when it is missing or unreadable."""
    try:
        return json.loads(path.read_text(encoding="utf-8")) if path.is_file() else default
    except (OSError, ValueError):
        return default


def read_csv_rows(csv_path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Header and rows of a CSV file; empty for a missing file."""
    if not csv_path.exists():
        return [], []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = list(reader.fieldnames or [])
        rows = [dict(r) for r in reader]
    return headers, rows
