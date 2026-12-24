"""What did a run cost? Tokens and model time by layer, by agent, and by what fills the prompts (`adk/core/resources`).

Works on a finished run and on one still going (it reads `events.jsonl`). A run from before 23.12 has no tokens there:
they are taken from its `llm_interactions.jsonl`.

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/resources.py                         # every task in adk/workspace/benchmarks
    .venv/Scripts/python.exe scripts/resources.py <run folder or its logs/> ...
"""

from __future__ import annotations

import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
from adk.core.resources import read_events, resources_of, resources_text  # noqa: E402


def _with_tokens(events: list[dict[str, Any]], interactions: Path) -> list[dict[str, Any]]:
    """The events with the tokens (and the layer) of an older run's interactions, matched by the call's step."""
    if any("prompt_tokens" in e for e in events) or not interactions.is_file():
        return events
    calls = {}
    with interactions.open(encoding="utf-8") as f:
        for line in f:
            call = json.loads(line)
            calls[call.get("step_index")] = {
                "prompt_tokens": call.get("prompt_tokens"), "completion_tokens": call.get("completion_tokens"),
                "layer": Path(str(call.get("agent_md") or "").replace("\\", "/")).parent.name,
            }
    return [{**e, **calls.get(e.get("step"), {})} if str(e.get("event")).startswith("LLM_CALL") else e for e in events]


def main(argv: list[str]) -> None:
    sys.stdout.reconfigure(encoding="utf-8")
    folders = [Path(a) for a in argv] or sorted(p for p in (ROOT / "adk" / "workspace" / "benchmarks").glob("[0-9]*") if p.is_dir())
    for folder in folders:
        logs = next((p for p in (folder / "logs", folder / "workspace" / "logs", folder) if (p / "events.jsonl").is_file()), None)
        if logs is None:
            print(f"{folder}: brak events.jsonl")
            continue
        print(f"{folder.name}\n{resources_text(resources_of(_with_tokens(read_events(logs / 'events.jsonl'), logs / 'llm_interactions.jsonl')))}\n")


if __name__ == "__main__":
    main(sys.argv[1:])
