"""The author's own code the plan does not name is in H (§LXXV): a verified vertex with σ read from its source and its imports as edges, never stubbed, never a planned interface."""

from __future__ import annotations

from pathlib import Path

from adk.hypergraph import check_invariants, diff, observe
from adk.hypergraph.build import build_from_plan
from adk.hypergraph.existing import add_existing_code
from adk.orchestration.building.plan_facts import planned_interfaces

_PLANNED = {"metrics.py": '"""Metrics."""\n\n\ndef score() -> float:\n    """Score."""\n    ...\n'}
_RUNNER = '"""Runs the benchmarks."""\nfrom adk.core import load\n\n\ndef run() -> int:\n    return load()\n'
_CORE = '"""Loads."""\n\n\ndef load() -> int:\n    return 1\n'


def _workspace(root: Path) -> Path:
    for rel, source in {
        "adk/__init__.py": "", "adk/core.py": _CORE, "adk/runner.py": _RUNNER, "adk/broken.py": "def (:\n",
        "adk/test_core.py": "def test_x():\n    assert True\n", "logs/old.py": "X = 1\n", "metrics.py": "def score():\n    return 1.0\n",
    }.items():
        (root / rel).parent.mkdir(parents=True, exist_ok=True)
        (root / rel).write_text(source, encoding="utf-8")
    return root


def test_the_authors_modules_become_verified_vertices_with_their_imports_as_edges(tmp_path: Path) -> None:
    h, _ = build_from_plan(_PLANNED, None, [], [], [])
    added = add_existing_code(h, _workspace(tmp_path))
    assert added == ["adk/core.py", "adk/runner.py"]  # no package marker, no broken file, no test, no log folder, not the planned module
    assert h.vertices["adk/runner.py"].state == "verified" and h.vertices["adk/runner.py"].description == "Runs the benchmarks."
    assert h.edges["I:adk/core.py"].members == {"adk/core.py": "P", "adk/runner.py": "C"}
    assert ("I:adk/core.py", "I:adk/runner.py") in h.order
    assert h.edges["I:adk/runner.py"].spec["symbols"]["run"]["kind"] == "func"
    assert check_invariants(h) == []


def test_an_existing_module_is_not_a_planned_interface_and_a_cycle_in_it_is_not_refused(tmp_path: Path) -> None:
    h, _ = build_from_plan(_PLANNED, None, [], [], [])
    workspace = _workspace(tmp_path)
    (workspace / "adk/core.py").write_text('"""Loads."""\nfrom adk.runner import run\n\n\ndef load() -> int:\n    return run()\n', encoding="utf-8")
    add_existing_code(h, workspace)
    assert set(planned_interfaces(h, {})) == {"metrics.py"}
    assert check_invariants(h) == []  # `core ↔ runner`: the members are both there, the order only one way


def test_only_an_import_added_to_the_authors_module_can_break_the_plan(tmp_path: Path) -> None:
    """22.12: an old `from parameters import ROUNDS` was held to the planned `parameters.py` of the same name."""
    h, _ = build_from_plan(_PLANNED, None, [], [], [])
    workspace = _workspace(tmp_path)
    runner = workspace / "adk/runner.py"
    runner.write_text("from metrics import old_name\n" + _RUNNER.partition("\n")[2], encoding="utf-8")
    add_existing_code(h, workspace)
    assert not [v for v in diff(h, observe(workspace)) if v.rule == "IMPORT_OUTSIDE_SPEC"]
    runner.write_text("from metrics import old_name, new_name\n" + _RUNNER.partition("\n")[2], encoding="utf-8")
    found = [v for v in diff(h, observe(workspace)) if v.rule == "IMPORT_OUTSIDE_SPEC"]
    assert len(found) == 1 and "new_name" in str(found[0]) and "old_name" not in str(found[0])
