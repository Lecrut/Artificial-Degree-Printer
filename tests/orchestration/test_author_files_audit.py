"""The author's files that are not code (§LXXVI): the implementation auditor says what each is, H holds them as `file`
vertices, the planner reads the answers; a folder of many files is one item and a failed answer blocks nothing."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adk.benchmarks.intake import HARNESS_FILES, workspace_files
from adk.hypergraph import check_invariants
from adk.hypergraph.build import build_from_plan
from adk.hypergraph.existing import GROUP_AT, add_existing_files, author_items
from adk.orchestration.planning import author_files
from adk.orchestration.planning.author_files import author_files_view, item_card, measures_view
from tests.support.orchestrator_sandbox import _orch


def _files(root: Path, files: dict[str, str]) -> None:
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")


def test_many_files_of_one_kind_in_a_folder_are_one_item_and_a_few_stay_single() -> None:
    cache = [f"adk/cache/{i}.json" for i in range(GROUP_AT)]
    items = author_items([*cache, "adk/agents/seed_writer.md", "adk/agents/seed_coder.md", "board.json"])
    assert items["adk/cache/*.json"] == cache and "adk/agents/seed_writer.md" in items and "board.json" in items
    assert len(items) == 4


def test_the_files_of_an_item_are_counted_by_code_with_who_reads_them(tmp_path: Path) -> None:
    _files(tmp_path, {"board.json": '{"width": 8, "height": 8}', "game.py": 'import json\nsize = json.load(open("board.json"))\n'})
    card = item_card(tmp_path, ["board.json"], {"game.py": (tmp_path / "game.py").read_text(encoding="utf-8")})
    assert card["read_by"] == ["game.py"] and card["files"] == 1 and "width" in card["shape"]


def test_a_json_that_a_module_reads_as_settings_is_audited_and_planned_from_not_taken_for_results(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    _files(orch.workspace_dir, {"board.json": '{"width": 8}', "NOTES.md": "# notes\n", "game.py": 'open("board.json")\n'})
    seen: list[dict[str, Any]] = []

    def agent(_agent_file: Path, payload: dict[str, Any], **_: Any) -> dict[str, Any]:
        seen.append(payload)
        return {"status": "ok", "output": {"role": "parameters" if payload["file"] == "board.json" else "documentation", "summary": f"Holds {payload['file']}."}}

    orch._call_agent = agent  # type: ignore[method-assign]
    items = orch._audit_author_files()
    assert items["board.json"]["role"] == "parameters" and items["NOTES.md"]["role"] == "documentation"
    assert next(p for p in seen if p["file"] == "board.json")["card"]["read_by"] == ["game.py"]
    assert author_files_view(items)["board.json"].startswith("parameters: ")
    assert orch._audit_author_files() == items and len(seen) == 2  # the record is kept: a resume reads nothing again
    h, _ = build_from_plan({}, None, [], [], [])
    assert add_existing_files(h, orch._author_items()) == ["NOTES.md", "board.json"]
    assert h.vertices["board.json"].kind == "file" and h.edges["I:board.json"].spec["role"] == "parameters"
    assert check_invariants(h) == []


def test_a_bad_answer_leaves_the_item_other_and_blocks_nothing(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    _files(orch.workspace_dir, {"a.json": "{}", "b.json": "{}"})
    answers = iter([{"status": "ok", "output": {"role": "a spreadsheet", "summary": "x"}}, {"status": "error"}])
    orch._call_agent = lambda *_a, **_k: next(answers)  # type: ignore[method-assign]
    items = orch._audit_author_files()
    assert {i["role"] for i in items.values()} == {"other"} and author_files_view(items) == {}
    assert json.loads(orch.author_files_path.read_text(encoding="utf-8"))["files"] == ["a.json", "b.json"]


def test_the_authors_notes_come_into_the_workspace_but_not_the_harness_files(tmp_path: Path) -> None:
    _files(tmp_path, {"prompts/agent.md": "You are an agent.", "thesis.md": "mine", "references.bib": "@a{b}", "notes.txt": "n", "paper.pdf": "x"})
    kept = workspace_files(tmp_path)
    assert "prompts/agent.md" in kept and "notes.txt" in kept
    assert not set(kept) & HARNESS_FILES and "paper.pdf" not in kept


def _audited(tmp_path: Path, files: dict[str, str], answer: dict[str, Any]) -> tuple[dict[str, Any], list[str]]:
    orch = _orch(tmp_path)
    _files(orch.workspace_dir, files)
    read: list[str] = []
    orch._call_agent = lambda _md, payload, **_k: read.append(payload["file"]) or {"status": "ok", "output": answer}  # type: ignore[method-assign]
    return orch._audit_author_files(), read


def test_what_a_file_lets_the_work_measure_is_kept_as_far_as_its_head_shows_it(tmp_path: Path) -> None:
    answer = {"role": "results", "summary": "Win rates of two methods.", "measures": [
        {"what": "win rate of each method", "how": "in_file", "key": "win_rate"},
        {"what": "loss rate", "how": "in_file", "key": "loss_rate"},  # no such column: only countable
        {"what": "games played", "how": "countable"},
        {"what": "anything", "how": "guessed"},
        {"what": "a fourth", "how": "countable"},
    ]}
    items, _ = _audited(tmp_path, {"results.csv": "method,win_rate\nq,0.8\n"}, answer)
    assert items["results.csv"]["measures"] == [
        {"what": "win rate of each method", "how": "in_file", "key": "win_rate"},
        {"what": "loss rate", "how": "countable"}, {"what": "games played", "how": "countable"},
    ]
    assert measures_view(items) == [
        "results.csv: win rate of each method (in_file: win_rate)", "results.csv: loss rate (countable)", "results.csv: games played (countable)",
    ]
    assert measures_view(items, budget=60) == ["results.csv: win rate of each method (in_file: win_rate)"]


def test_the_logs_of_the_authors_project_are_read_and_the_harness_logs_are_not(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(author_files, "MAX_DESCRIBED", 1)  # the one item read is the data, not the notes before it
    big = '{"event": "LLM_CALL_END", "prompt_tokens": 900}\n' * (author_files.MAX_BYTES // 40)
    files = {"logs/events.jsonl": "{}\n", "experiments/run1/logs/events.jsonl": big, "A_NOTES.md": "# notes\n"}
    items, read = _audited(tmp_path, files, {"role": "results", "summary": "Logged calls."})
    assert read == ["experiments/run1/logs/events.jsonl"] and "logs/events.jsonl" not in items
    assert items["A_NOTES.md"]["role"] == "other"  # listed, left unread
