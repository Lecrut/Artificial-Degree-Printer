"""A writer's new text with letters of another script is not saved (§LXXXVI): the answers below are those of the own
thesis of 27.12, where „z公共znego” was „repaired” into itself and 30 verifications failed on it."""

from __future__ import annotations

from pathlib import Path

import pytest

from adk.orchestration.common import MaterializationError
from tests.support.orchestrator_sandbox import _orch

_BAD = "z公共znego puli wiadomości"
_THESIS = f"## Rozdział 2: Przegląd\n\n### 2.1 Systemy\n\nAgent czyta komunikaty {_BAD}.\n\n### 2.2 Pomiary\n\nZwykły tekst.\n"


@pytest.mark.parametrize("answer", [
    {"edits": [{"find": _BAD, "replace": _BAD}]},
    {"find": _BAD, "replace": "z公共 puli wiadomości"},
    {"edits": [{"paragraph": 1, "text": f"Agent subskrybuje komunikaty {_BAD}."}]},
    {"section_title": "2.1 Systemy", "section_content": f"Agent subskrybuje komunikaty {_BAD}."},
])
def test_an_answer_with_another_script_is_not_saved_and_names_the_language(tmp_path: Path, answer: dict):
    orch = _orch(tmp_path)
    thesis = orch.workspace_dir / "thesis.md"
    thesis.write_text(_THESIS, encoding="utf-8")

    with pytest.raises(MaterializationError, match="in Polish") as rejected:
        orch._materialize_workspace_artifact("thesis.md", answer, part="2.1")

    assert "z公共" in str(rejected.value)
    assert thesis.read_text(encoding="utf-8") == _THESIS


def test_the_repair_and_an_edit_of_another_section_are_saved(tmp_path: Path):
    orch = _orch(tmp_path)
    thesis = orch.workspace_dir / "thesis.md"
    thesis.write_text(_THESIS, encoding="utf-8")

    # The old word stands in 2.1, which does not stop the writer of 2.2.
    orch._materialize_workspace_artifact("thesis.md", {"edits": [{"paragraph": 1, "text": "Nowy tekst, współczynnik α."}]}, part="2.2")
    orch._materialize_workspace_artifact("thesis.md", {"edits": [{"find": _BAD, "replace": "ze wspólnej puli wiadomości"}]}, part="2.1")

    text = thesis.read_text(encoding="utf-8")
    assert "Nowy tekst, współczynnik α." in text and "ze wspólnej puli" in text and "公共" not in text
