"""The author's large data (a table of 200 MB): copied whole into the workspace for the code, read by an agent only as
its head, and kept out of snapshots and of the result folders in git (2026-12-21)."""

from __future__ import annotations

import json
from pathlib import Path

from adk.benchmarks import intake
from adk.benchmarks.experiment import experiment_spec
from adk.benchmarks.runner import _replace_results, seed_large_data
from adk.core import workspace_files
from adk.core.workspace_files import file_shape, read_sample
from adk.orchestration.building import builder
from adk.orchestration.run import snapshots
from adk.tools.building.output_bundle import organize_benchmark_output_bundle
from tests.support.orchestrator_sandbox import _orch

_ROWS = "".join(f"{i},0.{i % 10}\n" for i in range(300))


def test_a_large_data_file_is_copied_whole_and_not_read_as_text(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(intake, "MAX_FILE_BYTES", 100)
    monkeypatch.setattr(intake, "MAX_DATA_FILE_BYTES", 10_000)
    project = tmp_path / "moja" / "input"
    for rel, text in {"run.py": "print(1)\n", "data/small.csv": "a\n1\n", "data/big.csv": "a,b\n" + _ROWS, "data/huge.csv": "a\n" + "1\n" * 6000}.items():
        (project / rel).parent.mkdir(parents=True, exist_ok=True)
        (project / rel).write_text(text, encoding="utf-8")
    (tmp_path / "moja" / "experiment.json").write_text(json.dumps({"title": "T", "topic": "t", "input": "input"}), encoding="utf-8")

    spec = experiment_spec("moja", root=tmp_path)

    assert "data/small.csv" in spec.initial_workspace_files and "data/big.csv" not in spec.initial_workspace_files
    assert spec.initial_workspace_copies == {"data/big.csv": str(project / "data/big.csv")}
    assert {"path": "data/huge.csv", "why": "too_large"} in intake.audit(project)["skipped"]  # past the data limit too


def test_the_copies_reach_the_workspace_and_stay_out_of_git(tmp_path: Path) -> None:
    source = tmp_path / "big.csv"
    source.write_text("a,b\n" + _ROWS, encoding="utf-8")
    workspace = tmp_path / "ws"
    seed_large_data(workspace, {"data/big.csv": str(source)})
    assert (workspace / "data/big.csv").read_text(encoding="utf-8") == source.read_text(encoding="utf-8")
    assert (workspace / ".gitignore").read_text(encoding="utf-8") == "/data/big.csv\n"
    (workspace / "data/big.csv").write_text("changed by the run", encoding="utf-8")
    seed_large_data(workspace, {"data/big.csv": str(source)})  # a resume keeps what is there
    assert (workspace / "data/big.csv").read_text(encoding="utf-8") == "changed by the run"


def test_an_agent_reads_the_head_and_the_shape_is_counted_line_by_line(tmp_path: Path, monkeypatch) -> None:
    big = tmp_path / "big.csv"
    big.write_text("a,b\n" + _ROWS, encoding="utf-8")
    sample = read_sample(big, 50)
    assert sample.startswith("a,b\n0,0.0") and "[… sample: the first 50 characters of" in sample
    assert read_sample(big, 10**6) == big.read_text(encoding="utf-8")  # a small file whole, with no note
    monkeypatch.setattr(workspace_files, "LARGE_FILE_BYTES", 100)
    assert file_shape(big) == "300 rows; columns: a,b"


def test_the_red_team_and_the_snapshots_leave_the_large_table_out(tmp_path: Path, monkeypatch) -> None:
    monkeypatch.setattr(builder, "LARGE_FILE_BYTES", 100)
    monkeypatch.setattr(snapshots, "LARGE_FILE_BYTES", 100)
    orch = _orch(tmp_path)
    (orch.workspace_dir / "big.csv").write_text("a,b\n" + "1,2\n" * 20_000, encoding="utf-8")
    (orch.workspace_dir / "results.csv").write_text("method,value\nq,1\n", encoding="utf-8")
    csv_files = orch._collect_workspace_snapshot()["csv_files"]
    assert "[… sample:" in csv_files["big.csv"] and len(csv_files["big.csv"]) < 21_000
    assert csv_files["results.csv"] == "method,value\nq,1\n"
    ws = orch.workspace_dir
    assert not snapshots._source(ws / "big.csv", Path("big.csv")) and snapshots._source(ws / "results.csv", Path("results.csv"))


def test_the_authors_project_outlasts_the_results_of_a_run(tmp_path: Path) -> None:
    """27.12: the end of the first run deleted `input/`; the resumed one had no log to analyse and every metric was 0."""
    dest, sandbox = tmp_path / "moja", tmp_path / "ws"
    for path, text in {
        dest / "experiment.json": json.dumps({"title": "T", "input": "input"}), dest / "input/adk/logs/calls.jsonl": "{}\n",
        dest / "input/tool.py": "X = 1\n", dest / "code/old.py": "", dest / "stale.md": "", sandbox / "run.py": "Y = 2\n",
    }.items():
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(text, encoding="utf-8")

    _replace_results(sandbox, dest)
    organize_benchmark_output_bundle(dest)

    assert (dest / "input/tool.py").is_file() and (dest / "code/run.py").is_file()
    assert not (dest / "code/old.py").exists() and not (dest / "stale.md").exists() and not (dest / "code/input").exists()
    assert "adk/logs/calls.jsonl" in experiment_spec("moja", root=tmp_path).initial_workspace_files  # what a resume copies again
