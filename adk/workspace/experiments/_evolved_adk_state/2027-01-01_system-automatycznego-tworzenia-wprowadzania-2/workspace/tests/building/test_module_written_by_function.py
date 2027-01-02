"""A module with several stubs is written one function per answer, the way a chapter is written by section (§LV):
a whole module in one answer passed at once in 79% of first builds up to 30 lines and in 36-43% at 31-100."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

import pytest

from tests.support.sample_research_project import _ENTRY, _GOOD

_STUBS = (
    '"""Generator."""\nfrom src.config import CHANNELS\n\n\n'
    "def generate_sample(channel: str, seed: int) -> list[float]:\n"
    '    """One sample."""\n    raise NotImplementedError\n\n\n'
    "def scale(values: list[float], factor: float) -> list[float]:\n"
    '    """The values times the factor."""\n    raise NotImplementedError\n'
)
_BODIES = {
    "generate_sample": 'def generate_sample(channel: str, seed: int) -> list[float]:\n    """One sample."""\n    return [float(seed)] * len(CHANNELS)\n',
    "scale": 'def scale(values: list[float], factor: float) -> list[float]:\n    """The values times the factor."""\n    return [v * factor for v in values]\n',
}


def _coder_orch(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> tuple[Any, list[dict[str, Any]]]:
    from tests.support.orchestrator_sandbox import _orch

    orch = _orch(tmp_path)
    orch._build_project_hypergraph(_GOOD, {"entrypoint": _ENTRY, "planned_chapters": [], "metrics": ["f1"]}, [])
    target = orch.workspace_dir / "src" / "data_generator.py"
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_text(_STUBS, encoding="utf-8")
    calls: list[dict[str, Any]] = []

    def fake_call(_agent_md: Path, payload: dict[str, Any], **_: Any) -> dict[str, Any]:
        calls.append(payload)
        symbol = re.search(r"implements ONLY `([\w.]+)`", payload["task"]["description"])
        name = symbol.group(1) if symbol else "generate_sample"
        return {"output": {"ast_edits": [{"file": "src/data_generator.py", "symbol": name, "code": _BODIES[name]}]}}

    monkeypatch.setattr(orch, "_call_agent", fake_call)
    return orch, calls


def test_a_module_with_several_stubs_is_written_one_function_per_answer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    orch, calls = _coder_orch(tmp_path, monkeypatch)

    orch._execute_builder_step({"task_id": "T2", "target_node": "src/data_generator.py", "description": "Implement src/data_generator.py", "assigned_agent": "seed_coder"}, "SML")

    assert len(calls) == 2
    descriptions = [c["task"]["description"] for c in calls]
    assert "ONLY `generate_sample` (function 1 of 2" in descriptions[0] and "ONLY `scale` (function 2 of 2" in descriptions[1]
    assert "return [float(seed)]" in calls[1]["existing_content"]  # each answer sees the functions written before it
    source = (orch.workspace_dir / "src" / "data_generator.py").read_text(encoding="utf-8")
    assert "NotImplementedError" not in source and "v * factor" in source


def test_a_repair_of_the_module_is_one_answer(tmp_path: Path, monkeypatch: pytest.MonkeyPatch):
    orch, calls = _coder_orch(tmp_path, monkeypatch)

    orch._execute_builder_step({"task_id": "T2_FIX1", "target_node": "src/data_generator.py", "description": "Fix it", "assigned_agent": "seed_coder", "repair_of": "T2"}, "SML")

    assert len(calls) == 1
