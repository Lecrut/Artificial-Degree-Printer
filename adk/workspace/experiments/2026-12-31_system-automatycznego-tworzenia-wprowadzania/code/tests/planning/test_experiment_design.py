"""§LXXIII.7: the design of the experiment (factors, levels, smoke overrides) checked in the plan and on its results."""

from adk.hypergraph.factors import design_factors, flat_results, missing_levels
from adk.orchestration.planning.spec import factor_problems

PARAMS = '''"""Research parameters."""
N_SEEDS: int = 5
EPSILON_LEVELS: list[float] = [0.0, 0.05, 0.1, 0.3, 1.0]
SMOKE_OVERRIDES: dict = {"N_SEEDS": 1}
'''


def test_a_parameters_module_with_factors_and_smoke_overrides_passes():
    assert design_factors(PARAMS) == {"epsilon": [0.0, 0.05, 0.1, 0.3, 1.0]}
    assert factor_problems(PARAMS) == []


def test_one_level_of_epsilon_and_no_smoke_overrides_are_sent_back_to_the_planner():
    # 01 of 15.12: `EPSILON_FIXED_VALUES = [0.1]`, one level, every strategy the same number.
    found = factor_problems('N_SEEDS: int = 5\nEPSILON_LEVELS: list[float] = [0.1, 0.10]\n')
    assert any(f.startswith("FEW_LEVELS") for f in found)
    assert any(f.startswith("NO_SMOKE_OVERRIDES") for f in found)
    assert factor_problems("N_SEEDS: int = 5\nSMOKE_OVERRIDES: dict = {}\n")[0].startswith("NO_DESIGN_FACTOR")


def test_smoke_overrides_never_shrink_the_levels_or_name_unknown_constants():
    found = factor_problems(PARAMS.replace('{"N_SEEDS": 1}', '{"EPSILON_LEVELS": [0.1], "N_RUNS": 1}'))
    assert len(found) == 1 and "EPSILON_LEVELS, N_RUNS" in found[0]


def test_every_planned_level_needs_its_rows():
    rows = [{"method": "a", "metric": "m", "value": "1", "setting": "epsilon=0.1"},
            {"method": "a", "metric": "m", "value": "2", "setting": "epsilon=1"}]
    assert missing_levels({"epsilon": [0.1, 0.5, 1.0]}, rows) == {"epsilon": [0.5]}


def test_flat_results_name_the_metric_and_the_numbers():
    rows = [
        {"method": "fixed", "metric": "episodes_to_threshold", "value": "200", "std_dev": "0", "setting": ""},
        {"method": "decay", "metric": "episodes_to_threshold", "value": "200", "std_dev": "0", "setting": ""},
        {"method": "fixed", "metric": "win_rate", "value": "0.8", "std_dev": "0.1", "setting": ""},
        {"method": "decay", "metric": "win_rate", "value": "0.9", "std_dev": "0.1", "setting": ""},
        *({"method": "fixed", "metric": "win_rate", "value": "0.5", "setting": f"epsilon={e}"} for e in (0.0, 0.1, 1.0)),
    ]
    flat = flat_results({"epsilon": [0.0, 0.1, 1.0]}, rows)
    assert {"metric": "episodes_to_threshold", "value": 200.0, "methods": ["decay", "fixed"]} in flat
    assert any(f.get("factor") == "epsilon" and f["metric"] == "win_rate" for f in flat)
    assert len(flat) == 2


def test_a_factor_is_one_whether_its_name_is_singular_or_plural() -> None:
    """2026-12-20: `TASK_SIZES_LEVELS` and rows labelled by the plan's `TASK_SIZE_FACTOR = 'task_size'`: every level
    was measured, and the check found none (21 failed verdicts)."""
    rows = [{"setting": f"task_size={s};complexity={c}"} for s in ("small", "large") for c in ("low", "high")]
    factors = {"task_sizes": ["small", "large"], "complexities": ["low", "high"], "loss": ["l1"]}
    assert missing_levels(factors, rows) == {"loss": ["l1"]}
