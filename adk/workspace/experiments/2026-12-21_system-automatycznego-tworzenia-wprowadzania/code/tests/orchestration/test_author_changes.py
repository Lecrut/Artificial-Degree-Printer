"""12.12, the viewer's replace mode: the author's changes of the text are taken, never judged. The writer of the
section may only polish them (punctuation, capital letters, typos, endings); an answer that leaves one out is not
saved and goes back to the writer with the change it dropped."""

from __future__ import annotations

import json
from pathlib import Path

import pytest

from adk.orchestration.common import MaterializationError
from adk.orchestration.run.author_changes import changes_of_section, missing_changes, read_changes
from tests.orchestration.test_pause_and_author_import import _F1, _THESIS, _orch

_CHANGE = {"id": "Z1", "section": "3.1", "passage": "Celem jest więcej.", "replacement": "Celem jest dwa razy więcej niż w pracy bazowej.", "source": "text"}


def test_the_changes_are_read_apart_from_the_comments_and_numbered(tmp_path: Path):
    path = tmp_path / "comments.json"
    path.write_text(json.dumps([
        {"section": "3.1", "passage": "p", "comment": "komentarz"},
        {"section": "3.1", "passage": "Celem jest więcej.", "replacement": " Celem jest dużo. ", "comment": ""},
        {"section": "3.2", "passage": "a", "replacement": "b", "source": "markup"},
        {"section": "", "passage": "bez miejsca", "replacement": "x"},
    ]), encoding="utf-8")
    assert read_changes(path) == [
        {"id": "Z1", "section": "3.1", "passage": "Celem jest więcej.", "replacement": "Celem jest dużo.", "source": "text"},
        {"id": "Z2", "section": "3.2", "passage": "a", "replacement": "b", "source": "markup"},
    ]


@pytest.mark.parametrize("written, kept", [
    ("Celem jest dwa razy więcej niż w pracy bazowej.", True),
    ("celem jest, dwa razy więcej niż w pracy bazowej!", True),  # punctuation and capital letters
    ("Celem jest dwa razy wiecej niz w pracy bazowj.", True),  # typos
    ("Celem jest **dwa razy** więcej niż w pracy bazowej.", True),  # Markdown around it
    ("Celem jest więcej.", False),  # refused
    ("Celem jest trzy razy mniej niż w pracy bazowej.", False),  # the meaning changed
])
def test_a_change_holds_when_only_polished(written: str, kept: bool):
    before = "## Rozdział 3\n### 3.1 Cel\nCelem jest więcej.\n"
    assert (missing_changes(before, before.replace("Celem jest więcej.", written), [_CHANGE]) == []) is kept


def test_a_value_is_the_same_as_its_pointer_and_a_deletion_takes_the_passage_away():
    change = {**_CHANGE, "passage": "F1 0.91", "replacement": "F1 równe 0.91 na zbiorze testowym"}
    assert missing_changes("", f"Algorytm daje F1 równe {_F1} na zbiorze testowym.", [change]) == []
    deletion = {**_CHANGE, "passage": "Zdanie do usunięcia z tekstu.", "replacement": ""}
    text = "Zostaje. Zdanie do usunięcia z tekstu. Zostaje."
    assert missing_changes(text, "Zostaje. Zostaje.", [deletion]) == []
    assert missing_changes(text, text, [deletion]) == [deletion]
    assert missing_changes("", "", [{**_CHANGE, "source": "markup"}]) == []  # LaTeX markup alone: no text to check


def test_each_answer_carries_the_changes_of_its_section():
    changes = [{**_CHANGE, "section": s} for s in ("3", "3.1", "3.2", "4.1")]
    assert [c["section"] for c in changes_of_section(changes, "3", 2)] == ["3.2"]
    assert [c["section"] for c in changes_of_section(changes, "3", None)] == ["3", "3.1", "3.2"]


def test_an_answer_that_drops_the_authors_change_is_not_saved_and_one_that_takes_it_is(tmp_path: Path):
    orch = _orch(tmp_path)
    writer = {"agent": "seed_writer", "task_id": "P1_1", "author_changes": [_CHANGE]}
    thesis = orch.workspace_dir / "thesis.md"
    refused = {"edits": [{"find": "Celem jest więcej.", "replace": "Celem jest znacznie więcej."}]}
    with pytest.raises(MaterializationError, match="dwa razy więcej"):
        orch._materialize_workspace_artifact("thesis.md", refused, writer=writer)
    assert thesis.read_text(encoding="utf-8") == _THESIS  # nothing of it was written
    taken = {"edits": [{"find": "Celem jest więcej.", "replace": "Celem jest dwa razy więcej, niż w pracy bazowej."}]}
    orch._materialize_workspace_artifact("thesis.md", taken, writer=writer)
    assert "dwa razy więcej, niż" in thesis.read_text(encoding="utf-8")
    assert "author_changes" not in (orch._project_h().vertices["thesis.md#ch3"].last_writer or {})


def test_the_builder_gives_each_section_answer_its_own_changes(tmp_path: Path):
    orch = _orch(tmp_path)
    seen: list[list[str]] = []
    given: list[list[str]] = []

    def answer(_md, payload, _t, _n, _task, writer, *_a):
        seen.append([c["id"] for c in writer["author_changes"]])
        given.append([c["id"] for c in payload.get("author_changes", [])])
        return {"status": "ok"}

    orch._answer_and_write = answer
    orch._section_written = lambda *_a: None
    task = {"task_id": "P1_1", "target_node": "thesis.md#ch3", "assigned_agent": "seed_writer", "description": "Chapter 3.",
            "by_author": True, "revise_sections": [1, 2], "author_changes": [_CHANGE, {**_CHANGE, "id": "Z2", "section": "3.2"}]}
    orch._execute_builder_step(task, "LRM")
    assert seen == given == [["Z1"], ["Z2"]]  # the writer is given what the write checks


def test_the_mock_writer_takes_the_authors_changes_and_passes_the_check(tmp_path: Path):
    from adk.mocks.agents import with_author_changes

    orch = _orch(tmp_path)
    payload = {"task": {"description": "Revise. This call revises ONLY section 3.1 (Cel). Its current text"}, "author_changes": [_CHANGE]}
    answer = with_author_changes(payload)
    assert answer and answer["section_title"] == "3.1 Cel"
    orch._materialize_workspace_artifact("thesis.md", answer, writer={"agent": "seed_writer", "task_id": "P1_1", "author_changes": [_CHANGE]})
    assert "dwa razy więcej niż w pracy bazowej" in (orch.workspace_dir / "thesis.md").read_text(encoding="utf-8")
    assert with_author_changes({"task": payload["task"]}) is None
