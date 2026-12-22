"""Folders of an uploaded project that look like noise are found by their signs and left out when the author chooses so (§LXXVII)."""

from __future__ import annotations

from pathlib import Path

from adk.benchmarks.intake import audit, is_excluded, workspace_files
from adk.benchmarks.intake_folders import MANY_FILES, MIN_COPIES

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
    assert folders["cache"]["reasons"] == ["gitignored"] and folders["cache"]["suggested"]
    assert folders["runs/old"]["reasons"] == ["copy"] and folders["runs/old"]["files"] == MIN_COPIES
    assert not folders["runs"]["suggested"]  # its own files are none: what is in it is explained by the folder inside
    assert folders["records"]["reasons"] == ["many_files"]
    assert not folders["game"]["suggested"] and folders["game"]["reasons"] == []  # the project itself is shown, not suggested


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
