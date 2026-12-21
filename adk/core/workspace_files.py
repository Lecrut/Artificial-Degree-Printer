"""Names of the workspace files the harness reads and writes, and the small readers every layer shares."""

from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

THESIS_FILE = "thesis.md"
AUTHOR_THESIS_FILE = "author_thesis.md"  # the author's own thesis as it came in (§LXXVIII); thesis.md starts as a copy
AUTHOR_BIB_FILE = "author_references.bib"  # the author's bibliography, joined to references.bib when the plan writes it
RESULTS_FILE = "results.csv"  # the harness contract: the entrypoint writes it in the workspace root (§XIII.6)
BLUEPRINT_FILE = "academic_blueprint.json"
# A data file of the author above this size is copied whole into the workspace for the code, and no agent reads more
# than its head (`read_sample`): a 200 MB table must reach the experiment, not a prompt (2026-12-21). The intake reads
# smaller files as text; snapshots and the result folders in git leave the bigger ones out.
LARGE_FILE_BYTES = 2_000_000
SAMPLE_CHARS = 20_000  # of a large file, for an agent: a few hundred rows, far within any context window


def read_sample(path: Path, chars: int = SAMPLE_CHARS) -> str:
    """The head of a text file, read without loading the rest; a cut file says so on its last line."""
    with path.open(encoding="utf-8", errors="replace") as f:
        head = f.read(chars)
        cut = bool(f.read(1))
    return f"{head}\n[… sample: the first {chars} characters of {path.stat().st_size} bytes]" if cut else head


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


def file_shape(path: Path) -> str:
    """What a data file holds, in a few words: the columns and rows of a table, the keys or the length of a JSON."""
    suffix = path.suffix.lower()
    try:
        if path.stat().st_size > LARGE_FILE_BYTES:  # counted line by line: a large file is never held whole
            with path.open(encoding="utf-8", errors="replace") as f:
                first = f.readline()
                rows = sum(1 for line in f if line.strip())
            if suffix in (".csv", ".tsv"):
                return f"{rows} rows; columns: {first.strip()[:200]}"
            return f"{rows + 1} records" if suffix == ".jsonl" else f"{path.stat().st_size // 1_000_000} MB"
        text = path.read_text(encoding="utf-8", errors="replace")
        if suffix in (".csv", ".tsv"):
            lines = [line for line in text.splitlines() if line.strip()]
            return f"{len(lines) - 1} rows; columns: {lines[0][:200]}" if lines else "empty"
        if suffix == ".jsonl":
            return f"{len([line for line in text.splitlines() if line.strip()])} records"
        if suffix == ".json":
            data = json.loads(text)
            if isinstance(data, dict):
                return "object; keys: " + ", ".join(list(data)[:15])
            return f"list of {len(data)}" if isinstance(data, list) else type(data).__name__
    except (OSError, ValueError):
        return "unreadable"
    return ""


def read_csv_rows(csv_path: Path) -> tuple[list[str], list[dict[str, str]]]:
    """Header and rows of a CSV file; empty for a missing file."""
    if not csv_path.exists():
        return [], []
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        reader = csv.DictReader(f)
        headers = list(reader.fieldnames or [])
        rows = [dict(r) for r in reader]
    return headers, rows
