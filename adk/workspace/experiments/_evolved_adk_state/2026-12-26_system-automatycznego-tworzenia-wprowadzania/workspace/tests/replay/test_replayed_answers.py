"""Answers real models sent in live runs, replayed through today's parser and write gate (§LVII.8, F9): each case is
one frozen call (`tests/replay/cases/<name>/`, made by `scripts/freeze_replay_case.py`) with the state it was made on
and what the harness should do with it. A case with `known_bug` is an expected failure until its audit item is fixed;
when the fix lands the test fails as XPASS and the marker goes."""

from __future__ import annotations

from pathlib import Path

import pytest

from adk.core.llm import _parse_model_answer
from adk.mocks.replay import STATE_FILE, load_case, replay_on_state
from tests.support.orchestrator_sandbox import _orch

CASES = sorted(p for p in (Path(__file__).parent / "cases").iterdir() if p.is_dir())


def _case_param(folder: Path) -> object:
    expect = load_case(folder)[2]
    marks = [pytest.mark.xfail(strict=True, reason=expect["known_bug"])] if expect.get("known_bug") else []
    return pytest.param(folder, id=folder.name, marks=marks)


@pytest.mark.parametrize("folder", [_case_param(f) for f in CASES])
def test_the_harness_decides_on_a_recorded_answer_as_expected(folder: Path, tmp_path: Path) -> None:
    before, call, expect = load_case(folder)

    verdict = replay_on_state(_orch(tmp_path), folder / STATE_FILE, before, call)

    assert verdict.saved == expect["saved"], f"{expect['why']}\n--- gate: {verdict.message[:1500]}"
    if not expect["saved"] and expect.get("message_has"):
        assert expect["message_has"] in verdict.message, verdict.message[:1500]


@pytest.mark.parametrize("folder", CASES, ids=[f.name for f in CASES])
def test_todays_parser_reads_a_recorded_answer_as_the_live_run_did(folder: Path) -> None:
    before, call, _ = load_case(folder)

    for recorded in [*before, call]:
        assert _parse_model_answer(recorded.agent, recorded.raw) == recorded.parsed, recorded.step
