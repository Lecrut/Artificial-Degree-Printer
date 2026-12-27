"""§LXXIX: the planner and the coder read real records of the author's data, not a guess of its field names."""

from __future__ import annotations

import json
from pathlib import Path

from adk.tools.planning.data_samples import SAMPLES_CHARS, data_samples


def test_the_sample_shows_the_fields_and_the_values_they_take(tmp_path: Path):
    (tmp_path / "events.jsonl").write_text("\n".join(json.dumps({"event": e, "n": 1}) for e in ["TASK_START", "TASK_DONE"] * 3), encoding="utf-8")
    [sample] = data_samples(tmp_path, ["events.jsonl"]).values()
    assert sample["records"][0] == {"event": "TASK_START", "n": 1}
    assert sample["values"]["event"] == ["TASK_DONE", "TASK_START"]


def test_files_of_one_name_are_one_sample_and_a_module_gets_only_what_it_names(tmp_path: Path):
    for run in ("a", "b"):
        (tmp_path / run).mkdir()
        (tmp_path / run / "results.csv").write_text("method,value\nx,1\nx,2\n", encoding="utf-8")
    (tmp_path / "plan.json").write_text('{"modules": ["m"]}', encoding="utf-8")
    (tmp_path / "broken.json").write_text("{", encoding="utf-8")
    items = ["a/results.csv", "b/results.csv", "plan.json", "broken.json"]
    assert set(data_samples(tmp_path, items)) == {"a/results.csv", "plan.json"}
    assert data_samples(tmp_path, items)["a/results.csv"]["files_of_this_name"] == 2
    assert set(data_samples(tmp_path, items, "reads plan.json")) == {"plan.json"}


def test_the_samples_stay_within_their_budget(tmp_path: Path):
    for i in range(30):
        (tmp_path / f"d{i}.json").write_text(json.dumps({f"key{k}": "x" * 70 for k in range(40)}), encoding="utf-8")
    samples = data_samples(tmp_path, [f"d{i}.json" for i in range(30)])
    assert samples and len(json.dumps(list(samples.values()))) <= SAMPLES_CHARS + 2 * len(samples)


def test_a_log_of_whole_prompts_is_read_to_its_end(tmp_path: Path):
    """27.12: the first 4 MB held 21 of 33 records, and the names of the agents were left out of the values."""
    agents = ["code_auditor", "seed_coder"]
    rows = [{"agent": agents[i % 2] if i < 20 else "symbolic_auditor", "prompt": "x" * 250_000} for i in range(24)]
    (tmp_path / "log.jsonl").write_text("\n".join(json.dumps(r) for r in rows), encoding="utf-8")
    [sample] = data_samples(tmp_path, ["log.jsonl"]).values()
    assert sample["values"]["agent"] == ["code_auditor", "seed_coder", "symbolic_auditor"]
