"""Snapshots of a run in progress: after every finished task the state and the sources are saved as one small zip in
the run's `logs/snapshots/`, so a run can be resumed from any of those points (`adk.benchmarks.resume`, the viewer's
„Wznów stąd”). The commit keeps only the end state of a run; these are what lets one go back to the moment when all
was still green."""

from __future__ import annotations

import zipfile
from pathlib import Path
from typing import Any

from adk.core.workspace_files import LARGE_FILE_BYTES
from adk.hypergraph import Hypergraph
from adk.orchestration.planning.author_code import AUTHOR_CODE
from adk.orchestration.planning.author_files import AUTHOR_FILES

# The topic the run works from: the prompt, the author's interview answers and decisions during the run. A resumed
# run reads it instead of asking again (a resume skips the interview; 9.12 it lost the answers).
PROMPT_FILE = "user_prompt.md"
# The run files that make a resumed run continue the same plan.
STATE_FILES = (
    PROMPT_FILE,
    "hypergraph.json",
    "task_queue.json",
    "academic_blueprint.json",
    "agent_registry.json",
    "failure_ledger.json",
    "evolution_history.json",
    "plan_outline.json",
    "implementation_audit.json",
    "author_guidance.json",  # the author's standing preferences (`run/author_requests.GUIDANCE_FILE`)
    # What the auditor read the author's files to be: a redesign rebuilds H from it, and without it a resumed run's
    # redesign dropped every author file from H (21.12: the files and graph lost the author's switch after resumes).
    AUTHOR_FILES,
    AUTHOR_CODE,
)
# Sources and data only: rendered documents, figures and class files are made again by the run.
SNAPSHOT_SUFFIXES = (".py", ".md", ".bib", ".csv", ".json", ".txt")
_SKIP_DIRS = {"logs", "__pycache__", ".ruff_cache", ".pytest_cache", "figures"}
_DERIVED = {"thesis.compiled.md"}
# What a rollback restores of the state: the project. The agents' evolution (registry, history, ledger) is what the
# run learned, and stays.
_PROJECT_STATE = ("hypergraph.json", "task_queue.json", "academic_blueprint.json", "plan_outline.json", "implementation_audit.json")


def all_code_verified(h: Hypergraph) -> bool:
    """Every module, its tests and the results verified: the work runs and says what it measured."""
    checked = [x for x in h.vertices.values() if x.kind in ("code", "entry", "test", "data")]
    return bool(checked) and all(x.state == "verified" for x in checked)


def kept_in_snapshots(rel: Path) -> bool:
    """Whether a snapshot holds a file of this path (its size aside): what it does not, a resume takes from the author's project."""
    return rel.suffix in SNAPSHOT_SUFFIXES and not _SKIP_DIRS & set(rel.parts)


def _source(path: Path, rel: Path) -> bool:
    """A source the snapshot keeps; the author's large data stays out of every zip and so out of a rollback (it is
    copied once, whole, from their project: `benchmarks/runner`)."""
    return kept_in_snapshots(rel) and rel.name not in _DERIVED and path.stat().st_size <= LARGE_FILE_BYTES


class SnapshotMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    def _save_snapshot(self, task_id: str) -> None:
        """Zip the state and the workspace sources as `logs/snapshots/<n>_<task>.zip` and log `SNAPSHOT_SAVED`."""
        h = self._project_h()
        if h is None or not self.workspace_dir.exists():
            return
        folder = self.logger.log_dir / "snapshots"
        folder.mkdir(parents=True, exist_ok=True)
        name = f"{len(list(folder.glob('*.zip'))) + 1:03d}_{task_id}.zip"
        with zipfile.ZipFile(folder / name, "w", zipfile.ZIP_DEFLATED) as archive:
            for state_file in STATE_FILES:
                if (self.state_dir / state_file).is_file():
                    archive.write(self.state_dir / state_file, f"state/{state_file}")
            for path in sorted(self.workspace_dir.rglob("*")):
                rel = path.relative_to(self.workspace_dir)
                if path.is_file() and _source(path, rel):
                    archive.write(path, f"workspace/{rel.as_posix()}")
        if all_code_verified(h):
            self._last_green_snapshot = folder / name
        states = [v.state for v in h.vertices.values()]
        self.logger.log_event(
            "SNAPSHOT_SAVED", file=name, task_id=task_id,
            verified=states.count("verified"), failed=states.count("failed") + states.count("stale"), vertices=len(states),
        )


    def _restore_green_snapshot(self) -> dict[str, Any] | None:
        """A run that ends after a redesign whose code is not verified delivers the last state before it in which all
        the code was (02 of 15.12: the defense sent two verified modules to a redesign, which had not passed when the
        run ended, and the run left stubs and no results under a thesis about them). What the redesign was for is
        returned, for the gaps. None when the code is verified or there is nothing to go back to."""
        h = self._project_h()
        # Kept by this run (`_save_snapshot`, `redesign._apply_redesign`): a log shared by several runs would offer
        # another run's snapshots.
        path = self.__dict__.get("_green_before_redesign")
        if h is None or all_code_verified(h) or path is None or not path.is_file():
            return None
        from adk.orchestration.recovery.replan import _latest_errors

        unfinished = {v: _latest_errors(x.history)[:1] for v, x in h.vertices.items() if x.kind in ("code", "entry", "test", "data") and x.state != "verified"}
        with zipfile.ZipFile(path) as archive:
            names = archive.namelist()
            kept = {n.removeprefix("workspace/") for n in names if n.startswith("workspace/")}
            for file in [f for f in self.workspace_dir.rglob("*") if f.is_file()]:
                rel = file.relative_to(self.workspace_dir)
                if _source(file, rel) and rel.as_posix() not in kept:  # what came after: the redesign's new modules
                    file.unlink()
            for name in names:
                if name.startswith("workspace/"):
                    target = self.workspace_dir / name.removeprefix("workspace/")
                elif name.removeprefix("state/") in _PROJECT_STATE:
                    target = self.state_dir / name.removeprefix("state/")
                else:
                    continue
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_bytes(archive.read(name))
        self.hypergraph = None
        self._redraw_figures()
        self.logger.log_event("SNAPSHOT_RESTORED", file=path.name, unfinished=sorted(unfinished))
        return {"file": path.name, "unfinished": unfinished}

    def _redraw_figures(self) -> None:
        """The figures of the restored results (a snapshot keeps sources and data, not what they render)."""
        from adk.orchestration.building.plan_facts import plan_setting
        from adk.core.models import read_json_state
        from adk.tools.building.experiment_runner import execute_workspace_experiment

        blueprint = read_json_state(self.blueprint_path) if self.blueprint_path.exists() else {}
        plots = str(plan_setting(self._project_h(), blueprint, "plots")).strip()
        if plots:
            entrypoint = str(plan_setting(self._project_h(), blueprint, "entrypoint")).strip()
            execute_workspace_experiment(self.workspace_dir, entrypoint=entrypoint or None, plots=plots, only_plots=True)
