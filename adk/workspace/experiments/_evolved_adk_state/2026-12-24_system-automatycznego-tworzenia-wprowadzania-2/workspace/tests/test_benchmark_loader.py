import json
from pathlib import Path
from unittest.mock import patch
import pytest
import benchmark_loader
from adk_params import BENCHMARK_TASKS
from benchmark_loader import load_all_results, load_all_events, load_all_times, load_all_blueprints

@pytest.fixture
def fake_workspace(tmp_path: Path) -> Path:
    """Create a minimal benchmark workspace with two tasks."""
    task_ids = BENCHMARK_TASKS[:2]
    for task_id in task_ids:
        task_dir = tmp_path / task_id
        task_dir.mkdir()
        (task_dir / 'results').mkdir()
        (task_dir / 'logs').mkdir()
    results_csv = tmp_path / task_ids[0] / 'results' / 'results.csv'
    results_csv.write_text('metric,value\naccuracy,0.95\nf1,0.88\n')
    events1 = tmp_path / task_ids[0] / 'logs' / 'events.jsonl'
    events1.write_text(json.dumps({'event': 'start', 'step': 1}) + '\n' + '\n' + json.dumps({'event': 'end', 'step': 2}) + '\n')
    events2 = tmp_path / task_ids[1] / 'logs' / 'events.jsonl'
    events2.write_text(json.dumps({'event': 'start', 'step': 1}) + '\n')
    times1 = tmp_path / task_ids[0] / 'logs' / 'experiment_times.jsonl'
    times1.write_text(json.dumps({'phase': 'train', 'seconds': 10.5}) + '\n' + json.dumps({'phase': 'eval', 'seconds': 2.3}) + '\n')
    times2 = tmp_path / task_ids[1] / 'logs' / 'experiment_times.jsonl'
    times2.write_text(json.dumps({'phase': 'build', 'seconds': 5.0}) + '\n')
    bp1 = tmp_path / task_ids[0] / 'academic_blueprint.json'
    bp1.write_text(json.dumps({'thesis_title': 'Test1', 'metrics': ['acc']}))
    bp2 = tmp_path / task_ids[1] / 'academic_blueprint.json'
    bp2.write_text(json.dumps({'thesis_title': 'Test2', 'metrics': ['f1']}))
    with patch.object(benchmark_loader, 'BENCHMARKS_DIR', str(tmp_path)):
        yield tmp_path

def test_constants_are_strings():
    assert isinstance(benchmark_loader.BENCHMARKS_DIR, str)
    assert isinstance(benchmark_loader.EVENTS_FILE, str)
    assert benchmark_loader.EVENTS_FILE == 'events.jsonl'
    assert isinstance(benchmark_loader.EXPERIMENT_TIMES_FILE, str)
    assert benchmark_loader.EXPERIMENT_TIMES_FILE == 'experiment_times.jsonl'
    assert isinstance(benchmark_loader.RESULTS_SUBDIR, str)
    assert benchmark_loader.RESULTS_SUBDIR == 'results'
    assert isinstance(benchmark_loader.LOGS_SUBDIR, str)
    assert benchmark_loader.LOGS_SUBDIR == 'logs'

class TestLoadAllResults:

    def test_returns_pairs_for_every_task(self, fake_workspace: Path):
        result = load_all_results()
        assert isinstance(result, list)
        assert len(result) == len(BENCHMARK_TASKS)
        for pair in result:
            assert isinstance(pair, tuple)
            assert len(pair) == 2
            assert isinstance(pair[0], str)
            assert isinstance(pair[1], list)

    def test_order_matches_benchmark_tasks(self, fake_workspace: Path):
        result = load_all_results()
        task_ids = [pair[0] for pair in result]
        assert task_ids == BENCHMARK_TASKS

    def test_parses_csv_rows_for_existing_file(self, fake_workspace: Path):
        result = load_all_results()
        first_task_id = BENCHMARK_TASKS[0]
        rows = dict(result)[first_task_id]
        assert len(rows) == 2
        assert rows[0]['metric'] == 'accuracy'
        assert rows[0]['value'] == '0.95'
        assert rows[1]['metric'] == 'f1'
        assert rows[1]['value'] == '0.88'

    def test_empty_list_when_no_results_file(self, fake_workspace: Path):
        result = load_all_results()
        rows = dict(result)[BENCHMARK_TASKS[1]]
        assert rows == []

    def test_row_dicts_map_header_to_string_value(self, fake_workspace: Path):
        result = load_all_results()
        rows = dict(result)[BENCHMARK_TASKS[0]]
        for row in rows:
            for key, val in row.items():
                assert isinstance(key, str)
                assert isinstance(val, str)

    def test_detects_actual_csv_data_correctly(self, fake_workspace: Path):
        result = load_all_results()
        rows = dict(result)[BENCHMARK_TASKS[0]]
        metrics = [r['metric'] for r in rows]
        values = [r['value'] for r in rows]
        assert 'accuracy' in metrics
        assert 'f1' in metrics
        assert '0.95' in values
        assert '0.88' in values

class TestLoadAllEvents:

    def test_returns_pairs_for_every_task(self, fake_workspace: Path):
        result = load_all_events()
        assert isinstance(result, list)
        assert len(result) == len(BENCHMARK_TASKS)
        for pair in result:
            assert isinstance(pair, tuple)
            assert len(pair) == 2
            assert isinstance(pair[0], str)
            assert isinstance(pair[1], list)

    def test_order_matches_benchmark_tasks(self, fake_workspace: Path):
        result = load_all_events()
        task_ids = [pair[0] for pair in result]
        assert task_ids == BENCHMARK_TASKS

    def test_parses_jsonl_events(self, fake_workspace: Path):
        result = load_all_events()
        events = dict(result)[BENCHMARK_TASKS[0]]
        assert len(events) == 2
        assert events[0]['event'] == 'start'
        assert events[1]['event'] == 'end'

    def test_skips_blank_lines(self, fake_workspace: Path):
        result = load_all_events()
        events = dict(result)[BENCHMARK_TASKS[0]]
        assert len(events) == 2

    def test_empty_list_when_no_events_file(self, tmp_path: Path):
        with patch.object(benchmark_loader, 'BENCHMARKS_DIR', str(tmp_path)):
            result = load_all_events()
            for _, events in result:
                assert isinstance(events, list)
                assert events == []

    def test_events_are_dicts(self, fake_workspace: Path):
        result = load_all_events()
        for _, events in result:
            for event in events:
                assert isinstance(event, dict)

    def test_detects_actual_event_data(self, fake_workspace: Path):
        result = load_all_events()
        events = dict(result)[BENCHMARK_TASKS[0]]
        event_types = [e['event'] for e in events]
        assert 'start' in event_types
        assert 'end' in event_types

class TestLoadAllTimes:

    def test_returns_pairs_for_every_task(self, fake_workspace: Path):
        result = load_all_times()
        assert isinstance(result, list)
        assert len(result) == len(BENCHMARK_TASKS)
        for pair in result:
            assert isinstance(pair, tuple)
            assert len(pair) == 2
            assert isinstance(pair[0], str)
            assert isinstance(pair[1], list)

    def test_order_matches_benchmark_tasks(self, fake_workspace: Path):
        result = load_all_times()
        task_ids = [pair[0] for pair in result]
        assert task_ids == BENCHMARK_TASKS

    def test_parses_jsonl_times(self, fake_workspace: Path):
        result = load_all_times()
        times = dict(result)[BENCHMARK_TASKS[0]]
        assert len(times) == 2
        assert times[0]['phase'] == 'train'
        assert times[0]['seconds'] == 10.5
        assert times[1]['phase'] == 'eval'

    def test_empty_list_when_no_times_file(self, tmp_path: Path):
        with patch.object(benchmark_loader, 'BENCHMARKS_DIR', str(tmp_path)):
            result = load_all_times()
            for _, times in result:
                assert times == []

    def test_times_are_dicts(self, fake_workspace: Path):
        result = load_all_times()
        for _, times in result:
            for t in times:
                assert isinstance(t, dict)

    def test_detects_actual_time_values(self, fake_workspace: Path):
        result = load_all_times()
        times = dict(result)[BENCHMARK_TASKS[0]]
        phases = [t['phase'] for t in times]
        seconds = [t['seconds'] for t in times]
        assert 'train' in phases
        assert 'eval' in phases
        assert 10.5 in seconds
        assert 2.3 in seconds

class TestLoadAllBlueprints:

    def test_returns_pairs_for_every_task(self, fake_workspace: Path):
        result = load_all_blueprints()
        assert isinstance(result, list)
        assert len(result) == len(BENCHMARK_TASKS)
        for pair in result:
            assert isinstance(pair, tuple)
            assert len(pair) == 2
            assert isinstance(pair[0], str)
            assert isinstance(pair[1], dict)

    def test_order_matches_benchmark_tasks(self, fake_workspace: Path):
        result = load_all_blueprints()
        task_ids = [pair[0] for pair in result]
        assert task_ids == BENCHMARK_TASKS

    def test_parses_blueprint_json(self, fake_workspace: Path):
        result = load_all_blueprints()
        bp = dict(result)[BENCHMARK_TASKS[0]]
        assert bp['thesis_title'] == 'Test1'
        assert bp['metrics'] == ['acc']

    def test_second_blueprint_parsed_correctly(self, fake_workspace: Path):
        result = load_all_blueprints()
        bp = dict(result)[BENCHMARK_TASKS[1]]
        assert bp['thesis_title'] == 'Test2'
        assert bp['metrics'] == ['f1']

    def test_empty_dict_when_no_blueprint_file(self, tmp_path: Path):
        with patch.object(benchmark_loader, 'BENCHMARKS_DIR', str(tmp_path)):
            result = load_all_blueprints()
            for _, bp in result:
                assert bp == {}

    def test_blueprints_are_dicts(self, fake_workspace: Path):
        result = load_all_blueprints()
        for _, bp in result:
            assert isinstance(bp, dict)

    def test_detects_actual_blueprint_data(self, fake_workspace: Path):
        result = load_all_blueprints()
        bp = dict(result)[BENCHMARK_TASKS[0]]
        assert bp['thesis_title'] != ''
        assert len(bp['metrics']) > 0
