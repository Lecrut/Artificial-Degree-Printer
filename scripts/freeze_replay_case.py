"""Freeze one builder answer of a live run as a replay case in tests/replay/cases/<name>/ (§LVII.8, F9).

Usage (from the repository root):
    .venv/Scripts/python.exe scripts/freeze_replay_case.py --logs adk/workspace/benchmarks/01_rl_tictactoe/logs \
        --step 37 --name coder_self_in_method --saved yes --why "..." [--message-has TEXT] [--known-bug "G1 §LVII.4"]

`--step` is the `step_index` of the call in logs/llm_interactions.jsonl. `--saved` is what the harness SHOULD do with
the answer; with `--known-bug` today's harness still does otherwise and the test is an expected failure until the fix.
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from adk.mocks.replay import freeze  # noqa: E402

CASES = Path(__file__).resolve().parents[1] / "tests" / "replay" / "cases"


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("--logs", required=True, type=Path)
    parser.add_argument("--step", required=True, type=int)
    parser.add_argument("--name", required=True)
    parser.add_argument("--saved", required=True, choices=("yes", "no"))
    parser.add_argument("--why", required=True)
    parser.add_argument("--message-has", default="")
    parser.add_argument("--known-bug", default="")
    args = parser.parse_args()
    expect = {"saved": args.saved == "yes", "why": args.why}
    if args.message_has:
        expect["message_has"] = args.message_has
    if args.known_bug:
        expect["known_bug"] = args.known_bug
    print(freeze(args.logs, args.step, CASES / args.name, expect))


if __name__ == "__main__":
    main()
