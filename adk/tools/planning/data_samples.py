"""What the author's data files really look like (§LXXIX): keys, a few records, and the values a short field takes.

24.12: the experiment counted repairs by `event_type`, `type` or `action`; the log says `event`. No prompt of the run
held one record of it, so every repair guessed again and the thesis reported 0 repairs. Files of one name (the
`results.csv` of four runs) are one sample: the first file's records and the values found in several of them."""

from __future__ import annotations

import csv
import json
from itertools import islice
from pathlib import Path
from typing import Any

SAMPLES_CHARS = 20_000  # all samples of one prompt
RECORDS = 3
FILES_READ = 4  # of one name, for the values
ROWS_READ = 3000  # of one file
BYTES_READ = 20_000_000  # of one file: a log of whole prompts has few, huge lines (27.12: 4 MB held 21 of 33 records, and
# the names of the agents, seen less than twice each, were left out and invented)
MAX_VALUES = 100  # a field with more distinct values is no category (the log of a run has 60 names of events)
FIELD_SHARE = 0.2  # of the records that hold the field: values of a rare one crowd out the names that matter
TOP_KEYS = 40  # of a JSON document; below its top level fewer
VALUE_CHARS = 40
TEXT_CHARS = 80
_ORDER = (".csv", ".tsv", ".jsonl", ".json")  # tables and logs hold the measurements


def _clip(value: Any, depth: int = 2, keys: int = 4) -> Any:
    """`value` cut to its shape: short texts, `keys` keys, two items of a list."""
    if isinstance(value, str):
        return value if len(value) <= TEXT_CHARS else value[:TEXT_CHARS] + "…"
    if isinstance(value, dict):
        if not depth:
            return f"object with {len(value)} keys"
        kept = {str(k)[:TEXT_CHARS]: _clip(v, depth - 1) for k, v in islice(value.items(), keys)}
        return {**kept, "…": f"{len(value) - keys} more keys"} if len(value) > keys else kept
    if isinstance(value, list):
        return [_clip(v, depth - 1) for v in value[:2]] + ([f"… {len(value)} items"] if len(value) > 2 else []) if depth else f"list of {len(value)}"
    return value


def _records(path: Path) -> list[dict[str, Any]]:
    """The first records of a table or a JSON-lines file."""
    with path.open(encoding="utf-8", errors="replace", newline="") as f:
        if path.suffix.lower() in (".csv", ".tsv"):
            return list(islice(csv.DictReader(f, delimiter="\t" if path.suffix.lower() == ".tsv" else ","), ROWS_READ))
        found, size = [], 0
        for line in islice(f, ROWS_READ):
            if (size := size + len(line)) > BYTES_READ:
                break
            if line.strip():
                found.append(json.loads(line))
        return [r for r in found if isinstance(r, dict)]


def _values(records: list[dict[str, Any]]) -> dict[str, list[str]]:
    """Field -> the values it takes, for the short text fields that repeat (an event name, a metric, a status)."""
    seen: dict[str, dict[str, int]] = {}
    for record in records:
        for key, value in record.items():
            if isinstance(value, str) and value:
                counts = seen.setdefault(str(key), {})
                counts[value] = counts.get(value, 0) + 1
    return {
        key: sorted(counts) for key, counts in seen.items()
        if len(counts) <= MAX_VALUES and sum(counts.values()) >= FIELD_SHARE * len(records) and max(map(len, counts)) <= VALUE_CHARS and sum(counts.values()) >= 2 * len(counts)
        and not all(v.replace(".", "", 1).lstrip("-").isdigit() for v in counts)
    }


def _sample(files: list[Path]) -> dict[str, Any]:
    if files[0].suffix.lower() == ".json":
        return {"content": _clip(json.loads(files[0].read_text(encoding="utf-8", errors="replace")), 3, TOP_KEYS)}
    first = _records(files[0])
    every = first + [r for f in files[1:FILES_READ] for r in _records(f)]
    values = _values(every)
    return {"records": [_clip(r, 2, TOP_KEYS) for r in first[:RECORDS]], **({"values": values} if values else {})}


def data_samples(workspace: Path, items: list[str], text: str | None = None) -> dict[str, dict[str, Any]]:
    """`{file: {records | content, values}}` for the author's data `items` (a path, or `folder/*.ext`), one entry per file name. With
    `text` (the interfaces a module works with) only the files it names. An unreadable file is left out."""
    by_name: dict[str, list[Path]] = {}
    for item in items:
        paths = sorted(workspace.glob(item)) if "*" in item else [workspace / item]
        name = item if "*" in item else Path(item).name
        # `folder/*.ext` of a hundred files is one kind of file; a text names its folder
        if text is not None and (Path(item).parent.name if "*" in item else name) not in text:
            continue
        by_name.setdefault(name, []).extend(p for p in paths if p.is_file() and p.suffix.lower() in _ORDER)
    samples: dict[str, dict[str, Any]] = {}
    size = 0
    for files in sorted((f for f in by_name.values() if f), key=lambda f: _ORDER.index(f[0].suffix.lower())):
        try:
            sample = _sample(files)
        except (OSError, ValueError, csv.Error):
            continue
        entry = {**({"files_of_this_name": len(files)} if len(files) > 1 else {}), **sample}
        size += (length := len(json.dumps(entry, ensure_ascii=False)))
        if size > SAMPLES_CHARS:
            size -= length  # a smaller one may still fit
            continue
        samples[files[0].relative_to(workspace).as_posix()] = entry
    return samples
