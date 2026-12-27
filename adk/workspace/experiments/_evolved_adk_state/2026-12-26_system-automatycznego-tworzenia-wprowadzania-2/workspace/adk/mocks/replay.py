"""Answers of a live run replayed through today's harness (§LVII.8, F9).

A live run logs every model call with its payload and its raw answer (`logs/llm_interactions.jsonl`) and zips the
state and the workspace after every finished task (`logs/snapshots/`, `SNAPSHOT_SAVED` in `events.jsonl`). One
builder answer replays as: the last snapshot taken before the call restored into an orchestrator, the raw answer
through the real parser and the real write gate, and the verdict (saved, or rejected with the gate's message).

No hand-written mistake: what is replayed is what the model really sent. A replay is per call, not a whole run:
after a change of prompts or of the task order a whole run no longer lines up with its answers, one call still does.

`freeze` copies one call and its snapshot into a case folder (benchmark logs are overwritten by every run);
`tests/replay/` replays every frozen case.
"""

from __future__ import annotations

import json
import shutil
import zipfile
from dataclasses import asdict, dataclass
from datetime import datetime, timedelta
from pathlib import Path
from typing import Any

from adk.core.llm import _parse_model_answer
from adk.orchestration.common import MaterializationError

BUILDERS = ("seed_coder", "seed_tester", "seed_writer")  # split children (`seed_coder_module_coder`) included
CALL_FILE = "call.json"
STATE_FILE = "state.zip"


@dataclass(frozen=True)
class RecordedCall:
    step: int
    started: str  # ISO time the call started (logged end minus its duration)
    agent: str
    task_id: str
    target_file: str
    payload: dict[str, Any]
    raw: str
    parsed: dict[str, Any] | None


@dataclass(frozen=True)
class Verdict:
    saved: bool
    message: str = ""


def recorded_calls(logs: Path) -> list[RecordedCall]:
    """Every builder call of a run that names its target file, in the order it was made."""
    calls = []
    for line in (logs / "llm_interactions.jsonl").read_text(encoding="utf-8").splitlines():
        row = json.loads(line)
        payload = row.get("user_payload")
        if not str(row.get("agent", "")).startswith(BUILDERS) or not isinstance(payload, dict) or not payload.get("target_file"):
            continue
        started = datetime.fromisoformat(row["timestamp"]) - timedelta(milliseconds=float(row.get("elapsed_ms") or 0))
        calls.append(RecordedCall(
            step=int(row["step_index"]), started=started.isoformat(), agent=row["agent"],
            task_id=str((payload.get("task") or {}).get("task_id", "")), target_file=str(payload["target_file"]),
            payload=payload, raw=str(row.get("raw_response") or ""), parsed=row.get("parsed_output"),
        ))
    return calls


def snapshot_before(logs: Path, started: str) -> tuple[Path, str] | None:
    """The last snapshot saved before `started` and when it was saved."""
    when = datetime.fromisoformat(started)
    found: tuple[Path, str] | None = None
    for line in (logs / "events.jsonl").read_text(encoding="utf-8").splitlines():
        event = json.loads(line)
        if event.get("event") == "SNAPSHOT_SAVED" and datetime.fromisoformat(event["ts"]) <= when:
            found = (logs / "snapshots" / event["file"], event["ts"])
    return found


def prelude(calls: list[RecordedCall], call: RecordedCall, since: str) -> list[RecordedCall]:
    """The builder calls made after the snapshot and before `call`. Snapshots are taken per finished task, but a
    task's earlier answers (a symbol edit that added an import) changed the file the later answer edits: replaying
    them first, through the same gate, rebuilds the state the call was really made on."""
    start, end = datetime.fromisoformat(since), datetime.fromisoformat(call.started)
    return [c for c in calls if start <= datetime.fromisoformat(c.started) < end]


def restore(snapshot: Path, state_dir: Path, workspace_dir: Path) -> None:
    """Unpack a snapshot: `state/*` into `state_dir`, `workspace/*` into `workspace_dir`."""
    with zipfile.ZipFile(snapshot) as archive:
        for name in archive.namelist():
            root, _, rel = name.partition("/")
            target = {"state": state_dir, "workspace": workspace_dir}.get(root)
            if target is not None and rel and not name.endswith("/"):
                (target / rel).parent.mkdir(parents=True, exist_ok=True)
                (target / rel).write_bytes(archive.read(name))


def replay(orch: Any, call: RecordedCall) -> Verdict:
    """The raw answer through today's parser and write gate, on the orchestrator's restored state."""
    orch.hypergraph = None  # read again from the restored state
    parsed = _parse_model_answer(call.agent, call.raw)
    try:
        orch._materialize_workspace_artifact(call.target_file, parsed, writer={"agent": call.agent, "task_id": call.task_id})
    except MaterializationError as exc:
        return Verdict(False, str(exc))
    return Verdict(True)


def replay_on_state(orch: Any, snapshot: Path, before: list[RecordedCall], call: RecordedCall) -> Verdict:
    """Restore `snapshot`, replay `before` in order (their verdicts only shape the state), then judge `call`."""
    restore(snapshot, orch.state_dir, orch.workspace_dir)
    for earlier in before:
        replay(orch, earlier)
    return replay(orch, call)


def freeze(logs: Path, step: int, dest: Path, expect: dict[str, Any]) -> Path:
    """Copy call `step` of a run, the calls before it since the last snapshot and that snapshot into `dest`.

    `expect`: `{"saved": bool, "message_has": str?, "known_bug": str?, "why": str}` — what the harness should do with
    this answer; `known_bug` names the audit item while today's harness still does otherwise."""
    calls = recorded_calls(logs)
    call = next((c for c in calls if c.step == step), None)
    if call is None:
        raise ValueError(f"no builder call with step_index {step} in {logs}")
    found = snapshot_before(logs, call.started)
    if found is None:
        raise ValueError(f"no snapshot before step {step} ({call.started})")
    snapshot, saved_at = found
    dest.mkdir(parents=True, exist_ok=True)
    record = {
        "source": {"logs": logs.as_posix(), "snapshot": snapshot.name},
        "expect": expect,
        "prelude": [asdict(c) for c in prelude(calls, call, saved_at)],
        "call": asdict(call),
    }
    (dest / CALL_FILE).write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.copyfile(snapshot, dest / STATE_FILE)
    return dest


def load_case(folder: Path) -> tuple[list[RecordedCall], RecordedCall, dict[str, Any]]:
    """(the calls before, the call, what is expected of it) of a frozen case."""
    record = json.loads((folder / CALL_FILE).read_text(encoding="utf-8"))
    return [RecordedCall(**c) for c in record["prelude"]], RecordedCall(**record["call"]), record["expect"]
