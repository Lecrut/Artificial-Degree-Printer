"""A mock plan as a test needs it: the specification of the default scenario and an orchestrator that has the hypergraph a planned run would have."""

from __future__ import annotations

import json
from typing import Any

from adk.hypergraph import Hypergraph, build_from_plan, save
from adk.mocks.scenarios import ENTRYPOINT, SCENARIOS

SPEC = {"interfaces": SCENARIOS["default"].interfaces(), "entrypoint": ENTRYPOINT, "plots": "plot_results.py:generate_plots"}


def with_plan(
    orch: Any,
    interfaces: dict[str, str],
    entrypoint: str | None = None,
    tasks: list[dict[str, Any]] | None = None,
    chapters: list[dict[str, Any]] | None = None,
    metrics: list[str] | None = None,
    plots: str | None = None,
) -> Hypergraph:
    """Write the blueprint and build H from `interfaces` for `orch`, as planning does (stubs are not written)."""
    blueprint = {"interfaces": interfaces, "entrypoint": entrypoint or "", "planned_chapters": chapters or [], "metrics": metrics or [], "plots": plots or ""}
    orch.blueprint_path.write_text(json.dumps(blueprint), encoding="utf-8")
    h, _problems = build_from_plan(interfaces, entrypoint, tasks or [], chapters or [], metrics or [], plots)
    save(h, orch.hypergraph_path)
    orch.hypergraph = h
    return h


def set_plan_facts(orch: Any, **facts: Any) -> None:
    """Change a fact of the plan the way the harness keeps it (§LXVI H1): in H (`I.spec["interface"]`, `R:run.spec`)
    and in its copy, the blueprint. A test that wrote the blueprint alone now changes nothing the harness reads."""
    from adk.orchestration.building.plan_facts import RUN_KEYS

    blueprint = json.loads(orch.blueprint_path.read_text(encoding="utf-8")) if orch.blueprint_path.exists() else {}
    h = orch._project_h()
    for rel, source in (facts.pop("interfaces", None) or {}).items():
        blueprint.setdefault("interfaces", {})[rel] = source
        if h is not None and f"I:{rel}" in h.edges:
            h.edges[f"I:{rel}"].spec["interface"] = source
    run = h.edges.get("R:run") if h is not None else None
    for key, value in facts.items():
        blueprint[key] = value
        if run is not None and key in RUN_KEYS:
            run.spec[RUN_KEYS[key]] = value
    if h is not None:
        save(h, orch.hypergraph_path)
    orch.blueprint_path.write_text(json.dumps(blueprint), encoding="utf-8")
