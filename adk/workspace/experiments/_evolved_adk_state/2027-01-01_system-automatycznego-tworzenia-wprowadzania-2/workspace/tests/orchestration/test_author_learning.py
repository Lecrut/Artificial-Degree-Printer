"""The author's review teaches the run, not one passage (13.12): a preference for the whole thesis joins the topic and
the final reviewer's `author_guidance`; the requests at several places one agent wrote are a pattern for the Evolution
Architect, who may give that agent a rule, split it or create one. On the real review of 02
(`tests/support/author_review_02.py`)."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adk.hypergraph import save
from adk.orchestration.common import _RunState
from adk.orchestration.evolution.critic_evolution import AUTHOR_CATEGORY
from adk.orchestration.run.author_requests import GUIDANCE_FILE
from tests.orchestration.test_author_requests import _orch
from tests.support import author_review_02 as review

C1 = review.REVIEW[0]["comment"]  # „… tak ma być wszędzie wpisane”: this passage, and the whole thesis


def _take(orch: Any, tmp_path: Path, name: str = "feedback", notes: list[str] = review.NOTES) -> _RunState:
    folder = tmp_path / name
    folder.mkdir()
    (folder / "comments.json").write_text(json.dumps(review.REVIEW), encoding="utf-8")
    (folder / "notes.json").write_text(json.dumps(notes), encoding="utf-8")
    state = _RunState(user_prompt="p", max_retries=1, multi_cycle_waves=True, tasks=[])
    assert orch._take_feedback_folder(state, folder) is True
    return state


def _evolutions(orch: Any) -> list[dict[str, Any]]:
    asked: list[dict[str, Any]] = []
    orch.enable_layer4 = True
    orch._run_evolution_step = lambda payload, *_a, **_k: asked.append(payload) or {}
    return asked


def _written_by(orch: Any, agent: str, vertices: list[str]) -> None:
    h = orch._project_h()
    for v in vertices:
        h.vertices[v].last_writer = {"agent": agent, "task_id": "T1"}
    save(h, orch.hypergraph_path)


def test_a_preference_for_the_whole_thesis_joins_the_topic_once(tmp_path: Path):
    orch = _orch(tmp_path)
    orch.current_user_prompt = "Temat."
    _take(orch, tmp_path)
    kept = json.loads((orch.state_dir / GUIDANCE_FILE).read_text(encoding="utf-8"))
    assert kept == [C1]
    assert orch.current_user_prompt.startswith("Temat.") and C1 in orch.current_user_prompt
    assert C1 in (orch.state_dir / "user_prompt.md").read_text(encoding="utf-8")  # a resumed run reads it
    # The comment is still a request about its own passage too.
    _take(orch, tmp_path, "again")
    assert json.loads((orch.state_dir / GUIDANCE_FILE).read_text(encoding="utf-8")) == [C1]
    assert orch.current_user_prompt.count(C1) == 1


def test_the_final_reviewer_holds_the_thesis_to_the_authors_guidance(tmp_path: Path):
    orch = _orch(tmp_path)
    _take(orch, tmp_path)
    seen: list[dict[str, Any]] = []
    orch._review_payload = lambda _sections: {"thesis": "x"}
    orch._call_agent = lambda _md, payload, **_k: seen.append(payload) or {"status": "ok", "output": {"accepted": True, "findings": []}}
    orch._read_thesis({1: "x"}, set(), True, [])
    assert seen[0]["author_guidance"] == [C1]


def test_requests_at_two_places_of_one_writer_call_the_architect_for_that_writer(tmp_path: Path):
    orch = _orch(tmp_path)
    asked = _evolutions(orch)
    _written_by(orch, "seed_writer", [f"thesis.md#ch1.{k}" for k in (1, 2, 3, 4)])
    _take(orch, tmp_path)
    [call] = asked  # one call for the round, not one per request
    pattern = call["pattern"]
    assert call["failed_agent"] == "seed_writer" and call["source"] == "author_review"
    assert pattern["category"] == AUTHOR_CATEGORY and pattern["occurrences"] >= 2
    # Z2 and C1 on their sections; the note on the whole chapter is one place, not one per section.
    assert pattern["tasks"].count("thesis.md#ch1") == 1 and {"thesis.md#ch1.1", "thesis.md#ch1.2"} <= set(pattern["tasks"])
    assert set(pattern["roles"].values()) == {"introduction"} and "role_record" in pattern  # for a split or a new agent
    assert any("(eng. Random Subspace Ensemble)" in e for e in pattern["examples"])  # the author's own words (Z2)
    assert len(set(pattern["examples"])) == len(pattern["examples"])
    log = json.loads(orch.failure_ledger_path.read_text(encoding="utf-8"))["category_log"]
    assert {e["category"] for e in log} == {AUTHOR_CATEGORY} and {e["agent"] for e in log} == {"seed_writer"}


def test_requests_spread_over_two_writers_teach_each_only_on_its_own_pattern(tmp_path: Path):
    orch = _orch(tmp_path)
    asked = _evolutions(orch)
    _written_by(orch, "seed_writer", ["thesis.md#ch1.4"])
    _written_by(orch, "method_writer", ["thesis.md#ch1.2"])
    _take(orch, tmp_path, notes=[])
    assert asked == []  # one place each: no pattern, no rule from a single request


def test_a_place_nobody_wrote_teaches_nobody(tmp_path: Path):
    orch = _orch(tmp_path)
    asked = _evolutions(orch)
    _take(orch, tmp_path)
    assert asked == [] and not orch.failure_ledger_path.exists()
