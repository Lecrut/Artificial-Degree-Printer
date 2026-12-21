from __future__ import annotations
from adk.core.models import ModelTier, forced_tier
BENCHMARK_FORCE_TIER_DOC = 'Documentation: HARNESS_FORCE_TIER defaults to LRM, so in benchmark runs all calls go to one model and tier routing is effectively disabled. The routing logic is preserved for future use when multi-tier execution is re-enabled.'

_ESCALATE_TO_LRM_AFTER: int = 2
_DOC_ESCALATE_TO_LRM_AFTER: int = 3
_MECHANICAL_ESCALATE_TO_LRM_AFTER: int = 4

# Public aliases retained for specification compatibility
ESCALATE_TO_LRM_AFTER: int = _ESCALATE_TO_LRM_AFTER
DOC_ESCALATE_TO_LRM_AFTER: int = _DOC_ESCALATE_TO_LRM_AFTER
MECHANICAL_ESCALATE_TO_LRM_AFTER: int = _MECHANICAL_ESCALATE_TO_LRM_AFTER

DOCUMENT_KINDS = ('chapter', 'bib')

def select_model_tier(failures: int=0, *, kind: str | None=None, mechanical: bool=False) -> ModelTier:
    """Tier for a build attempt: 'SML' by default, 'LRM' once the small model has failed `failures` times.

    `kind` is the kind of the vertex in H (documents escalate later than code), `mechanical` says that every finding
    of the failure names its own fix.

    Until 2026-11-14 the tier followed the node (`degree >= 2 or weight > 1.5`), which in any project with code,
    tests and a thesis meant LRM for almost every task and, after the weight escalation, for the rest of the run:
    83% of the 2026-11-13 run's model time went to the large model."""
    if (forced := forced_tier()):
        return forced
    failures = int(failures)
    if mechanical:
        return 'LRM' if failures >= _MECHANICAL_ESCALATE_TO_LRM_AFTER else 'SML'
    limit = _DOC_ESCALATE_TO_LRM_AFTER if kind in DOCUMENT_KINDS else _ESCALATE_TO_LRM_AFTER
    return 'LRM' if failures >= limit else 'SML'

def select_planning_tier(agent: str, *, attempt: int=1, has_feedback: bool=False) -> ModelTier:
    """Tier for a planning call. Only the first answer of a module author is the small model's: the outline it builds on
    is decided and so are the interfaces it depends on. Every correction, every critic and every decision about the
    architecture is the large model's (§XXIX D6)."""
    if (forced := forced_tier()):
        return forced
    return 'SML' if agent == 'plan_module' and attempt == 1 and (not has_feedback) else 'LRM'
