import json

import pytest

import load_benchmarks


def _write_json(path, obj):
    path.write_text(json.dumps(obj), encoding="utf-8")


@pytest.fixture()
def bench_path(tmp_path, monkeypatch):
    """Redirect _BENCHMARKS_PATH to tmp_path and return it."""
    p = tmp_path / "bench.json"
    monkeypatch.setattr(load_benchmarks, "_BENCHMARKS_PATH", str(p))
    monkeypatch.setattr(load_benchmarks, "_ABLATION_PATH", str(tmp_path / "ablation.json"))
    return p


@pytest.fixture()
def ablation_path(tmp_path, monkeypatch):
    """Redirect _ABLATION_PATH to tmp_path and return it."""
    p = tmp_path / "ablation.json"
    monkeypatch.setattr(load_benchmarks, "_BENCHMARKS_PATH", str(tmp_path / "bench.json"))
    monkeypatch.setattr(load_benchmarks, "_ABLATION_PATH", str(p))
    return p


@pytest.fixture()
def both_paths(tmp_path, monkeypatch):
    """Redirect both paths to tmp_path, return (bench_path, ablation_path)."""
    bp = tmp_path / "bench.json"
    ap = tmp_path / "ablation.json"
    monkeypatch.setattr(load_benchmarks, "_BENCHMARKS_PATH", str(bp))
    monkeypatch.setattr(load_benchmarks, "_ABLATION_PATH", str(ap))
    return bp, ap


def test_return_type_is_list(both_paths):
    result = load_benchmarks.load_tasks()
    assert isinstance(result, list)


def test_missing_files_returns_empty(both_paths):
    result = load_benchmarks.load_tasks()
    assert result == []


def test_determinism(bench_path):
    task = {"task_id": "t1", "status": "COMPLETED", "domain": "AI", "title_en": "Test"}
    _write_json(bench_path, {"tasks": [task]})
    first = load_benchmarks.load_tasks()
    second = load_benchmarks.load_tasks()
    assert first == second


def test_normalization_values(bench_path):
    task = {
        "task_id": "task_42",
        "status": "COMPLETED",
        "domain": "NLP",
        "title_en": "Testing Load",
        "replan_count": 3,
        "architecture_cycles": 2,
        "token_usage": {
            "total_tokens": 1000,
            "total_prompt_tokens": 600,
            "total_completion_tokens": 400,
        },
        "total_elapsed_ms": 5000.0,
        "total_elapsed_seconds": 5.0,
    }
    _write_json(bench_path, {"tasks": [task]})
    result = load_benchmarks.load_tasks()
    assert len(result) == 1
    rec = result[0]
    assert rec["task_id"] == "task_42"
    assert rec["dataset"] == "benchmarks"
    assert rec["status"] == "COMPLETED"
    assert rec["domain"] == "NLP"
    assert rec["title_en"] == "Testing Load"
    assert rec["replan_count"] == 3
    assert rec["architecture_cycles"] == 2
    assert rec["total_tokens"] == 1000
    assert rec["total_prompt_tokens"] == 600
    assert rec["total_completion_tokens"] == 400
    assert rec["elapsed_ms"] == pytest.approx(5000.0)
    assert rec["elapsed_seconds"] == pytest.approx(5.0)


def test_dataset_label_ablation(ablation_path):
    task = {
        "task_id": "abl_1",
        "status": "FAILED",
        "domain": "CV",
        "title_en": "Ablation Task",
        "token_usage": {"total_tokens": 100, "total_prompt_tokens": 60, "total_completion_tokens": 40},
        "total_elapsed_ms": 2000.0,
        "total_elapsed_seconds": 2.0,
    }
    _write_json(ablation_path, {"tasks": [task]})
    result = load_benchmarks.load_tasks()
    assert len(result) == 1
    assert result[0]["dataset"] == "ablation"


def test_concatenation_both_datasets(both_paths):
    bp, ap = both_paths
    bench_task = {"task_id": "b1", "status": "COMPLETED", "domain": "D1", "title_en": "B"}
    abl_task = {"task_id": "a1", "status": "FAILED", "domain": "D2", "title_en": "A"}
    _write_json(bp, {"tasks": [bench_task]})
    _write_json(ap, {"tasks": [abl_task]})
    result = load_benchmarks.load_tasks()
    assert len(result) == 2
    datasets = {r["dataset"] for r in result}
    assert datasets == {"benchmarks", "ablation"}
    task_ids = {r["task_id"] for r in result}
    assert task_ids == {"b1", "a1"}


def test_defaults_for_missing_fields(bench_path):
    minimal_task = {"task_id": "min1", "status": "COMPLETED", "domain": "X", "title_en": "Min"}
    _write_json(bench_path, {"tasks": [minimal_task]})
    result = load_benchmarks.load_tasks()
    assert len(result) == 1
    rec = result[0]
    assert rec["replan_count"] == 0
    assert rec["architecture_cycles"] == 0
    assert rec["total_tokens"] == 0
    assert rec["total_prompt_tokens"] == 0
    assert rec["total_completion_tokens"] == 0
    assert rec["elapsed_ms"] == 0.0
    assert rec["elapsed_seconds"] == 0.0


def test_malformed_file_skipped(bench_path):
    _write_json(bench_path, {"no_tasks_key": True})
    result = load_benchmarks.load_tasks()
    assert result == []


def test_elapsed_seconds_from_ms(bench_path):
    task = {
        "task_id": "t_ms",
        "status": "COMPLETED",
        "domain": "Calc",
        "title_en": "MS Calc",
        "total_elapsed_ms": 2500.0,
    }
    _write_json(bench_path, {"tasks": [task]})
    result = load_benchmarks.load_tasks()
    assert len(result) == 1
    assert result[0]["elapsed_seconds"] == pytest.approx(2.5)


def test_top_level_token_fallback(bench_path):
    task = {
        "task_id": "t_top",
        "status": "COMPLETED",
        "domain": "Top",
        "title_en": "Top Level Tokens",
        "total_tokens": 777,
        "total_prompt_tokens": 500,
        "total_completion_tokens": 277,
        "total_elapsed_ms": 1000.0,
        "total_elapsed_seconds": 1.0,
    }
    _write_json(bench_path, {"tasks": [task]})
    result = load_benchmarks.load_tasks()
    assert len(result) == 1
    rec = result[0]
    assert rec["total_tokens"] == 777
    assert rec["total_prompt_tokens"] == 500
    assert rec["total_completion_tokens"] == 277


def test_non_list_tasks_skipped(bench_path):
    _write_json(bench_path, {"tasks": "not a list"})
    result = load_benchmarks.load_tasks()
    assert result == []


def test_multiple_tasks_preserved(bench_path):
    tasks = [
        {"task_id": f"t{i}", "status": "COMPLETED", "domain": "D", "title_en": f"Task {i}"}
        for i in range(3)
    ]
    _write_json(bench_path, {"tasks": tasks})
    result = load_benchmarks.load_tasks()
    assert len(result) == 3
    ids = {r["task_id"] for r in result}
    assert ids == {"t0", "t1", "t2"}


def test_required_keys_present(bench_path):
    task = {
        "task_id": "t1",
        "status": "COMPLETED",
        "domain": "AI",
        "title_en": "Test Task",
        "replan_count": 2,
        "architecture_cycles": 1,
        "token_usage": {
            "total_tokens": 500,
            "total_prompt_tokens": 300,
            "total_completion_tokens": 200,
        },
        "total_elapsed_ms": 1234.5,
        "total_elapsed_seconds": 1.2345,
    }
    _write_json(bench_path, {"tasks": [task]})
    result = load_benchmarks.load_tasks()
    assert len(result) >= 1
    expected_keys = {
        "task_id", "dataset", "status", "domain", "title_en",
        "replan_count", "architecture_cycles",
        "total_tokens", "total_prompt_tokens", "total_completion_tokens",
        "elapsed_ms", "elapsed_seconds",
    }
    for record in result:
        assert set(record.keys()) >= expected_keys


def test_token_usage_nested_takes_priority_over_top_level(bench_path):
    task = {
        "task_id": "prio1",
        "status": "COMPLETED",
        "domain": "P",
        "title_en": "Priority",
        "token_usage": {
            "total_tokens": 111,
            "total_prompt_tokens": 70,
            "total_completion_tokens": 41,
        },
        "total_tokens": 999,
        "total_prompt_tokens": 888,
        "total_completion_tokens": 777,
        "total_elapsed_ms": 500.0,
        "total_elapsed_seconds": 0.5,
    }
    _write_json(bench_path, {"tasks": [task]})
    result = load_benchmarks.load_tasks()
    assert len(result) == 1
    rec = result[0]
    assert rec["total_tokens"] == 111
    assert rec["total_prompt_tokens"] == 70
    assert rec["total_completion_tokens"] == 41
