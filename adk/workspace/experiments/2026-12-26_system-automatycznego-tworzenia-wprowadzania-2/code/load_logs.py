"""Load all LLM interaction records from the author's existing log files listed in LOG_FILES from parameters.py into a single dictionary containing a pandas DataFrame and a source file count."""
import json
import pandas as pd
from pathlib import Path
from parameters import LOG_FILES, AGENT_PHASE_MAP

REQUIRED_FIELDS: list[str] = ['elapsed_ms', 'agent', 'model_tier', 'model_name', 'provider']
_COLUMNS: list[str] = REQUIRED_FIELDS + ['phase', 'source_file']
BENCHMARK_LOG_DIRS: list[str] = []


def load_all_interactions() -> dict:
    """Read every JSONL file listed in LOG_FILES and collect all valid records into a single DataFrame.

    Returns dict with keys 'data' (pd.DataFrame) and 'n_source_files' (int).
    """
    records: list[dict] = []
    n_source_files: int = 0
    for file_path_str in LOG_FILES:
        for candidate in _resolve_candidates(file_path_str):
            if candidate.is_file():
                file_records = _read_jsonl(candidate)
                if file_records:
                    n_source_files += 1
                records.extend(file_records)
                break
    for dir_path_str in BENCHMARK_LOG_DIRS:
        for candidate in _resolve_candidates(dir_path_str):
            if candidate.is_dir():
                trace_file = candidate / 'agent_trace.jsonl'
                if trace_file.is_file():
                    file_records = _read_jsonl(trace_file)
                    if file_records:
                        n_source_files += 1
                    records.extend(file_records)
    if not records:
        return {'data': pd.DataFrame(columns=_COLUMNS), 'n_source_files': 0}
    for record in records:
        agent_name: str = record['agent']
        record['phase'] = AGENT_PHASE_MAP.get(agent_name, 'unknown')
    df = pd.DataFrame(records, columns=_COLUMNS)
    return {'data': df, 'n_source_files': n_source_files}


def _resolve_candidates(file_path_str: str) -> list[Path]:
    """Return ordered candidate paths for a LOG_FILES entry, trying CWD, workspace root, file parent, and ancestors."""
    p = Path(file_path_str)
    if p.is_absolute():
        return [p]
    _file_parent = Path(__file__).resolve().parent
    candidates: list[Path] = [
        Path.cwd() / p,
        _file_parent / p,
    ]
    current = _file_parent.parent
    for _ in range(5):
        candidates.append(current / p)
        current = current.parent
    seen: set[Path] = set()
    unique: list[Path] = []
    for c in candidates:
        resolved = c.resolve()
        if resolved not in seen:
            seen.add(resolved)
            unique.append(c)
    return unique


def _read_jsonl(file_path: Path) -> list[dict]:
    """Read a JSONL file and return records containing every REQUIRED_FIELDS key."""
    results: list[dict] = []
    try:
        with file_path.open(encoding='utf-8') as fh:
            for line in fh:
                line = line.strip()
                if not line:
                    continue
                try:
                    record = json.loads(line)
                except (json.JSONDecodeError, ValueError):
                    continue
                if not isinstance(record, dict):
                    continue
                if all((field in record for field in REQUIRED_FIELDS)):
                    filtered: dict = {field: record[field] for field in REQUIRED_FIELDS}
                    filtered['source_file'] = str(file_path)
                    results.append(filtered)
    except (OSError, IOError):
        pass
    return results
