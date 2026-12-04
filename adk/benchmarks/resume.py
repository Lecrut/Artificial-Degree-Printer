"""Resuming a benchmark task from the state of an earlier run, so that work already verified is not done again.

Three kinds of source hold that state:
- a **snapshot** (`logs/snapshots/<n>_<task>.zip`, written after every finished task): the state and sources of that
  moment, so a run can go back to a point where everything was still green;
- a **sandbox** (`_evolved_adk_state/<task>/` with `state/`, `agents/`, `workspace/`): a run that ended, crashed or was
  stopped, exactly as the harness left it;
- a **result folder** (`benchmarks/<slug>/`, from disk or a commit): `evolved_adk/{state,agents}` and the workspace
  laid out as `code/`, `thesis/`, `results/` (`output_bundle`), which is put back into the flat workspace here.

What is restored: the hypergraph, the task queue, the blueprint, the agent registry, the failure ledger, the evolution
history, the workspace files and the history of the run up to the resumed point (`events.jsonl`, `agent_trace.jsonl`,
`snapshots/`), so the resumed run goes on along the same timeline and the viewer shows what came before (2026-12-04).
What is not: the validation report and the promotor flag (they belong to one run), and the agent prompts (the current
ones are used, so a fix made after that run applies; only agents the current folder lacks come from the source). The
orchestrator then continues from the queue (`orchestration/resume`)."""

from __future__ import annotations

import json
import shutil
import tempfile
import zipfile
from pathlib import Path

from adk.orchestration.run.snapshots import STATE_FILES

# Rendered from thesis.md and the results: the run builds them again.
_DERIVED = {"thesis.compiled.md", "thesis.compiled.tex", "thesis.tex", "thesis.html", "thesis.pdf", "thesis.compiled.pdf"}
# Left at the top of a result folder by `output_bundle`: the run's papers (without them the resumed run had no citation
# keys and the final review asked for citations five rounds in a row, 02 of 4.12, §LVI P6) and the abstract.
_ROOT_FILES = ("literature.json", "abstract.json")
_SKIP = shutil.ignore_patterns("logs", "__pycache__", ".ruff_cache", ".pytest_cache", "llm_interactions.*")


class ResumeSourceError(ValueError):
    """The folder is not the state of a run that can be resumed."""


def _layout(source: Path) -> tuple[Path, Path | None]:
    """(state dir, agents dir) of the source, or raises."""
    if (source / "state" / "hypergraph.json").is_file():
        return source / "state", source / "agents"
    if (source / "evolved_adk" / "state" / "hypergraph.json").is_file():
        return source / "evolved_adk" / "state", source / "evolved_adk" / "agents"
    raise ResumeSourceError(f"{source}: no state/hypergraph.json (neither a sandbox nor a result folder of a run)")


def _record(line: str) -> dict:
    try:
        record = json.loads(line)
    except ValueError:  # a line cut off by a crash mid-write
        return {}
    return record if isinstance(record, dict) else {}


def _snapshot_number(name: str) -> int:
    return int(name.split("_", 1)[0]) if name[:3].isdigit() else 0


def _stage_history(logs: Path, target: Path, snapshot: str | None) -> None:
    """Events, agent calls and snapshots of the run, cut at `snapshot` (its `SNAPSHOT_SAVED`) when resuming from one."""
    events_file = logs / "events.jsonl"
    events = events_file.read_text(encoding="utf-8").splitlines(keepends=True) if events_file.is_file() else []
    if snapshot is not None:
        cut = next((i for i, line in enumerate(events) if _record(line).get("event") == "SNAPSHOT_SAVED"
                    and _record(line).get("file") == snapshot), None)
        if cut is None:
            return  # a snapshot the log does not know: no point on the timeline to continue from
        events = events[: cut + 1]
    if not events:
        return
    target.mkdir(parents=True, exist_ok=True)
    (target / "events.jsonl").write_text("".join(events), encoding="utf-8")
    last_step = max((int(_record(line).get("step") or 0) for line in events
                     if _record(line).get("event") == "LLM_CALL_START"), default=0)
    trace_file = logs / "agent_trace.jsonl"
    if trace_file.is_file():
        rows = [line for line in trace_file.read_text(encoding="utf-8").splitlines(keepends=True)
                if snapshot is None or int(_record(line).get("step") or 0) <= last_step]
        (target / "agent_trace.jsonl").write_text("".join(rows), encoding="utf-8")
    limit = _snapshot_number(snapshot) if snapshot is not None else None
    for path in sorted((logs / "snapshots").glob("*.zip")):
        if limit is None or _snapshot_number(path.name) <= limit:
            (target / "snapshots").mkdir(exist_ok=True)
            shutil.copy2(path, target / "snapshots" / path.name)


def _logs_of(src: Path) -> Path | None:
    """The logs folder of a source: next to a snapshot (`<run>/logs/snapshots/<n>.zip`), in a sandbox or a result folder."""
    if src.suffix == ".zip":
        return src.parent.parent if src.parent.name == "snapshots" else None
    return next((p for p in (src / "workspace" / "logs", src / "logs") if p.is_dir()), None)


def stage_source(source: str | Path) -> Path:
    """Copy of the source outside the sandbox: the sandbox is wiped at the start of a task, and the source may be it.
    The history of the run up to the resumed point goes to `history/` of the copy."""
    src = Path(source).resolve()
    staged = Path(tempfile.mkdtemp(prefix="adk_resume_"))
    if src.is_file() and src.suffix == ".zip":
        with zipfile.ZipFile(src) as archive:
            archive.extractall(staged / "source")  # `state/` and `workspace/`, as the snapshot wrote them
        try:
            _layout(staged / "source")
        except ResumeSourceError:
            shutil.rmtree(staged, ignore_errors=True)
            raise
    else:
        try:
            _layout(src)
        except ResumeSourceError:
            shutil.rmtree(staged, ignore_errors=True)
            raise
        shutil.copytree(src, staged / "source", ignore=_SKIP)
    logs = _logs_of(src)
    if logs is not None:
        _stage_history(logs, staged / "source" / "history", src.name if src.suffix == ".zip" else None)
    return staged / "source"


def _unbundle(source: Path, workspace: Path) -> None:
    """Inverse of `output_bundle`: code/ -> root, thesis sources and class files -> root, results -> root, and the
    workspace files the bundle leaves at the top of the folder (`_ROOT_FILES`)."""
    for name in _ROOT_FILES:
        if (source / name).is_file():
            shutil.copy2(source / name, workspace / name)
    if (source / "code").is_dir():
        shutil.copytree(source / "code", workspace, dirs_exist_ok=True)
    for path in (source / "thesis").glob("*") if (source / "thesis").is_dir() else []:
        if path.is_file() and path.name not in _DERIVED:
            shutil.copy2(path, workspace / path.name)
    if (source / "results" / "results.csv").is_file():
        shutil.copy2(source / "results" / "results.csv", workspace / "results.csv")
    if (source / "results" / "figures").is_dir():
        shutil.copytree(source / "results" / "figures", workspace / "figures", dirs_exist_ok=True)


def restore_run_state(source: str | Path, sandbox_root: str | Path) -> dict[str, int | str]:
    """Put the state of `source` (see the module doc) into a prepared sandbox. Returns what was restored, with
    `last_step` (the last agent call of the history, the resumed run numbers its calls after it)."""
    src, root = Path(source), Path(sandbox_root)
    state_dir, agents_dir = _layout(src)
    for name in STATE_FILES:
        if (state_dir / name).is_file():
            shutil.copy2(state_dir / name, root / "state" / name)
    # Agents the current folder does not have (a split specialist) come from the source; the rest stay current.
    if agents_dir is not None and agents_dir.is_dir():
        for path in agents_dir.rglob("*.md"):
            target = root / "agents" / path.relative_to(agents_dir)
            if not target.exists():
                target.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(path, target)
    workspace = root / "workspace"
    if (src / "workspace").is_dir():
        shutil.copytree(src / "workspace", workspace, dirs_exist_ok=True, ignore=_SKIP)
        kind = "sandbox"
    else:
        _unbundle(src, workspace)
        kind = "result"
    files = sum(1 for p in workspace.rglob("*") if p.is_file())
    last_step = 0
    if (src / "history").is_dir():
        shutil.copytree(src / "history", workspace / "logs", dirs_exist_ok=True)
        events = (workspace / "logs" / "events.jsonl").read_text(encoding="utf-8").splitlines()
        last_step = max((int(_record(line).get("step") or 0) for line in events), default=0)
    return {"kind": kind, "files": files, "last_step": last_step}


def discard_staged(staged: str | Path) -> None:
    shutil.rmtree(Path(staged).parent, ignore_errors=True)
