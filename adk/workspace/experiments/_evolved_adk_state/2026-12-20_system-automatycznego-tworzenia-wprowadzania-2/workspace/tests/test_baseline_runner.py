import pytest
from baseline_runner import (
    BASELINE_FAILURE_KINDS,
    BASELINE_BASE_SUCCESS_RATE,
    BASELINE_COMPLEXITY_PENALTY,
    BASELINE_QUALITY_BASE,
    BASELINE_COMPLEXITY_MULTIPLIER,
    run_baseline,
    process_task_linear,
)


# --- Constants ---


def test_baseline_failure_kinds_type_and_values():
    assert isinstance(BASELINE_FAILURE_KINDS, list)
    assert all(isinstance(k, str) for k in BASELINE_FAILURE_KINDS)
    assert set(BASELINE_FAILURE_KINDS) == {"test_failure", "build_error", "type_error"}


def test_baseline_constants_types():
    assert isinstance(BASELINE_BASE_SUCCESS_RATE, float)
    assert isinstance(BASELINE_COMPLEXITY_PENALTY, float)
    assert isinstance(BASELINE_QUALITY_BASE, float)
    assert isinstance(BASELINE_COMPLEXITY_MULTIPLIER, dict)


def test_baseline_complexity_multiplier_values():
    assert BASELINE_COMPLEXITY_MULTIPLIER["low"] < BASELINE_COMPLEXITY_MULTIPLIER["medium"]
    assert BASELINE_COMPLEXITY_MULTIPLIER["medium"] < BASELINE_COMPLEXITY_MULTIPLIER["high"]
    assert all(isinstance(v, int) for v in BASELINE_COMPLEXITY_MULTIPLIER.values())


# --- process_task_linear ---


def _make_task(spec_id=1, complexity="low", token_budget=1000, max_repair=2):
    return {
        "spec_id": spec_id,
        "complexity": complexity,
        "token_budget": token_budget,
        "max_repair_attempts": max_repair,
    }


def test_process_task_linear_returns_all_required_keys():
    result = process_task_linear(_make_task(spec_id=42), seed=0)
    assert set(result.keys()) == {"spec_id", "success", "quality", "attempts", "recovered"}


def test_process_task_linear_values_are_correct_types():
    result = process_task_linear(_make_task(spec_id=7), seed=0)
    assert result["spec_id"] == 7
    assert isinstance(result["success"], bool)
    assert isinstance(result["quality"], float)
    assert isinstance(result["attempts"], int)
    assert isinstance(result["recovered"], bool)


def test_process_task_linear_attempts_always_one():
    for sid in range(10):
        result = process_task_linear(_make_task(spec_id=sid), seed=sid)
        assert result["attempts"] == 1, f"attempts != 1 for spec_id={sid}"


def test_process_task_linear_recovered_always_false():
    for sid in range(10):
        result = process_task_linear(_make_task(spec_id=sid), seed=sid)
        assert result["recovered"] is False, f"recovered not False for spec_id={sid}"


def test_process_task_linear_quality_in_range():
    for sid in range(50):
        for cx in ["low", "medium", "high"]:
            result = process_task_linear(_make_task(spec_id=sid, complexity=cx), seed=sid)
            assert 0.0 <= result["quality"] <= 1.0, (
                f"quality {result['quality']} out of [0,1] for spec_id={sid}, complexity={cx}"
            )


def test_process_task_linear_deterministic_with_same_seed():
    task = _make_task(spec_id=5)
    r1 = process_task_linear(task, seed=10)
    r2 = process_task_linear(task, seed=10)
    assert r1["success"] == r2["success"]
    assert r1["quality"] == r2["quality"]


def test_process_task_linear_spec_id_matches_input():
    for sid in [0, 1, 99, 12345]:
        result = process_task_linear(_make_task(spec_id=sid), seed=0)
        assert result["spec_id"] == sid


def test_process_task_linear_default_seed_works():
    result = process_task_linear(_make_task(spec_id=1))
    assert result["attempts"] == 1
    assert result["recovered"] is False
    assert 0.0 <= result["quality"] <= 1.0


# --- run_baseline ---


def _make_tasks(n=5, complexity="low"):
    return [
        {
            "spec_id": i,
            "complexity": complexity,
            "token_budget": 1000,
            "max_repair_attempts": 2,
        }
        for i in range(n)
    ]


def test_run_baseline_returns_all_required_keys():
    result = run_baseline(_make_tasks(3), seed=0)
    assert set(result.keys()) == {"success_rate", "quality_score", "recovery_rate", "results"}


def test_run_baseline_value_types():
    result = run_baseline(_make_tasks(3), seed=0)
    assert isinstance(result["success_rate"], float)
    assert isinstance(result["quality_score"], float)
    assert isinstance(result["recovery_rate"], float)
    assert isinstance(result["results"], list)


def test_run_baseline_empty_tasks():
    result = run_baseline([], seed=0)
    assert result["success_rate"] == 0.0
    assert result["quality_score"] == 0.0
    assert result["recovery_rate"] == 0.0
    assert result["results"] == []


def test_run_baseline_recovery_rate_always_zero():
    for seed in range(10):
        result = run_baseline(_make_tasks(5), seed=seed)
        assert result["recovery_rate"] == 0.0, f"recovery_rate != 0.0 for seed={seed}"


def test_run_baseline_results_count_matches_tasks():
    tasks = _make_tasks(8)
    result = run_baseline(tasks, seed=0)
    assert len(result["results"]) == len(tasks)


def test_run_baseline_results_in_input_order():
    tasks = _make_tasks(6)
    result = run_baseline(tasks, seed=0)
    result_ids = [r["spec_id"] for r in result["results"]]
    assert result_ids == [t["spec_id"] for t in tasks]


def test_run_baseline_success_rate_in_range():
    for seed in range(20):
        result = run_baseline(_make_tasks(10), seed=seed)
        assert 0.0 <= result["success_rate"] <= 1.0


def test_run_baseline_quality_score_in_range():
    for seed in range(20):
        result = run_baseline(_make_tasks(10), seed=seed)
        assert 0.0 <= result["quality_score"] <= 1.0


def test_run_baseline_deterministic_same_seed():
    tasks = _make_tasks(5)
    r1 = run_baseline(tasks, seed=42)
    r2 = run_baseline(tasks, seed=42)
    assert r1["success_rate"] == r2["success_rate"]
    assert r1["quality_score"] == r2["quality_score"]
    assert r1["recovery_rate"] == r2["recovery_rate"]
    assert len(r1["results"]) == len(r2["results"])
    for a, b in zip(r1["results"], r2["results"]):
        assert a["success"] == b["success"]
        assert a["quality"] == b["quality"]


def test_run_baseline_not_all_identical_across_seeds():
    """Different seeds produce different RNG streams, so outcomes should differ
    with enough tasks (at least one seed differs from another)."""
    tasks = _make_tasks(100)
    rates = set()
    for seed in range(15):
        r = run_baseline(tasks, seed=seed)
        rates.add(r["success_rate"])
    assert len(rates) > 1, "All seeds produced the same success_rate — RNG not varying"


def test_run_baseline_success_rate_matches_individual_results():
    tasks = _make_tasks(20)
    result = run_baseline(tasks, seed=7)
    successes = sum(1 for r in result["results"] if r["success"])
    expected_rate = successes / len(tasks)
    assert abs(result["success_rate"] - expected_rate) < 1e-9


def test_run_baseline_quality_score_matches_average():
    tasks = _make_tasks(20)
    result = run_baseline(tasks, seed=7)
    expected_q = sum(r["quality"] for r in result["results"]) / len(tasks)
    assert abs(result["quality_score"] - expected_q) < 1e-9


def test_run_baseline_each_result_has_required_keys():
    tasks = _make_tasks(4)
    result = run_baseline(tasks, seed=0)
    for r in result["results"]:
        assert set(r.keys()) == {"spec_id", "success", "quality", "attempts", "recovered"}
        assert r["attempts"] == 1
        assert r["recovered"] is False
