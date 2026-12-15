"""Stage 3 of planning (§XVI): the task queue, derived by code from the outline and the accepted interfaces. Which
tasks a project needs follows from its modules and chapters; the planner used to write them by hand, and task
descriptions that disagreed with the interfaces blocked plans for whole rounds (2026-11-20/21)."""

from __future__ import annotations

from pathlib import Path
from typing import Any

from adk.orchestration.planning import task_templates as templates
from adk.orchestration.common import THESIS_FILE
from adk.orchestration.planning.outline import module_entry, module_order
from adk.tools.verification.contract_check import public_api

def _tested(rel: str, source: str, outline: dict[str, Any]) -> list[str]:
    """Public functions and classes of a module worth a unit test: everything but the functions the harness calls
    itself (entrypoint, figures). A module of constants only has none."""
    called = {outline["entrypoint"], outline["plots"]}
    return [name for name in (public_api(source) or {}) if "." not in name and f"{rel}:{name}" not in called]


def _chapter_tasks(outline: dict[str, Any]) -> list[dict[str, str]]:
    """Writer tasks of the chapters, in their order. When each can be written is H's (≺, `hypergraph.schedule`,
    §LXXIII.4): every chapter after the code (10.12, §LXVI.8): a pointer to a setting holds only once code reads it,
    and the introduction and the literature written first sent each other back for pointers the code did not read yet
    (01 of 10.12: eight returns, chapter 2 failed)."""
    tasks = []
    chapters = outline["academic_blueprint"].get("planned_chapters") or []
    for idx, chapter in enumerate(c for c in chapters if isinstance(c, dict)):
        number = int(chapter.get("index") or idx + 1)
        title, focus = str(chapter.get("title") or "").strip(), str(chapter.get("focus") or "").strip()
        tasks.append({
            "description": templates.chapter_task(number, title, focus), "target_node": THESIS_FILE, "assigned_agent": "seed_writer",
            "vertex": f"{THESIS_FILE}#ch{number}",
        })
    return tasks


def planned_tasks(
    outline: dict[str, Any], interfaces: dict[str, str], include_docs: bool, kept: set[str]
) -> list[dict[str, Any]]:
    """Every module followed by its unit tests (dependencies first), then the chapters. Existing modules kept as they
    are get no task."""
    coder = str(outline.get("missing_agent_specialization") or "seed_coder")
    tasks: list[dict[str, str]] = []
    for rel in module_order(outline):
        if rel in kept or rel not in interfaces:
            continue
        entry = module_entry(outline, rel)
        names = list((public_api(interfaces[rel]) or {}).keys())
        tasks.append({"description": templates.module_task(rel, entry["purpose"], names), "target_node": rel, "assigned_agent": coder, "vertex": rel})
        if tested := _tested(rel, interfaces[rel], outline):
            test_rel = f"tests/test_{Path(rel).stem}.py"
            # The module it tests goes with it: H is built from the task, not from guessing by file name (§LXVI H4).
            tasks.append({
                "description": templates.test_task(rel, tested, test_rel), "target_node": test_rel, "assigned_agent": "seed_tester",
                "tests_module": rel, "vertex": test_rel,
            })
    tasks += _chapter_tasks(outline) if include_docs else []
    return [{"task_id": f"T{i}", **task, "status": "TODO"} for i, task in enumerate(tasks, 1)]
