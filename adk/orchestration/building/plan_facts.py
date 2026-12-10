"""What the plan says, read from H (§LXVI H1): the interface text of every module (`I.spec["interface"]`, σ is
computed from it) and the experiment's settings (`R:run.spec`). The blueprint keeps a copy for the viewer and for H
built before 10.12 (a resumed run), and is read only where H does not have the fact. Before, `_change_spec` changed σ
in H and left the blueprint's text as it was: 01 of 9.12 had `WINDOW_SIZE` in σ of `params.py` and not in the
interface the coder, the tester and the code auditor were shown, and a redesign rebuilt H from the blueprint."""

from __future__ import annotations

from typing import Any

from adk.hypergraph import Hypergraph

# The plan's key -> its key in `R:run.spec`.
RUN_KEYS = {"entrypoint": "entry", "metrics": "metrics", "plots": "plots", "parameters": "parameters"}


def planned_interfaces(h: Hypergraph | None, blueprint: Any) -> dict[str, str]:
    """Module -> its planned interface text: H's, the blueprint's only for a module H has no text for."""
    stored = blueprint.get("interfaces") if isinstance(blueprint, dict) and isinstance(blueprint.get("interfaces"), dict) else {}
    found = {
        e.id.removeprefix("I:"): str(e.spec["interface"])
        for e in (h.edges.values() if h is not None else []) if e.type == "I" and e.spec.get("interface")
    }
    return {**stored, **found}


def plan_setting(h: Hypergraph | None, blueprint: Any, key: str) -> Any:
    """`entrypoint`, `metrics`, `plots` or `parameters` of the plan: from `R:run.spec`, the blueprint's before H has it."""
    run = h.edges.get("R:run") if h is not None else None
    if run is not None and RUN_KEYS[key] in run.spec:
        return run.spec[RUN_KEYS[key]]
    value = blueprint.get(key) if isinstance(blueprint, dict) else None
    return list(value or []) if key == "metrics" else str(value or "")
