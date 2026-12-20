"""Stage 0 of planning (§LIX.2 pt 2): the background researcher says what the state of the art is, the discoverer where
the work goes, the author chooses the direction, and the outline builds its baseline on the paper it names."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from adk.orchestration.planning import literature
from adk.orchestration.planning.literature import direction_paper, directions_of, reviewed
from adk.orchestration.planning.outline import outline_violations
from tests.support.orchestrator_sandbox import _orch

_PAPERS = [
    {"key": "smith2020", "title": "Q-learning for games", "year": "2020", "methodology": "tabular Q-learning",
     "claims": [{"id": 1, "sentence": "wins 90% of games"}, {"id": 2, "sentence": "in 1000 episodes"}]},
    {"key": "lee2021", "title": "Deep RL survey", "year": "2021", "claims": [{"id": 1, "sentence": "covers 50 methods"}]},
    {"key": "kim2019", "title": "Protein folding", "year": "2019"},
]
_ENTRY = {"approach": "a", "evaluated_on": "e", "limits": "l"}


def _direction(title: str, builds_on: str) -> dict[str, str]:
    return {"title": title, "builds_on": builds_on, "gap": "g", "proposal": "p", "hypothesis": "h", "metric": "win_rate"}


def test_the_review_keeps_only_what_the_cards_support() -> None:
    entries, off, queries = reviewed({
        "state_of_the_art": [
            {"key": "smith2020", "reported": [1, 7, "x"], **_ENTRY},  # 7 is no claim of smith2020
            {"key": "smith2020", "reported": [2], **_ENTRY},  # once
            {"key": "invented2024", "reported": [1], **_ENTRY},
            {"key": "lee2021", "reported": [], **_ENTRY},
        ],
        "off_topic": ["kim2019", "lee2021", "nobody"],  # a reviewed paper is not off the topic
        "more_queries": ["q1", " ", "q2", "q3"],
    }, _PAPERS)
    assert [(e["key"], e["reported"]) for e in entries] == [("smith2020", [1]), ("lee2021", [])]
    assert off == {"kim2019"} and queries == ["q1", "q2"]
    assert reviewed(None, _PAPERS) == ([], set(), [])


def test_a_direction_builds_on_a_reviewed_paper_or_says_why_none() -> None:
    found = directions_of({"directions": [
        _direction("A", "smith2020"), _direction("B", "kim2019"), _direction("C", "none: no paper fits"),
        _direction("A", "lee2021"), _direction("", "lee2021"), _direction("D", "lee2021"), _direction("E", "lee2021"),
    ]}, {"smith2020", "lee2021"})
    assert [d["title"] for d in found] == ["A", "C", "D"]  # kim2019 was not reviewed; a title once; at most three
    assert direction_paper(found[0]) == "smith2020" and direction_paper(found[1]) is None and direction_paper(None) is None


def _staged(tmp_path: Path, answers: dict[str, Any], choice: str | None = None):
    orch = _orch(tmp_path)
    calls: list[tuple[str, dict[str, Any]]] = []

    def agent(md: Any, payload: dict[str, Any], **_kw: Any) -> dict[str, Any]:
        calls.append((Path(md).stem, payload))
        return {"status": "ok", "output": answers[Path(md).stem]}

    orch._call_planning_agent = agent
    asked: list[dict[str, Any]] = []
    if choice is not None:
        orch.ask_author = lambda _question, options, by, _context, **_kw: asked.append({"options": options, "by": by}) or choice
    return orch, calls, asked


_ANSWERS = {
    "background_researcher": {"state_of_the_art": [{"key": "smith2020", "reported": [1], **_ENTRY}, {"key": "lee2021", **_ENTRY}], "off_topic": ["kim2019"]},
    "discoverer_researcher": {"directions": [_direction("Pierwszy", "smith2020"), _direction("Drugi", "lee2021")]},
}


def test_the_author_chooses_the_direction_and_off_topic_papers_leave_the_pool(tmp_path: Path) -> None:
    orch, calls, asked = _staged(tmp_path, _ANSWERS, choice="Drugi")
    bounds = {"available_packages": ["import numpy as np"], "experiment_time_limit_s": 600}
    out = orch._literature_stage("Temat", list(_PAPERS), bounds)
    assert [c[0] for c in calls] == ["background_researcher", "discoverer_researcher"]
    assert set(calls[1][1]) == {"user_prompt", "state_of_the_art", "available_packages", "experiment_time_limit_s"}
    assert calls[1][1]["state_of_the_art"][0]["title"] == "Q-learning for games"  # the discoverer sees what the paper is
    assert asked == [{"options": ["Pierwszy", "Drugi"], "by": "discoverer_researcher"}]
    assert out["direction"]["builds_on"] == "lee2021"
    assert [p["key"] for p in out["papers"]] == ["smith2020", "lee2021"]


def test_without_an_author_the_first_direction_stands(tmp_path: Path) -> None:
    orch, _calls, _asked = _staged(tmp_path, _ANSWERS)
    assert orch._literature_stage("Temat", list(_PAPERS), {})["direction"]["title"] == "Pierwszy"


def test_extra_queries_are_searched_and_the_papers_reviewed_again(tmp_path: Path, monkeypatch) -> None:
    first = {"state_of_the_art": [{"key": "smith2020", **_ENTRY}], "more_queries": ["classic baseline"]}
    second = {"state_of_the_art": [{"key": "new2022", **_ENTRY}, {"key": "smith2020", **_ENTRY}]}
    reviews = iter([first, second])
    orch, calls, _ = _staged(tmp_path, {"discoverer_researcher": {"directions": []}})
    searched: list[list[str]] = []
    monkeypatch.setattr(literature, "more_papers", lambda queries, _known: searched.append(queries) or [{"key": "new2022", "title": "New"}])
    orch._call_planning_agent = lambda md, payload, **_kw: calls.append((Path(md).stem, payload)) or {
        "status": "ok", "output": next(reviews) if Path(md).stem == "background_researcher" else {"directions": []}}
    out = orch._literature_stage("Temat", list(_PAPERS), {})
    assert searched == [["classic baseline"]]
    assert [c[0] for c in calls] == ["background_researcher", "background_researcher", "discoverer_researcher"]
    assert calls[1][1]["previous_review"][0]["key"] == "smith2020"
    assert [e["key"] for e in out["state_of_the_art"]] == ["new2022", "smith2020"] and out["direction"] is None


def test_an_empty_review_leaves_the_papers_as_found(tmp_path: Path) -> None:
    orch, calls, _ = _staged(tmp_path, {"background_researcher": {"state_of_the_art": []}})
    assert orch._literature_stage("Temat", list(_PAPERS), {}) == {"papers": _PAPERS}
    assert orch._literature_stage("Temat", [], {}) == {"papers": []} and len(calls) == 1  # nothing to review: no call


def test_the_outline_builds_its_baseline_on_the_chosen_direction() -> None:
    outline = {"modules": [{"file": "run.py", "purpose": "p", "depends_on": [], "provides": ["run() -> None"]}],
               "entrypoint": "run.py:run", "plots": "",
               "academic_blueprint": {"metrics": ["m"], "baseline_source": "lee2021",
                                      "planned_chapters": [{"index": 1, "title": "Wstęp", "role": "introduction"}]}}
    keys = {"smith2020", "lee2021"}
    assert any("research_direction" in f for f in outline_violations(outline, {}, True, keys, "smith2020"))
    assert not any("research_direction" in f for f in outline_violations(outline, {}, True, keys, "lee2021"))
    assert not any("research_direction" in f for f in outline_violations(outline, {}, True, keys, None))  # `none: <why>`


def test_the_researchers_prompts_name_every_input_the_code_sends(tmp_path: Path) -> None:
    orch, calls, _ = _staged(tmp_path, _ANSWERS)
    orch._literature_stage("Temat", list(_PAPERS), {"available_packages": [], "experiment_time_limit_s": 1})
    agents = Path(__file__).resolve().parents[2] / "adk" / "agents" / "planning"
    keys = {stem: set(payload) for stem, payload in calls}
    keys["background_researcher"].add("previous_review")
    unnamed = {stem: [k for k in sorted(ks) if f"`{k}`" not in (agents / f"{stem}.md").read_text(encoding="utf-8")] for stem, ks in keys.items()}
    assert {s: m for s, m in unnamed.items() if m} == {}
