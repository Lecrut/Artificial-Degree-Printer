"""The author's own code before planning (22.12): what it is and what a thesis can take from it.

The run of 22.12 planned six new modules simulating a harness beside the author's real one: the planner had a list of 269
files and no word of what they do together, and `implementation_auditor` read them only once the build had failed. It now
reads them before the literature and the plan, one call per package (its modules with their names, counted by code), and
the researchers and the planner get what it says (`author_project`).

`author_code.json` keeps the fingerprint of every Python file the author brought. A file that is still as it came and
that the plan does not name is theirs: no gate judges it (22.12: the final gate read 343 files, 6 of them planned)."""

from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

from adk.core.models import read_json_state, write_json_state
from adk.core.workspace_files import is_test_file
from adk.hypergraph import Hypergraph
from adk.orchestration import agent_texts as texts
from adk.orchestration.planning.phase import _existing_code

AUTHOR_CODE = "author_code.json"
MAX_PACKAGES = 40  # described per run, the biggest first


def _fingerprints(workspace: Path) -> dict[str, str]:
    return {
        p.relative_to(workspace).as_posix(): hashlib.sha256(p.read_bytes()).hexdigest()
        for p in sorted(workspace.rglob("*.py")) if "__pycache__" not in p.parts
    } if workspace.is_dir() else {}


def code_packages(cards: dict[str, str]) -> dict[str, dict[str, str]]:
    """`folder/*.py` -> the cards of the modules in that folder, the biggest package first."""
    found: dict[str, dict[str, str]] = {}
    for rel, card in cards.items():
        found.setdefault((Path(rel).parent / "*.py").as_posix(), {})[rel] = card
    return dict(sorted(found.items(), key=lambda kv: (-sum(map(len, kv[1].values())), kv[0]))[:MAX_PACKAGES])


def ignores_project(outline: dict[str, Any], own: dict[str, str], files: dict[str, dict[str, Any]]) -> str:
    """Why the outline does not build on the author's project: none of its modules is one of theirs, imports one or
    names one of their files. Empty when it does, or when the author brought no code."""
    code = {rel for rel in own if not is_test_file(rel)}
    if not code:
        return ""
    for module in outline["modules"]:
        if module["file"] in code or code & set(module["depends_on"]) or any(rel in module["purpose"] for rel in [*code, *files]):
            return ""
    return texts.outline_ignores_project(len(code))


class AuthorCodeMixin:
    """Part of NeuroSymbolicOrchestrator; relies on the attributes set in its __init__."""

    @property
    def author_code_path(self) -> Path:
        return self.state_dir / AUTHOR_CODE

    def _author_code(self) -> dict[str, Any]:
        return read_json_state(self.author_code_path) if self.author_code_path.exists() else {}

    def _record_author_code(self, h: Hypergraph | None = None) -> None:
        """Keeps the fingerprints of the workspace's Python files: before planning they are all the author's. A run
        resumed from a state without the record (`h`) takes what its plan does not name."""
        if self.author_code_path.exists():
            return
        planned = h.planned_python() if h is not None else set()
        files = {rel: mark for rel, mark in _fingerprints(self.workspace_dir).items() if rel not in planned}
        write_json_state(self.author_code_path, {"files": files, "packages": {}})

    def _untouched_author_code(self) -> set[str]:
        """The author's Python files that are as they came and that the plan does not name."""
        files = self._author_code().get("files") or {}
        if not files:
            return set()
        h = self._project_h()
        planned = h.planned_python() if h is not None else set()
        now = _fingerprints(self.workspace_dir)
        return {rel for rel, mark in files.items() if rel not in planned and now.get(rel) == mark}

    def _author_sources(self) -> dict[str, str]:
        """The author's modules as they came, by path (those of earlier runs left out): what a plan may import."""
        files = self._author_code().get("files") or {}
        now = _fingerprints(self.workspace_dir) if files else {}
        return {rel: source for rel, source in (_existing_code(self.workspace_dir) if files else {}).items() if now.get(rel) == files.get(rel)}

    def _audit_author_code(self, cards: dict[str, str]) -> dict[str, dict[str, Any]]:
        """`{package: {role, summary, measures}}` of the author's code, read once and kept (`_describe_item`)."""
        record = self._author_code()
        if not cards or record.get("packages"):
            return record.get("packages") or {}
        packages = code_packages(cards)
        said: dict[str, dict[str, Any]] = {}
        for item, modules in packages.items():
            used_by = sorted({(Path(rel).parent / "*.py").as_posix() for rel in self._importers(set(modules)) if rel in cards} - {item})
            answer = self._describe_item(item, {"files": len(modules), "sample": sorted(modules)[:5], "used_by": used_by}, "\n\n".join(f"--- {rel} ---\n{card}" for rel, card in modules.items()))
            if answer:
                said[item] = answer
        write_json_state(self.author_code_path, {**record, "packages": said})
        self.logger.log_event("AUTHOR_CODE_AUDITED", modules=len(cards), packages=len(packages), described=len(said))
        print(f"  [PLAN 0/4: PROJEKT AUTORA] {len(cards)} modułów w {len(packages)} pakietach, opisanych: {len(said)}", flush=True)
        return said

    def _importers(self, modules: set[str]) -> set[str]:
        """The author's modules that import one of `modules`."""
        uses = self.__dict__.get("_author_uses")
        if uses is None:
            from adk.hypergraph.observe import observe

            uses = self.__dict__["_author_uses"] = {rel: set((seen or {}).get("uses") or {}) for rel, seen in observe(self.workspace_dir).items() if not is_test_file(rel)}
        return {rel for rel, used in uses.items() if used & modules}
