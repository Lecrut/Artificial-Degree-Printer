"""Folders of an uploaded project that look like noise are found by their signs and left out when the author chooses so (§LXXVII)."""

from __future__ import annotations

import json
from pathlib import Path

from adk.benchmarks import intake, intake_folders
from adk.benchmarks.experiment import experiment_spec
from adk.benchmarks.intake import audit, is_excluded, workspace_files
from adk.benchmarks.intake_folders import MANY_FILES, MIN_COPIES
from adk.core.workspace_files import MARKS_FILE
from adk.orchestration.run.snapshots import kept_in_snapshots

_SOURCE = "def f{n}() -> int:\n    return {n}\n"


def _project(root: Path) -> Path:
    files: dict[str, str] = {".gitignore": "cache/\n*.log\n", "game/rules.py": "import board\n\n\ndef play():\n    return board.size\n"}
    files |= {"game/board.py": "size = 8\n", "README.md": "# Game\n"}
    files |= {f"cache/{i}.json": "{}" for i in range(3)}  # named by the author's .gitignore
    files |= {f"runs/old/{n}.py": _SOURCE.format(n=n) for n in range(MIN_COPIES)}  # copies of the files below...
    files |= {f"game/mod{n}.py": _SOURCE.format(n=n) for n in range(MIN_COPIES)}  # ...which are in the project itself
    files |= {f"records/{i}.json": f'{{"i": {i}}}' for i in range(MANY_FILES)}  # a hundred files of one kind
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


def test_folders_with_a_sign_of_noise_are_found_with_their_reasons_and_the_rest_are_not_suggested(tmp_path: Path) -> None:
    folders = {f["path"]: f for f in audit(_project(tmp_path))["folders"]}
    assert folders["cache"]["reasons"] == ["gitignored"] and folders["cache"]["role"] == "skip"
    assert folders["runs/old"]["reasons"] == ["copy"] and folders["runs/old"]["files"] == MIN_COPIES
    assert folders["runs"]["role"] == "project"  # its own files are none: what is in it is explained by the folder inside
    assert folders["records"]["reasons"] == ["many_files"]
    assert folders["game"]["role"] == "project" and folders["game"]["reasons"] == []  # the project itself is shown, not suggested


def test_a_folder_the_author_leaves_out_is_not_in_the_run_and_the_report_says_so(tmp_path: Path) -> None:
    project = _project(tmp_path)
    everything = workspace_files(project)
    kept = workspace_files(project, ["records", "runs/"])
    assert not [rel for rel in kept if rel.startswith(("records/", "runs/"))] and len(kept) < len(everything)
    assert "game/rules.py" in kept and "README.md" in kept and any(rel.startswith("runs/") for rel in everything)
    report = audit(project, ["records"])
    assert report["exclude"] == ["records"] and {f["path"]: f["excluded"] for f in report["folders"]}["records"]
    assert all(not r["file"].startswith("records/") for r in report["results"])
    assert is_excluded("records/1.json", ["records"]) and not is_excluded("recordsX/1.json", ["records"])


def test_a_folder_that_a_kept_module_imports_from_names_the_importer(tmp_path: Path) -> None:
    project = _project(tmp_path)
    folders = {f["path"]: f for f in audit(project)["folders"]}
    assert folders["game"]["needed_by"] == []  # game's modules import each other: the importer is inside
    (project / "main.py").write_text("import rules\n", encoding="utf-8")
    folders = {f["path"]: f for f in audit(project)["folders"]}
    assert folders["game"]["needed_by"] == ["main.py"]


def test_every_folder_gets_the_role_it_looks_like(tmp_path: Path) -> None:
    """22.12: the logs of the author's own runs were in `.gitignore`, so they were left out as noise with the only
    measurements there were."""
    files = {".gitignore": "logs/\n", "app/core.py": "x = 1\n", "app/logs/a.jsonl": "{}\n", "data/games.csv": "a\n1\n", "app/big.bin": "x"}
    files |= {f"out/{run}/{f}": "{}" for run in ("a", "b") for f in ("academic_blueprint.json", "results.csv")}
    for rel, text in files.items():
        (tmp_path / "p" / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "p" / rel).write_text(text, encoding="utf-8")
    roles = {f["path"]: f["role"] for f in audit(tmp_path / "p")["folders"]}
    assert roles == {"app": "project", "app/logs": "results", "data": "project", "out": "earlier_run"}  # input data is no result


def test_size_alone_never_leaves_out_a_folder_with_code(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(intake_folders, "BIG_BYTES", 10)
    for rel in ("app/core.py", "bin/tool.exe"):
        (tmp_path / "p" / rel).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / "p" / rel).write_text("x = 1234567890\n", encoding="utf-8")
    assert {f["path"]: f["role"] for f in audit(tmp_path / "p")["folders"]} == {"app": "project", "bin": "skip"}


def test_what_the_author_marked_as_results_reaches_the_run_whole(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(intake, "MAX_RESULT_FILES", 1)
    monkeypatch.setitem(intake._LIMIT, "data", 1)
    project = tmp_path / "e" / "input"
    files = {f"pomiary/run{i}.json": "{}" for i in range(5)} | {"pomiary/run.log": "win 1\n", "pomiary/w.npy": "x", "pomiary/load.py": "Y = 1\n", "app/core.py": "X = 1\n", "app/results/old.csv": "a\n"}
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    definition = {"title": "T", "input": "input", "marks": {"pomiary": "results", "app": "nonsense"}}
    (tmp_path / "e" / "experiment.json").write_text(json.dumps(definition), encoding="utf-8")
    spec = experiment_spec("e", tmp_path)
    taken = json.loads(spec.initial_workspace_files[MARKS_FILE])
    assert taken["folders"] == {"pomiary": "results"}
    assert taken["results"] == sorted(["pomiary/run.log", "pomiary/w.npy", *(f"pomiary/run{i}.json" for i in range(5))])
    assert set(spec.initial_workspace_copies) == {"pomiary/w.npy"}  # no text: copied, never read into a prompt
    assert "never measure them again; code in them is not the project's: pomiary/" in spec.prompt
    assert "pomiary/run0.json" in spec.prompt and "old.csv (" not in spec.prompt


def test_a_resume_takes_from_the_project_what_no_snapshot_holds() -> None:
    """The author's measurements in a `logs/` are in no snapshot, and a resume took them for files the run had removed."""
    kept = {rel: kept_in_snapshots(Path(rel)) for rel in ("app/core.py", "lab/logs/run.json", "logs/lab/a.csv", "conf.yaml")}
    assert kept == {"app/core.py": True, "lab/logs/run.json": False, "logs/lab/a.csv": False, "conf.yaml": False}
