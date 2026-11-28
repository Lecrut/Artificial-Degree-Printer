"""Splitting an overloaded agent into narrower ones that keep everything the parent knew.

Until 2026-11-28 every child got one fixed template with the tester's answer schema (`test_file`, `test_code`) and
only the parent's learned rules: a split writer would have answered with a test file. Now a child is the parent's
whole prompt (its rules, its answer schema) plus a section that narrows its scope; its `roles` in the registry decide
which tasks it gets (`routing._resolve_active_agent`)."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from adk.core.models import read_json_state, resolve_adk_path, write_json_state

LEARNED_RULES = "## LEARNED RULES AND CONSTRAINTS"


def _scope_section(child_id: str, parent_id: str, spec: str, roles: list[str], siblings: list[str]) -> str:
    on_roles = f" — the tasks of the roles {', '.join(f'`{r}`' for r in roles)}" if roles else ""
    return (
        "## SCOPE AFTER SPLIT\n"
        f"You are `{child_id}`, one of the agents `{parent_id}` was split into. Everything above still holds. Your narrow "
        f"specialization is **{spec}**{on_roles}; the other tasks of `{parent_id}` go to {', '.join(f'`{s}`' for s in siblings)}.\n\n"
    )


def _fallback_prompt(child_id: str, parent_id: str, domain: str, spec: str) -> str:
    """Only when the parent's prompt file is missing: a minimal prompt that does not invent an answer schema."""
    return (
        f"# ROLE: Specialized Sub-Agent `{child_id}` (split from `{parent_id}` — `{domain}` Domain)\n\n"
        f"Narrow specialization: **{spec}**. Answer in the JSON shape your task payload asks for.\n\n"
        f"{LEARNED_RULES}\n"
    )


def _with_scope(parent_text: str, scope: str) -> str:
    """The parent's prompt with the scope section before its learned rules (the mutator appends rules at the end)."""
    if LEARNED_RULES in parent_text:
        head, tail = parent_text.split(LEARNED_RULES, 1)
        return f"{head.rstrip()}\n\n{scope}{LEARNED_RULES}{tail}"
    return f"{parent_text.rstrip()}\n\n{scope}"


def split_agent(
    agent_id: str,
    sub_specializations: list[str] | tuple[str, ...] = ("unit_testing", "edge_case_testing"),
    registry_path: str | Path = "state/agent_registry.json",
    agents_root: str | Path = "agents",
    roles: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """Archive an overly broad agent and split it into two or more narrower agents. `roles` maps a specialization to
    the task roles its agent takes (see `routing._task_role`); a child without roles gets what no sibling covers."""
    if len(sub_specializations) < 2:
        raise ValueError("split_agent requires at least two target sub_specializations.")

    a_root = resolve_adk_path(agents_root)
    registry_data = read_json_state(registry_path)
    agents: dict[str, dict[str, Any]] = registry_data.setdefault("agents", {})

    if agent_id not in agents:
        raise KeyError(f"Agent '{agent_id}' not found in agent_registry.json.")

    if "guard" in agent_id.lower():
        raise PermissionError(f"Rigid GUARD agent '{agent_id}' cannot be split.")

    parent_meta = agents[agent_id]
    domain = parent_meta.get("domain", "building")
    parent_rel_path = parent_meta.get("path", f"agents/{domain}/{agent_id}.md")
    parent_full_path = a_root.parent / parent_rel_path if not (a_root / parent_rel_path).exists() else (a_root / parent_rel_path)
    parent_text = parent_full_path.read_text(encoding="utf-8") if parent_full_path.exists() else None

    slugs = {spec: re.sub(r"[^a-z0-9_]+", "_", spec.lower()).strip("_") for spec in sub_specializations}
    child_ids = {spec: f"{agent_id}_{slug}" for spec, slug in slugs.items()}

    parent_meta["active"] = False
    parent_meta["archived_reason"] = f"Split into {', '.join(sub_specializations)}"

    created_agents: list[str] = []
    for spec in sub_specializations:
        child_id = child_ids[spec]
        child_roles = list((roles or {}).get(spec) or [])
        siblings = [c for s, c in child_ids.items() if s != spec]
        full_path = a_root / domain / f"{child_id}.md"
        full_path.parent.mkdir(parents=True, exist_ok=True)
        scope = _scope_section(child_id, agent_id, spec, child_roles, siblings)
        md_content = _with_scope(parent_text, scope) if parent_text is not None else _fallback_prompt(child_id, agent_id, domain, spec)
        full_path.write_text(md_content, encoding="utf-8")

        agents[child_id] = {
            "domain": domain,
            "path": f"agents/{domain}/{child_id}.md",
            "specialization": spec,
            "parent_agent": agent_id,
            "active": True,
            **({"roles": child_roles} if child_roles else {}),
        }
        created_agents.append(child_id)

    write_json_state(registry_path, registry_data)
    return {
        "status": "split",
        "archived_agent": agent_id,
        "created_agents": created_agents,
    }
