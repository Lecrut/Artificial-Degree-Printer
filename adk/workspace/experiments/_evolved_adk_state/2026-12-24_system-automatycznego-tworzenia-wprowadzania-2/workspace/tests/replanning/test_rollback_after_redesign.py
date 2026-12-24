"""§LXXIII.6: a run that ends after a redesign whose code is not verified delivers the last state before it in which all
the code was (02 of 15.12: stubs and no results under a thesis about a verified experiment)."""

from __future__ import annotations

import json
from pathlib import Path

from adk.hypergraph import save
from adk.orchestration.run.snapshots import all_code_verified
from tests.support.game_project import _GAME_IMPL, _planned


def _all_verified(orch) -> None:
    h = orch._project_h()
    for v in h.vertices.values():
        if v.kind in ("code", "entry", "test", "data"):
            v.state = "verified"
    save(h, orch.hypergraph_path)


def _events(orch, kind: str) -> list[dict]:
    lines = orch.logger.events_path.read_text(encoding="utf-8").splitlines()
    return [e for e in map(json.loads, lines) if e["event"] == kind]


def test_a_redesign_not_verified_at_the_end_gives_back_the_last_verified_state(tmp_path: Path) -> None:
    orch, _ = _planned(tmp_path)
    ws = orch.workspace_dir
    (ws / "results.csv").write_text("method,metric,value\na,f1,0.5\n", encoding="utf-8")
    _all_verified(orch)
    orch._save_snapshot("T9")
    orch._green_before_redesign = orch._last_green_snapshot  # what `_apply_redesign` keeps
    # The redesign: game.py rewritten and failing, a new module, the results gone.
    (ws / "game.py").write_text(_GAME_IMPL.replace("return seed % 3", "raise NotImplementedError"), encoding="utf-8")
    (ws / "helper.py").write_text("X = 1\n", encoding="utf-8")
    (ws / "results.csv").unlink()
    h = orch._project_h()
    h.vertices["game.py"].state = "failed"
    h.vertices["game.py"].history.append({"task_id": "D1_2", "issues": ["game.py -- play returns None"]})
    save(h, orch.hypergraph_path)

    restored = orch._restore_green_snapshot()
    assert restored is not None and restored["unfinished"] == {"game.py": ["game.py -- play returns None"]}
    assert (ws / "game.py").read_text(encoding="utf-8") == _GAME_IMPL and (ws / "results.csv").is_file()
    assert not (ws / "helper.py").exists()  # what came after the snapshot
    assert all_code_verified(orch._project_h())
    assert _events(orch, "SNAPSHOT_RESTORED")[-1]["file"] == restored["file"]


def test_without_a_redesign_or_with_verified_code_nothing_is_restored(tmp_path: Path) -> None:
    orch, _ = _planned(tmp_path)
    _all_verified(orch)
    orch._save_snapshot("T9")
    h = orch._project_h()
    h.vertices["game.py"].state = "failed"
    save(h, orch.hypergraph_path)
    assert orch._restore_green_snapshot() is None  # no redesign: the failure is the run's own, a gap as before
    orch._green_before_redesign = orch._last_green_snapshot
    _all_verified(orch)
    assert orch._restore_green_snapshot() is None  # the redesign got back to verified code
