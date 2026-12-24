"""An experiment from the viewer: the topic the author pasted, the interviewer that may ask before planning, and the
file channel through which the author answers (`adk/benchmarks/experiment.py`, `adk/core/human.py`)."""

from __future__ import annotations

import json
import shutil
import threading
import time
from pathlib import Path

import pytest

from adk.benchmarks.experiment import MAX_ROUNDS, experiment_spec, interview
from adk.core.human import ANSWER_FILE, QUESTION_FILE, ask_human, set_human_handler
from adk.core.llm import set_llm_handler

_AGENTS = Path(__file__).resolve().parents[2] / "adk" / "agents"


@pytest.fixture
def adk_root(tmp_path: Path) -> Path:
    shutil.copytree(_AGENTS / "planning", tmp_path / "agents" / "planning")
    (tmp_path / "state").mkdir()
    return tmp_path


@pytest.fixture
def author():
    asked: list[tuple[str, list[str]]] = []

    def answer(question: str, options: list[str]) -> str:
        asked.append((question, options))
        return options[-1]

    set_human_handler(answer)
    yield asked
    set_human_handler(None)


def _interviewer_says(questions: list[object]) -> None:
    """One round of `questions`; once it has answers the interviewer understands."""
    set_llm_handler(lambda agent, _sp, payload, *_: (
        {"understood": bool(payload["conversation"]), "questions": [] if payload["conversation"] else questions}
        if agent == "topic_interviewer" else {}
    ))


def _experiment(tmp_path: Path):
    (tmp_path / "e").mkdir()
    (tmp_path / "e" / "experiment.json").write_text(json.dumps({"title": "T", "topic": "D"}), encoding="utf-8")
    return experiment_spec("e", root=tmp_path)


def test_the_definition_written_by_the_viewer_is_the_task(tmp_path: Path):
    folder = tmp_path / "2026-12-02_q-learning"
    folder.mkdir()
    (folder / "experiment.json").write_text(
        json.dumps({"title": "Q-learning", "topic": "Kółko i krzyżyk.", "document": "magisterska"}), encoding="utf-8"
    )
    spec = experiment_spec("2026-12-02_q-learning", root=tmp_path)
    assert (spec.task_id, spec.slug, spec.thesis_type, spec.template_name) == ("2026-12-02_q-learning",) * 2 + ("magisterska", "thesis_plodz")
    assert spec.prompt == "Q-learning\n\nKółko i krzyżyk."


def test_the_answers_reach_the_planner_with_the_topic(adk_root: Path, tmp_path: Path, author):
    _interviewer_says([
        {"question": "Baseline?", "options": ["random", "heuristic", "random"]},
        {"question": "Only one option", "options": ["yes"]},  # not a choice: never asked
        "not a question",
    ])
    prompt = interview(_experiment(tmp_path), adk_root)
    assert author == [("Baseline?", ["random", "heuristic"])]
    assert prompt.startswith("T\n\nD") and "- Baseline? -> heuristic" in prompt


def test_a_clear_topic_asks_nothing(adk_root: Path, tmp_path: Path, author):
    _interviewer_says([])
    (tmp_path / "e").mkdir()
    (tmp_path / "e" / "experiment.json").write_text(json.dumps({"title": "T", "topic": "D"}), encoding="utf-8")
    assert interview(experiment_spec("e", root=tmp_path), adk_root) == "T\n\nD" and author == []


def test_the_interviewer_asks_again_until_it_understands_and_hears_the_authors_own_words(adk_root: Path, tmp_path: Path):
    """9.12: a question has options, the author may answer in their own words, and the interviewer sees the whole
    conversation each round: an answer it does not understand gets a follow-up."""
    seen: list[list[dict]] = []

    def interviewer(_agent, _sp, payload, *_):
        seen.append(list(payload["conversation"]))
        if len(payload["conversation"]) == 0:
            return {"understood": False, "questions": [{"question": "Styl kodu?", "options": ["Klasy", "Funkcje"]}]}
        if len(payload["conversation"]) == 1:
            return {"understood": False, "questions": [{"question": "Czyli dataclasses?", "options": ["Tak", "Nie"]}]}
        return {"understood": True, "questions": []}

    set_llm_handler(interviewer)
    answers = iter(["funkcje, ale stan w dataclasses", "Tak"])
    set_human_handler(lambda _q, _o: next(answers))
    try:
        prompt = interview(_experiment(tmp_path), adk_root)
    finally:
        set_human_handler(None)
    assert seen == [[], [{"question": "Styl kodu?", "answer": "funkcje, ale stan w dataclasses"}], seen[2]] and len(seen[2]) == 2
    assert "- Styl kodu? -> funkcje, ale stan w dataclasses" in prompt and "- Czyli dataclasses? -> Tak" in prompt


@pytest.mark.usefixtures("author")
def test_an_interviewer_that_never_understands_stops_at_the_safety_net(adk_root: Path, tmp_path: Path):
    set_llm_handler(lambda *_: {"questions": [{"question": "Znowu?", "options": ["a", "b"]}]})
    prompt = interview(_experiment(tmp_path), adk_root)
    assert prompt.count("- Znowu? -> b") == MAX_ROUNDS


def test_an_own_answer_is_taken_only_where_the_question_allows_it():
    from adk.core.human import accepted_answer

    assert accepted_answer("c", ["a", "b"], free_text=False) is None
    assert accepted_answer("  własne  ", ["a", "b"], free_text=True) == "własne"
    assert accepted_answer("   ", ["a", "b"], free_text=True) is None and accepted_answer("a", ["a"], free_text=False) == "a"


def test_several_options_may_be_ticked_where_they_go_together():
    """A question about metrics should not force one: with `multiple` the author ticks several (9.12)."""
    from adk.benchmarks.experiment import _questions
    from adk.core.human import accepted_answer

    assert accepted_answer("a; b", ["a", "b", "c"], free_text=False, multiple=True) == "a; b"
    assert accepted_answer("a; x", ["a", "b"], free_text=False, multiple=True) is None
    assert accepted_answer("a; b", ["a", "b"], free_text=False) is None
    asked = _questions({"questions": [
        {"question": "Metryki?", "options": ["wygrane", "remisy"], "multiple": True},
        {"question": "Zbiór?", "options": ["A", "B"]},
    ]})
    assert [q[3] for q in asked] == [True, False]


def test_the_viewer_answers_through_the_state_folder(tmp_path: Path):
    """No handler: the question waits in `state/` until a matching answer appears; a stale answer is ignored."""
    (tmp_path / ANSWER_FILE).write_text(json.dumps({"id": "old", "choice": "a"}), encoding="utf-8")

    def viewer() -> None:
        asked: dict = {}
        while not asked:
            time.sleep(0.01)
            try:
                asked = json.loads((tmp_path / QUESTION_FILE).read_text(encoding="utf-8"))
            except (OSError, ValueError):
                continue
        assert asked["options"] == ["a", "b"] and asked["asked_by"] == "test"
        (tmp_path / ANSWER_FILE).write_text(json.dumps({"id": asked["id"], "choice": "b"}), encoding="utf-8")

    thread = threading.Thread(target=viewer)
    thread.start()
    assert ask_human(tmp_path, "Which?", ["a", "b"], asked_by="test", poll_s=0.01) == "b"
    thread.join()
    assert not (tmp_path / QUESTION_FILE).exists()


def test_a_question_shows_the_author_why_it_is_asked(adk_root: Path, tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    """9.12: questions came without context; the interviewer's `why` is shown beside the question."""
    import adk.benchmarks.experiment as experiment

    shown: list[str] = []
    monkeypatch.setattr(experiment, "ask_human", lambda *_a, details="", **_k: shown.append(details) or "Tak")
    _interviewer_says([{"question": "Funkcje strzałkowe?", "options": ["Tak", "Nie"], "why": "styl kodu modułów"}])
    interview(_experiment(tmp_path), adk_root)
    assert shown == ["**Dlaczego pytam:** styl kodu modułów"]
