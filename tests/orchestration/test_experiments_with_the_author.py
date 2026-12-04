"""An experiment from the viewer: the topic the author pasted, the interviewer that may ask before planning, and the
file channel through which the author answers (`adk/benchmarks/experiment.py`, `adk/core/human.py`)."""

from __future__ import annotations

import json
import shutil
import threading
import time
from pathlib import Path

import pytest

from adk.benchmarks.experiment import GATE_APPROVE, experiment_spec, gate_by_human, interview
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
    set_llm_handler(lambda agent, *_: {"questions": questions} if agent == "topic_interviewer" else {})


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
    (tmp_path / "e").mkdir()
    (tmp_path / "e" / "experiment.json").write_text(json.dumps({"title": "T", "topic": "D"}), encoding="utf-8")
    prompt = interview(experiment_spec("e", root=tmp_path), adk_root)
    assert author == [("Baseline?", ["random", "heuristic"])]
    assert prompt.startswith("T\n\nD") and "- Baseline? -> heuristic" in prompt


def test_a_clear_topic_asks_nothing(adk_root: Path, tmp_path: Path, author):
    _interviewer_says([])
    (tmp_path / "e").mkdir()
    (tmp_path / "e" / "experiment.json").write_text(json.dumps({"title": "T", "topic": "D"}), encoding="utf-8")
    assert interview(experiment_spec("e", root=tmp_path), adk_root) == "T\n\nD" and author == []


@pytest.mark.usefixtures("author")
def test_the_promotor_gate_waits_for_the_author(adk_root: Path):
    assert gate_by_human(adk_root)("GATE_3_DEFENSE_APPROVAL", {}) is False  # the author picked the last option: stop
    set_human_handler(lambda *_: GATE_APPROVE)
    assert gate_by_human(adk_root)("GATE_3_DEFENSE_APPROVAL", {}) is True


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
