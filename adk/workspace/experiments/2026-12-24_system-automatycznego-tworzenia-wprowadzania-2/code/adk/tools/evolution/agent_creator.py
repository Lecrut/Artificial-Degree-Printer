from __future__ import annotations

import re
from pathlib import Path
from typing import Any

from adk.core.models import read_json_state, resolve_adk_path, write_json_state

ALLOWED_AGENT_DOMAINS = {"building", "verification"}


def _from_base(base_text: str, agent_id: str, base_agent: str, specialization: str, roles: list[str]) -> str:
    """A specialist made from a working agent: its whole prompt (rules, answer schema) plus a section that narrows it
    (2026-11-28: a created agent always got the `ast_edits` schema, so no writer or reviewer could be created)."""
    on_roles = f" — the tasks of the roles {', '.join(f'`{r}`' for r in roles)}" if roles else ""
    section = (
        "## SPECIALIZATION\n"
        f"You are `{agent_id}`, a specialist made from `{base_agent}`. Everything above still holds; you work only on "
        f"**{specialization}**{on_roles}.\n\n"
    )
    marker = "## LEARNED RULES AND CONSTRAINTS"
    if marker in base_text:
        head, tail = base_text.split(marker, 1)
        return f"{head.rstrip()}\n\n{section}{marker}{tail}"
    return f"{base_text.rstrip()}\n\n{section}"


def create_specialized_agent(
    specialization: str,
    domain: str = "building",
    instructions: str | None = None,
    registry_path: str | Path = "state/agent_registry.json",
    agents_root: str | Path = "agents",
    base_agent: str | None = None,
    roles: list[str] | None = None,
) -> dict[str, Any]:
    """Check agent_registry.json for an active specialization; if absent, create a new .md agent and register it.
    With `base_agent` (a registered agent with a prompt file) the new agent is that agent narrowed to the
    specialization and takes its domain; `roles` are the task roles it takes (`routing._task_role`)."""
    normalized_domain = (
        "building"
        if domain in ("building", "layer2_builders")
        else ("verification" if domain in ("verification", "layer3_supervisors") else domain)
    )
    if normalized_domain not in ALLOWED_AGENT_DOMAINS:
        raise ValueError(f"Invalid target domain '{domain}'. Expected one of {sorted(ALLOWED_AGENT_DOMAINS)}.")

    a_root = resolve_adk_path(agents_root)
    registry_data = read_json_state(registry_path)
    agents: dict[str, dict[str, Any]] = registry_data.setdefault("agents", {})
    base_meta = agents.get(base_agent or "")
    base_path = None
    if base_meta is not None:
        rel = str(base_meta.get("path") or "")
        base_path = next((p for p in (a_root / rel, a_root.parent / rel) if rel and p.is_file()), None)
    if base_path is not None:
        normalized_domain = str(base_meta.get("domain") or normalized_domain)

    for agent_id, meta in agents.items():
        if meta.get("specialization") == specialization and meta.get("active", True):
            return {
                "status": "exists",
                "agent_id": agent_id,
                "specialization": specialization,
                "domain": normalized_domain,
                "path": meta.get("path"),
            }

    slug = re.sub(r"[^a-z0-9_]+", "_", specialization.lower()).strip("_")
    agent_id = f"dyn_{slug}"
    rel_md_path = f"agents/{normalized_domain}/{agent_id}.md"
    full_md_path = a_root / normalized_domain / f"{agent_id}.md"
    full_md_path.parent.mkdir(parents=True, exist_ok=True)

    if normalized_domain == "verification":
        default_schema = (
            '{\n'
            '  "status": "PASS | FAIL",\n'
            '  "issues": []\n'
            '}'
        )
    else:
        default_schema = (
            '{\n'
            '  "ast_edits": [\n'
            '    {\n'
            '      "symbol": "<function> or <Class>.<method>",\n'
            '      "code": "<the complete new source of that symbol>"\n'
            '    }\n'
            '  ],\n'
            '  "summary": "<one sentence>"\n'
            '}'
        )

    from_base = _from_base(base_path.read_text(encoding="utf-8"), agent_id, str(base_agent), specialization, list(roles or [])) if base_path else None
    body = instructions or from_base or (
        f"# ROLE: Dynamic Specialist Agent — `{agent_id}` (`{normalized_domain}` Domain)\n\n"
        f"You are a dynamically synthesized specialist agent (`{agent_id}`) in the **Artificial-Degree-Printer (Neuro-Symbolic Harness)**.\n"
        f"Assigned Specialization: **{specialization}**.\n\n"
        f"---\n\n"
        f"## 1. OPERATING & SYMBOLIC GROUNDING RULES\n"
        f"1. **Atomic Scope**: Execute strictly the atomic task assigned to specialization `{specialization}` on `target_file`.\n"
        f"2. **Hypergraph & AST Integrity**: Maintain 100% compatibility with the interfaces in `specification` (the project hypergraph `state/hypergraph.json`).\n"
        f"3. **Zero Hallucinations**: When authoring prose or tables, never write raw numbers from memory — use `\\ref_ast{{file:symbol}}` and `\\ref_csv{{file:row:column}}` (or `\\ref_csv{{file:column}}`).\n\n"
        f"---\n\n"
        f"## 2. REQUIRED JSON OUTPUT SCHEMA\n"
        f"Return strictly a valid JSON object matching this schema:\n"
        f"```json\n"
        f"{default_schema}\n"
        f"```\n"
        f"Do not output conversational text or markdown wrappers outside the JSON.\n\n"
        f"---\n\n"
        f"## CONSOLIDATED EVOLUTIONARY INVARIANTS\n"
        f"- **INVARIANT (Cycle 0)**: Execute strictly atomic operations within the `{specialization}` specialization with full syntax and symbolic pointer validation.\n\n"
        f"## LEARNED RULES AND CONSTRAINTS\n"

    )
    full_md_path.write_text(body.strip() + "\n", encoding="utf-8")

    agents[agent_id] = {
        "domain": normalized_domain,
        "path": rel_md_path,
        "specialization": specialization,
        "active": True,
        **({"base_agent": base_agent} if base_path else {}),
        **({"roles": list(roles)} if roles else {}),
    }
    write_json_state(registry_path, registry_data)

    return {
        "status": "created",
        "agent_id": agent_id,
        "specialization": specialization,
        "domain": normalized_domain,
        "path": rel_md_path,
    }
