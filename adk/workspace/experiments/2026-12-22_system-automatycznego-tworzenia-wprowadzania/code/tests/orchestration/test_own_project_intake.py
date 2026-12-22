"""§LXIV: the author's own project, dropped in the viewer or cloned, is audited (report only) and handed to the run."""

from __future__ import annotations

import json
import zipfile
from pathlib import Path

from adk.benchmarks.experiment import experiment_spec
from adk.benchmarks.intake import audit, author_material, extract_zip, main, project_files, workspace_files


def _project(root: Path) -> Path:
    files = {
        "src/model.py": "import numpy\nimport surely_not_installed_pkg\nfrom src import util\n",
        "src/util.py": "import json\n",
        "run.py": "from src.model import x\nif __name__ == '__main__':\n    pass\n",
        "broken.py": "def f(:\n",
        "tests/test_model.py": "import pytest\n",
        "data/games.csv": "a,b\n1,2\n",
        "notes/szkic.md": "# Szkic\nRemisy trzeba policzyć.\n",
        "paper.pdf": "%PDF",
        "old.doc": "binary",
        ".env": "KEY=secret",
        ".git/config": "[core]",
        "node_modules/x/index.py": "import y\n",
        "requirements.txt": "numpy>=1\n# comment\nnot-a-real-distribution-xyz==1.0\n",
    }
    for rel, text in files.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    return root


def test_files_are_sorted_by_kind_and_secrets_and_tool_folders_are_left_out(tmp_path: Path) -> None:
    kinds, skipped = project_files(_project(tmp_path / "project"))
    assert set(kinds["code"]) == {"src/model.py", "src/util.py", "run.py", "broken.py"}
    assert kinds["tests"] == ["tests/test_model.py"]
    assert kinds["config"] == ["requirements.txt"]
    assert kinds["data"] == ["data/games.csv"]
    assert sorted(kinds["notes"]) == ["notes/szkic.md", "paper.pdf"]
    assert kinds["unreadable"] == ["old.doc"]
    assert {"path": ".env", "why": "secret"} in skipped
    everything = [p for v in kinds.values() for p in v]
    assert not any(p.startswith((".git/", "node_modules/")) for p in everything)


def test_the_audit_reports_missing_packages_and_broken_files_without_installing(tmp_path: Path) -> None:
    project = _project(tmp_path / "project")
    report = audit(project)
    assert "surely_not_installed_pkg" in report["missing_imports"]
    assert "src" not in report["imports"] and "json" not in report["imports"]
    assert "not-a-real-distribution-xyz" in report["missing_declared"]
    assert report["syntax_errors"][0]["file"] == "broken.py"
    assert report["entrypoints"] == ["run.py"]
    assert (tmp_path / "report.json").is_file()


def test_a_zip_never_writes_outside_its_folder_and_drops_a_single_top_folder(tmp_path: Path) -> None:
    archive = tmp_path / "upload.zip"
    with zipfile.ZipFile(archive, "w") as z:
        z.writestr("repo-main/a.py", "x = 1\n")
        z.writestr("repo-main/../../evil.py", "boom\n")
    skipped = extract_zip(archive, tmp_path / "project")
    assert (tmp_path / "project" / "a.py").is_file()
    assert skipped == ["repo-main/../../evil.py"]
    assert not (tmp_path / "evil.py").exists()


def test_the_cli_extracts_the_upload_and_prints_the_report(tmp_path: Path, capsys) -> None:
    with zipfile.ZipFile(tmp_path / "upload.zip", "w") as z:
        z.writestr("main.py", "import numpy\n")
    main([str(tmp_path)])
    report = json.loads(capsys.readouterr().out)
    assert report["files"]["code"] == ["main.py"]
    assert not (tmp_path / "upload.zip").exists()


def test_an_experiment_with_input_starts_from_the_authors_project(tmp_path: Path) -> None:
    folder = tmp_path / "moja"
    _project(folder / "input")
    (folder / "experiment.json").write_text(json.dumps({"title": "Kółko", "topic": "RL", "input": "input"}), encoding="utf-8")
    spec = experiment_spec("moja", root=tmp_path)
    assert spec.task_type == "evolution"
    assert set(spec.initial_workspace_files) == set(workspace_files(folder / "input"))
    assert "data/games.csv" in spec.initial_workspace_files and ".env" not in spec.initial_workspace_files
    assert "Remisy trzeba policzyć" in spec.prompt and "surely_not_installed_pkg" in spec.prompt


def test_author_material_caps_the_notes(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / "notes").mkdir(parents=True)
    (project / "notes" / "long.md").write_text("x" * 50_000, encoding="utf-8")
    text = author_material(project, audit(project))
    assert len(text) < 13_000


def _office(path: Path, members: dict[str, str]) -> None:
    with zipfile.ZipFile(path, "w") as z:
        for name, xml in members.items():
            z.writestr(name, xml)


def test_word_opendocument_slides_and_notebooks_are_read_as_notes(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    w = 'xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main"'
    _office(project / "opis.docx", {"word/document.xml": f'<w:document {w}><w:body><w:p><w:r><w:t>Cel: </w:t></w:r><w:r><w:t>remisy</w:t></w:r></w:p><w:p><w:r><w:t>Druga linia</w:t></w:r></w:p></w:body></w:document>'})
    _office(project / "plan.odt", {"content.xml": '<o:document xmlns:o="urn:o" xmlns:text="urn:t"><text:h>Plan</text:h><text:p>Metoda Q</text:p></o:document>'})
    a = 'xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main"'
    _office(project / "slajdy.pptx", {
        "ppt/slides/slide10.xml": f'<s {a}><a:p><a:r><a:t>dziesiąty</a:t></a:r></a:p></s>',
        "ppt/slides/slide2.xml": f'<s {a}><a:p><a:r><a:t>drugi</a:t></a:r></a:p></s>',
    })
    (project / "analiza.ipynb").write_text(json.dumps({"cells": [{"cell_type": "markdown", "source": ["# Wyniki"]}, {"cell_type": "code", "source": ["x = 1"]}]}), encoding="utf-8")
    (project / "zepsuty.docx").write_bytes(b"not a zip")

    kinds, _ = project_files(project)
    material = author_material(project, audit(project))

    assert sorted(kinds["notes"]) == ["analiza.ipynb", "opis.docx", "plan.odt", "slajdy.pptx", "zepsuty.docx"]
    assert "Cel: remisy\nDruga linia" in material and "Plan\nMetoda Q" in material
    assert material.index("drugi") < material.index("dziesiąty")  # slides in their order, not the archive's
    assert "# Wyniki\n\nx = 1" in material and "nie da się odczytać" in material


def _pdf(text: str) -> bytes:
    """A one-page PDF with `text` in Helvetica, its cross-reference table computed."""
    stream = f"BT /F1 12 Tf 72 720 Td ({text}) Tj ET".encode("latin-1")
    objects = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(stream) + stream + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    out, offsets = b"%PDF-1.4\n", []
    for i, body in enumerate(objects, 1):
        offsets.append(len(out))
        out += b"%d 0 obj\n" % i + body + b"\nendobj\n"
    xref = len(out)
    out += b"xref\n0 %d\n0000000000 65535 f \n" % (len(objects) + 1) + b"".join(b"%010d 00000 n \n" % o for o in offsets)
    return out + b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objects) + 1, xref)


def test_a_pdf_of_the_author_is_read_as_a_note(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (project / "artykul.pdf").write_bytes(_pdf("Q-learning wins against the random baseline"))
    (project / "zepsuty.pdf").write_bytes(b"%PDF-1.4 truncated")

    material = author_material(project, audit(project))

    assert "Q-learning wins against the random baseline" in material
    assert "zepsuty.pdf ---\n(nie da się odczytać" in material


def test_a_folder_of_data_does_not_take_the_room_of_the_code(tmp_path: Path) -> None:
    """19.12: `adk/cache` (554 JSON files) came before the rest of the repository in the alphabet and used the one limit up."""
    project = tmp_path / "project"
    (project / "cache").mkdir(parents=True)
    for i in range(150):
        (project / "cache" / f"{i:03}.json").write_text("{}", encoding="utf-8")
    (project / "zeta").mkdir()
    (project / "zeta" / "core.py").write_text("X = 1\n", encoding="utf-8")
    kinds, skipped = project_files(project)
    assert kinds["code"] == ["zeta/core.py"]
    assert len(kinds["data"]) == 100
    assert {s["why"] for s in skipped} == {"too_many"} and len(skipped) == 50


def test_results_of_the_project_are_found_with_their_shape_and_told_to_the_planner(tmp_path: Path) -> None:
    project = tmp_path / "project"
    (project / "benchmarks").mkdir(parents=True)
    (project / "benchmarks" / "results.csv").write_text("method,metric,value\na,acc,0.9\nb,acc,0.8\n", encoding="utf-8")
    (project / "benchmarks" / "summary.json").write_text('{"runs": 3, "best": "a"}', encoding="utf-8")
    (project / "config.json").write_text("{}", encoding="utf-8")
    (project / "run.py").write_text("X = 1\n", encoding="utf-8")
    report = audit(project)
    assert report["results"] == [
        {"file": "benchmarks/results.csv", "shape": "2 rows; columns: method,metric,value"},
        {"file": "benchmarks/summary.json", "shape": "object; keys: runs, best"},
    ]  # `config.json` is data, not a measurement
    material = author_material(project, report)
    assert "benchmarks/results.csv (2 rows; columns: method,metric,value)" in material
    assert "Do not measure again" in material


def test_a_project_without_results_is_told_to_measure_its_own(tmp_path: Path) -> None:
    project = tmp_path / "project"
    project.mkdir()
    (project / "run.py").write_text("X = 1\n", encoding="utf-8")
    report = audit(project)
    assert report["results"] == []
    assert "a measurement run that produces them" in author_material(project, report)


def test_the_planner_reads_the_readme_first_and_sees_the_projects_folders(tmp_path: Path) -> None:
    """21.12: the notes went in the alphabet, three copies of coding guidelines used the room up and the README never
    came; the files were flat lists, and the plan took a benchmark's code under `runs/` for the project."""
    project = tmp_path / "project"
    files = {
        "README.md": "# Harness\nA system that writes theses.\n",
        "AGENTS.md": "guidelines " * 2000,
        "CLAUDE.md": "guidelines " * 2000,
        "core/__init__.py": '"""The harness core."""\n',
        "core/loop.py": "X = 1\n",
        "runs/01/README.md": "Output of a run: tic-tac-toe.\n",
        "runs/01/code/game.py": "X = 1\n",
    }
    for rel, text in files.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")

    material = author_material(project, audit(project))

    assert material.index("notatka autora: README.md") < material.index("notatka autora: AGENTS.md")
    assert "notatka autora: CLAUDE.md" not in material  # the same text as AGENTS.md
    assert "  core/ (kod 2): The harness core." in material
    assert "  runs/ (kod 1, notatki 1)" in material and "    01/ (kod 1, notatki 1): Output of a run: tic-tac-toe." in material
