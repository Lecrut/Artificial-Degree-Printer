"""Planning on a workspace that already has code: existing modules are kept, extended or imported and never replaced by their stubs, and the planner sees the environment."""

from __future__ import annotations

import json
from pathlib import Path

from adk.core.workspace_files import MARKS_FILE
from adk.mocks.staged import outline_from_plan
from adk.orchestration.common import available_package_imports
from adk.orchestration.building.interface_view import interface_view
from adk.orchestration.planning.outline import outline_of
from adk.orchestration.planning.sketch import source_to_sketch
from adk.orchestration.planning.spec import factor_problems
from adk.orchestration.planning.phase import _existing_code, existing_code_cards
from tests.support.staged_planning import (
    _DESIGN,
    _MOD_A,
    _base_plan,
    _make_orch,
    _module_calls,
    _run,
)


def test_the_planner_sees_the_environment_and_existing_code(tmp_path: Path) -> None:
    """P1/P2: 04 planned on an absent torch; 03 never saw the baseline its prompt asked it to keep."""
    (tmp_path / "core.py").write_text("def search() -> int:\n    return 1\n", encoding="utf-8")
    (tmp_path / "logs").mkdir()
    (tmp_path / "logs" / "noise.py").write_text("x = 1\n", encoding="utf-8")
    assert _existing_code(tmp_path) == {"core.py": "def search() -> int:\n    return 1\n"}
    assert "np" in available_package_imports()


def test_the_outline_reads_a_card_per_module_not_the_sources() -> None:
    """20.12: every source of a whole repository in one outline prompt, 464k tokens for a 262k model, PLAN_REJECTED.
    The outline reads what each module is and declares; a source goes only to the stage that plans that module."""
    body = "    x = 1\n" * 800  # ~8k characters of body per module
    source = f'"""Search the grid.\n\nMore."""\n\nLIMIT = 3\n\n\ndef search(grid, start):\n{body}    return x\n\n\nclass Agent:\n    def __init__(self, eps):\n{body.replace("    ", "        ")}\n    def act(self):\n        return 0\n\n    def _hidden(self):\n        return 1\n'
    existing = {f"pkg/mod_{i}.py": source for i in range(300)} | {"tests/test_mod.py": source, "broken.py": "def ("}
    cards = existing_code_cards(existing)
    assert cards["pkg/mod_0.py"] == "Search the grid.\nsearch(grid, start)\nclass Agent\nAgent.__init__(self, eps)\nAgent.act(self)"
    assert cards["broken.py"] == "(does not parse)" and "tests/test_mod.py" not in cards
    assert len(json.dumps(cards)) < 50_000 < len(json.dumps(existing)) // 100


def test_an_outline_over_the_model_window_stops_with_the_models_error(tmp_path: Path) -> None:
    """20.12: the same overflowing prompt was sent three times and the run ended on "lists no code modules"."""
    orch = _make_orch(tmp_path)
    overflow = OSError("Cabbage proxy error: This model's maximum context length is 262144 tokens. However, your prompt contains 464108 input tokens")
    (_, _, blockers), calls = _run(orch, _base_plan(), {"plan_outline": lambda _p, _n: overflow})
    assert [a for a, _ in calls] == ["plan_outline"]
    assert len(blockers) == 1 and "maximum context length" in blockers[0] and "no code modules" not in blockers[0]


def test_existing_code_is_kept_instead_of_its_stub(tmp_path: Path) -> None:
    """P2: declaring the brownfield baseline in `interfaces` would have overwritten it with a stub."""
    orch = _make_orch(tmp_path)
    plan = _base_plan()
    existing = orch.workspace_dir / "src" / "mod_a.py"
    existing.parent.mkdir(parents=True)
    existing.write_text(_MOD_A, encoding="utf-8")
    tasks = [{"task_id": "T1", "target_node": "src/mod_b.py", "description": "Implement helper_b"}]
    blueprint = {**plan["academic_blueprint"], "entrypoint": plan["entrypoint"], "plots": plan["plots"]}
    h = orch._build_project_hypergraph(plan["interfaces"], blueprint, tasks)
    assert existing.read_text(encoding="utf-8") == _MOD_A
    assert h.vertices["src/mod_a.py"].state == "verified"
    assert "NotImplementedError" in (orch.workspace_dir / "src" / "mod_b.py").read_text(encoding="utf-8")


def test_an_imported_existing_module_joins_the_plan_with_its_own_source() -> None:
    """03: the plan imported the baseline `core` without declaring it; three patches failed on "neither planned nor
    installed". Existing code is its own specification. What it imports (`core` -> `config`) stays out: H has it, and
    one import of a big project brought 108 modules into the plan (22.12)."""
    from adk.benchmarks.inputs import (
        PATHFINDING_BASELINE_CONFIG_CODE,
        PATHFINDING_BASELINE_CORE_CODE,
    )
    from adk.orchestration.planning.existing_code import _with_existing

    existing = {"core.py": PATHFINDING_BASELINE_CORE_CODE, "config.py": PATHFINDING_BASELINE_CONFIG_CODE, "unused.py": "x = 1\n"}
    plan = {"interfaces": {"run.py": "from core import search_grid\n\ndef run() -> None:\n    ...\n"}}
    merged = _with_existing(plan, existing)["interfaces"]
    assert set(merged) == {"run.py", "core.py"} and merged["core.py"] == PATHFINDING_BASELINE_CORE_CODE
    assert _with_existing(plan, {}) is plan


def test_a_planned_module_is_not_mistaken_for_an_existing_file_of_the_same_name() -> None:
    """22.12: the author's repository held `parameters.py` of an old benchmark; the import of the planned one pulled it
    into the plan, and the entrypoint was refused three times for not using it (PLAN_REJECTED)."""
    from adk.orchestration.planning.existing_code import _with_existing

    existing = {"old/code/parameters.py": "N = 1\n", "old/code/tools.py": "M = 2\n", "tools.py": "M = 1\n"}
    plan = {"interfaces": {"parameters.py": "K: int = 3\n", "run.py": "from parameters import K\nfrom tools import M\n"}}
    assert set(_with_existing(plan, existing)["interfaces"]) == {"parameters.py", "run.py", "tools.py"}


def test_the_author_sees_an_existing_dependency_the_outline_does_not_plan(tmp_path: Path) -> None:
    orch = _make_orch(tmp_path)
    (orch.workspace_dir / "src").mkdir()
    (orch.workspace_dir / "src" / "mod_a.py").write_text(_MOD_A, encoding="utf-8")
    plan = _base_plan()

    def outline(_payload: dict, n: int) -> dict | None:
        if n > 1:
            return None
        first = outline_from_plan(plan)
        first["modules"] = [m for m in first["modules"] if m["file"] != "src/mod_a.py"]  # existing, listed only as a dependency
        return first

    (_, _, blockers), calls = _run(orch, plan, {"plan_outline": outline})
    mod_b = next(p for a, p in calls if a == "plan_module" and p["module"]["file"] == "src/mod_b.py")
    # The author sees what the existing module declares, not how it does it (§XXIX).
    assert blockers == [] and mod_b["dependencies"] == {"src/mod_a.py": interface_view(_MOD_A)} and "return 1" not in mod_b["dependencies"]["src/mod_a.py"]


def test_existing_code_is_kept_or_extended_never_lost(tmp_path: Path) -> None:
    orch = _make_orch(tmp_path)
    (orch.workspace_dir / "src").mkdir()
    (orch.workspace_dir / "src" / "mod_a.py").write_text(_MOD_A, encoding="utf-8")
    (out, interfaces, blockers), calls = _run(orch, _base_plan())
    assert blockers == [] and interfaces["src/mod_a.py"] == _MOD_A and "src/mod_a.py" not in _module_calls(calls)
    assert "src/mod_a.py" not in [t["target_node"] for t in out["tasks"]]

    orch = _make_orch(tmp_path / "extended")
    (orch.workspace_dir / "src").mkdir()
    (orch.workspace_dir / "src" / "mod_a.py").write_text(_MOD_A, encoding="utf-8")
    plan = _base_plan()
    plan["interfaces"]["src/mod_a.py"] = _DESIGN + 'def helper_c() -> int:\n    """Return 3."""\n    return 3\n'  # drops helper_a
    (_, _, blockers), calls = _run(orch, plan)
    first = next(p for a, p in calls if a == "plan_module" and p["module"]["file"] == "src/mod_a.py")
    assert first["previous_sketch"] == source_to_sketch(_MOD_A) and "return 1" not in str(first["previous_sketch"])
    assert blockers and "the existing code defines helper_a" in " ".join(blockers)


_PACKAGE = {
    "app/__init__.py": "from app.core import run\n",
    "app/core.py": "from typing import Any\nfrom app.tools import x\n\n\ndef run(a: Any) -> Any:\n    return a * 3.7\n",
    "app/tools.py": "x = 1\n", "app/sub/core.py": "y = 2\n",
}


def _checked(imports: str) -> list[str]:
    from adk.hypergraph.validate import code_violations
    from adk.orchestration.planning.existing_code import _with_existing

    entry = f'"""E."""\n{imports}\n\n\ndef run_experiment() -> int:\n    """Run."""\n    ...\n'
    plan = _with_existing({"interfaces": {"experiment.py": entry}}, _PACKAGE)["interfaces"]
    return [str(v) for v in code_violations(plan, "experiment.py:run_experiment", own=_PACKAGE)[1]]


def test_the_authors_code_a_plan_imports_is_not_judged_as_the_plan() -> None:
    """22.12, replayed: one import of the author's orchestrator gave 152 violations in their code (PLAN_REJECTED)."""
    assert _checked("from app import run") == [] and _checked("from app.core import run\nfrom app.sub.core import y") == []


def test_a_name_the_authors_code_does_not_have_is_still_found() -> None:
    assert "cannot import name 'walk'" in _checked("from app import walk")[0]
    assert "No module named 'app.nowhere'" in _checked("from app.nowhere import x")[0]


def test_an_analysis_of_existing_results_needs_no_factors_and_no_smoke_run(tmp_path: Path) -> None:
    """23.12: a plan that only loads the author's results was refused for sweeping nothing."""
    source = '"""Settings."""\nRESULTS_FILE: str = "lab/run.json"\n'
    assert len(factor_problems(source)) == 2 and factor_problems(source, analysis=True) == []
    assert "cannot be overridden" in factor_problems(source + 'SMOKE_OVERRIDES: dict = {"RUNS": 1}\n', analysis=True)[0]
    for marked, refused in ((False, True), (True, False)):
        orch = _make_orch(tmp_path / str(marked))
        orch.workspace_dir.mkdir(parents=True, exist_ok=True)
        if marked:
            (orch.workspace_dir / MARKS_FILE).write_text(json.dumps({"folders": {"lab": "results"}, "results": ["lab/run.json"]}), encoding="utf-8")
        outline = outline_of({"modules": [{"file": "settings.py", "purpose": "Settings.", "depends_on": [], "provides": ["RESULTS_FILE"]}], "entrypoint": "x.py:run",
                              "plots": "", "academic_blueprint": {"parameters": "settings.py", "metrics": []}})
        assert any("NO_DESIGN_FACTOR" in p for p in orch._module_problems("settings.py", source, {}, outline, {})) is refused
