"""A metric that is 0 in every run comes with where its data may be missing (19.12: a results directory the workspace did not have)."""

from __future__ import annotations

from pathlib import Path

from adk.orchestration.common import _degenerate_metrics
from adk.tools.verification.missing_inputs import missing_inputs

_PARAMETERS = (
    'from pathlib import Path\n\nRESULTS_DIR = Path("data/benchmarks")\nBOARD_FILE = "board.json"\nOUTPUT_DIR = "out"\n'
    'EMPTY_DIR = "data/empty"\n'
)
_LOADER = 'import json\n\n\ndef load():\n    with open("scores.json") as f:\n        a = json.load(f)\n    with open("out.csv", "w") as g:\n        g.write("x")\n    return a\n'


def _workspace(root: Path) -> Path:
    for rel, text in {"parameters.py": _PARAMETERS, "loader.py": _LOADER, "board.json": "{}", "data/empty/.keep": "", "test_x.py": 'open("nope.json")\n'}.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(text, encoding="utf-8")
    (root / "data/empty/.keep").unlink()
    return root


def test_the_paths_the_project_reads_and_the_workspace_lacks_are_listed(tmp_path: Path) -> None:
    found = missing_inputs(_workspace(tmp_path))
    assert sorted(found) == [
        "loader.py: open = 'scores.json'",  # read, and not there; `out.csv` is written, `nope.json` is a test's
        "parameters.py: EMPTY_DIR = 'data/empty' (no file in it)",
        "parameters.py: RESULTS_DIR = 'data/benchmarks'",  # `board.json` exists, `OUTPUT_DIR` is an output
    ]


def test_a_zero_metric_carries_the_hint_and_is_still_one_finding(tmp_path: Path) -> None:
    _workspace(tmp_path)
    (tmp_path / "results.csv").write_text("method,metric,value,std_dev,n_runs\nbaseline,win_rate,0.0,0.0,3\n", encoding="utf-8")
    [finding] = _degenerate_metrics(tmp_path)
    assert "win_rate" in finding and "possible cause" in finding.lower() and "data/benchmarks" in finding
    (tmp_path / "results.csv").write_text("method,metric,value,std_dev,n_runs\nbaseline,win_rate,0.4,0.1,3\n", encoding="utf-8")
    assert _degenerate_metrics(tmp_path) == []
