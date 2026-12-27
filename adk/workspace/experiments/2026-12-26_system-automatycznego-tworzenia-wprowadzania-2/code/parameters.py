"""Holds all research parameters: file paths for loading author result logs, agent-to-phase mapping, model tier names, percentile levels for distribution analysis, display labels for tables and figures, declared metric names, hypothesis method and baseline names, and smoke overrides."""

LOG_FILES: list[str] = [
    "adk/logs/llm_interactions.jsonl",
]

AGENT_PHASE_MAP: dict[str, str] = {
    "initial_task_planner": "planning",
    "task_critic_guard": "planning",
    "plan_module": "planning",
    "seed_coder": "building",
    "module_coder": "building",
    "paper_writer": "building",
    "tester": "building",
    "writer": "building",
    "verification": "verification",
    "audit": "verification",
    "contract_check": "verification",
    "repair": "repair",
    "redesign": "repair",
    "evolution": "evolution",
}

TIER_NAMES: list[str] = ["LRM", "SML"]

PERCENTILE_LEVELS: list[float] = [50.0, 90.0]

MIN_CALLS_PER_PHASE: int = 1

SMOKE_OVERRIDES: dict[str, int] = {
    "MAX_RECORDS": 10,
}

LABELS: dict[str, str] = {
    "median_latency_ms": "Mediana opóźnienia (ms)",
    "p90_latency_ms": "90. percentyl opóźnienia (ms)",
    "call_count": "Liczba wywołań LLM",
    "total_wall_time_s": "Łączny czas ściany (s)",
    "planning": "Planowanie",
    "building": "Budowanie",
    "verification": "Weryfikacja",
    "repair": "Naprawa",
    "evolution": "Ewolucja",
    "LRM": "Duży model (LRM)",
    "SML": "Mały model (SML)",
    "verification_repair_phase": "Fazy weryfikacji i naprawy",
    "planning_building_phase": "Fazy planowania i budowania",
}

DECLARED_METRICS: list[str] = [
    "median_latency_ms",
    "p90_latency_ms",
    "call_count",
    "total_wall_time_s",
]

HYPOTHESIS_METHOD: str = "verification_repair_phase"

BASELINE_METHOD: str = "planning_building_phase"

_TOP_LEVEL_PHASES: list[str] = [
    "planning",
    "building",
    "verification",
    "repair",
    "evolution",
]
