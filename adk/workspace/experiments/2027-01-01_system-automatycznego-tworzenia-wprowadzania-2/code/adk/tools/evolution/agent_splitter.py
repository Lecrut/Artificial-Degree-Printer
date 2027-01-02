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
# What every call carries whatever inputs a child chose: the task itself, the file it works on, and the answer the
# harness refused (the repair is about it).
ESSENTIAL_INPUTS = frozenset({
    "task", "target_file", "existing_content", "rejected_answer", "previous_rejected_answer", "author_changes", "chapter",
    "interface_sides", "failing_tests",
})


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


_HEADING = re.compile(r"^(#{2,3})\s+(.+?)\s*$", re.MULTILINE)


def without_sections(text: str, headings: list[str]) -> tuple[str, list[str]]:
    """`text` without the `##`/`###` sections named in `headings` (each to the next heading of its level or above), and
    the headings left out. The learned rules always stay; a cut that would leave no JSON answer shape is not made: a
    child that cannot answer is no narrower agent (§LXXIII)."""
    wanted = {h.strip().lower() for h in headings if str(h).strip()}
    marks = list(_HEADING.finditer(text))
    cuts: list[tuple[int, int, str]] = []
    for i, m in enumerate(marks):
        title = m.group(2).strip()
        if title.lower() not in wanted or LEARNED_RULES.endswith(title):
            continue
        level = len(m.group(1))
        end = next((n.start() for n in marks[i + 1 :] if len(n.group(1)) <= level), len(text))
        cuts.append((m.start(), end, title))
    out, last, dropped = [], 0, []
    for start, end, title in cuts:
        if start < last:
            continue  # inside a section already left out
        out.append(text[last:start])
        last, dropped = end, [*dropped, title]
    narrowed = "".join(out) + text[last:]
    if "```json" in text and "```json" not in narrowed:
        return text, []
    return narrowed, dropped


def split_agent(
    agent_id: str,
    sub_specializations: list[str] | tuple[str, ...] = ("unit_testing", "edge_case_testing"),
    registry_path: str | Path = "state/agent_registry.json",
    agents_root: str | Path = "agents",
    roles: dict[str, list[str]] | None = None,
    inputs: dict[str, list[str]] | None = None,
    drop_sections: dict[str, list[str]] | None = None,
) -> dict[str, Any]:
    """Archive an overly broad agent and split it into two or more narrower agents. `roles` maps a specialization to
    the task roles its agent takes (see `routing._task_role`; `repair` = the repairs after a failure); a child without
    roles gets what no sibling covers. A split that only adds a scope line leaves each child as long as the parent
    (§LXXIII): `drop_sections` names the parent's sections a child does without, `inputs` the payload fields it
    reads (the harness sends it only those, `orchestrator._call_agent`)."""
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
    narrowing: dict[str, dict[str, Any]] = {}
    for spec in sub_specializations:
        child_id = child_ids[spec]
        child_roles = list((roles or {}).get(spec) or [])
        siblings = [c for s, c in child_ids.items() if s != spec]
        full_path = a_root / domain / f"{child_id}.md"
        full_path.parent.mkdir(parents=True, exist_ok=True)
        scope = _scope_section(child_id, agent_id, spec, child_roles, siblings)
        dropped: list[str] = []
        if parent_text is not None:
            narrowed, dropped = without_sections(parent_text, list((drop_sections or {}).get(spec) or []))
            md_content = _with_scope(narrowed, scope)
        else:
            md_content = _fallback_prompt(child_id, agent_id, domain, spec)
        full_path.write_text(md_content, encoding="utf-8")
        child_inputs = [str(k) for k in (inputs or {}).get(spec) or [] if str(k).strip()]

        agents[child_id] = {
            "domain": domain,
            "path": f"agents/{domain}/{child_id}.md",
            "specialization": spec,
            "parent_agent": agent_id,
            "active": True,
            **({"roles": child_roles} if child_roles else {}),
            **({"inputs": child_inputs} if child_inputs else {}),
        }
        created_agents.append(child_id)
        narrowing[child_id] = {"prompt_chars": len(md_content), "dropped_sections": dropped, "inputs": child_inputs}

    write_json_state(registry_path, registry_data)
    return {
        "status": "split",
        "archived_agent": agent_id,
        "created_agents": created_agents,
        "parent_prompt_chars": len(parent_text or ""),
        "children": narrowing,
    }
