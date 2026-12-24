"""The author's files that are not code (§LXXVI): the implementation auditor says what each is, H holds them as `file`
vertices, the planner reads the answers; a folder of many files is one item and a failed answer blocks nothing."""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from adk.benchmarks.intake import HARNESS_FILES, workspace_files
from adk.core.workspace_files import MARKS_FILE, mark_of
from adk.hypergraph import check_invariants
from adk.hypergraph.build import build_from_plan
from adk.hypergraph.existing import GROUP_AT, add_existing_files, author_items, existing_modules
from adk.orchestration.planning import author_files
from adk.orchestration.planning.author_code import ignores_project
from adk.orchestration.planning.author_files import author_files_view, ignores_results, item_card, measures_view, results_view
from adk.orchestration.planning.phase import _existing_code, existing_code_cards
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


def test_the_projects_own_files_are_read_before_those_of_earlier_runs(tmp_path: Path, monkeypatch: Any) -> None:
    """22.12: the logs and states of old benchmarks took all 40 places; `CODEBASE_MAP.md` stayed unread."""
    monkeypatch.setattr(author_files, "MAX_DESCRIBED", 1)
    files = {"runs/a/academic_blueprint.json": "{}", "runs/a/state.json": "{}", "MAP.md": "# map\n"}
    assert _audited(tmp_path, files, {"role": "documentation", "summary": "A map."})[1] == ["MAP.md"]


def test_the_results_of_earlier_runs_are_read_before_the_settings_of_the_project(tmp_path: Path, monkeypatch: Any) -> None:
    """22.12, replayed: with the project's own files in front, `tsconfig.json` was read and no table of results."""
    monkeypatch.setattr(author_files, "MAX_DESCRIBED", 1)
    files = {"runs/a/academic_blueprint.json": "{}", "runs/a/results.csv": "m\n1\n", "tsconfig.json": "{}", "MAP.md": "# map\n"}
    assert _audited(tmp_path, files, {"role": "results", "summary": "A table."})[1] == ["runs/a/results.csv"]
    items = {"a.md": {"role": "documentation", "summary": "x" * 50}, "z.csv": {"role": "results", "summary": "wins"}}
    assert list(author_files_view(items, budget=40)) == ["z.csv"]  # the room for the planner goes to the results too


def test_the_authors_code_is_read_by_package_and_left_alone_until_it_changes(tmp_path: Path) -> None:
    orch = _orch(tmp_path)
    _files(orch.workspace_dir, {"app/a.py": "def run():\n    return 1\n", "app/b.py": "from app.a import run\n", "main.py": "from app.a import run\n",
                                "runs/x/academic_blueprint.json": "{}", "runs/x/code/a.py": "X = 1\n"})
    read: list[dict[str, Any]] = []
    orch._call_agent = lambda _md, payload, **_k: read.append(payload) or {"status": "ok", "output": {"role": "code", "summary": "Runs."}}  # type: ignore[method-assign]
    orch._record_author_code()
    said = orch._audit_author_code(existing_code_cards(_existing_code(orch.workspace_dir)))
    assert sorted(said) == ["*.py", "app/*.py"] and len(read) == 2  # a package each, and not the code of an earlier run
    assert next(p for p in read if p["file"] == "app/*.py")["card"]["used_by"] == ["*.py"]
    assert orch._untouched_author_code() == {"app/a.py", "app/b.py", "main.py", "runs/x/code/a.py"}
    (orch.workspace_dir / "app/a.py").write_text("def run():\n    return 2\n", encoding="utf-8")
    assert "app/a.py" not in orch._untouched_author_code()  # changed by the run: the gates judge it


def test_a_plan_beside_the_authors_project_is_told_so() -> None:
    plan = {"modules": [{"file": "sim.py", "purpose": "Simulates.", "depends_on": []}]}
    own = {"app/a.py": "", "tests/test_a.py": ""}
    assert "beside the project" in ignores_project(plan, own, {})
    assert not ignores_project(plan, {}, {}) and not ignores_project(plan, {"tests/test_a.py": ""}, {})
    for uses in ({"depends_on": ["app/a.py"]}, {"file": "app/a.py"}, {"purpose": "Loads out/results.csv."}):
        assert not ignores_project({"modules": [{**plan["modules"][0], **uses}]}, own, {"out/results.csv": {}})


def _marked(root: Path, files: dict[str, str], marks: dict[str, str]) -> None:
    _files(root, {**files, MARKS_FILE: json.dumps({"folders": marks, "results": sorted(f for f in files if mark_of(f, marks) == "results")})})


def test_the_nearest_mark_says_what_a_folder_is_and_the_guess_fills_what_nobody_marked(tmp_path: Path) -> None:
    files = {"app/a.py": "X = 1\n", "lab/run.py": "Y = 1\n", "lab/core/b.py": "Z = 1\n", "old/academic_blueprint.json": "{}", "old/c.py": "C = 1\n",
             "mine/academic_blueprint.json": "{}", "mine/d.py": "D = 1\n"}
    _marked(tmp_path, files, {"lab": "results", "lab/core": "project", "mine": "project"})
    assert sorted(_existing_code(tmp_path)) == ["app/a.py", "lab/core/b.py", "mine/d.py"]
    assert sorted(existing_modules(tmp_path, set())) == ["app/a.py", "lab/core/b.py", "mine/d.py"]  # H and the planner see the same


def test_marked_results_are_read_first_also_from_logs_and_keep_their_role(tmp_path: Path, monkeypatch: Any) -> None:
    monkeypatch.setattr(author_files, "MAX_DESCRIBED", 1)
    orch = _orch(tmp_path)
    _marked(orch.workspace_dir, {"logs/lab/run.log": "win 1\n", "table.csv": "a\n1\n"}, {"logs/lab": "results"})
    _files(orch.workspace_dir, {"logs/events.jsonl": "{}\n"})  # the harness's own
    read: list[str] = []
    orch._call_agent = lambda _md, payload, **_k: read.append(payload["file"]) or {"status": "ok", "output": {"role": "other", "summary": "Lines."}}  # type: ignore[method-assign]
    items = orch._audit_author_files()
    assert read == ["logs/lab/run.log"] and items["logs/lab/run.log"]["role"] == "results" and set(items) == {"logs/lab/run.log", "table.csv"}
    assert results_view(orch.workspace_dir) == {"existing_results": ["logs/lab/run.log"]}


def test_an_outline_that_would_measure_again_is_told_so() -> None:
    plan = {"modules": [{"file": "sim.py", "purpose": "Runs 1000 games.", "depends_on": []}]}
    assert "measure again" in ignores_results(plan, ["lab/run.json"]) and not ignores_results(plan, [])
    for purpose in ("Loads lab/run.json.", "Loads every table of lab/."):
        assert not ignores_results({"modules": [{**plan["modules"][0], "purpose": purpose}]}, ["lab/run.json"])
