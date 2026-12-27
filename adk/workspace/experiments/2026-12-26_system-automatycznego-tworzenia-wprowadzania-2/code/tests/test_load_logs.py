import json
import pytest
from load_logs import REQUIRED_FIELDS, load_all_interactions

@pytest.fixture(autouse=True)
def _patch_log_sources(tmp_path, monkeypatch):
    """Patch LOG_FILES and BENCHMARK_LOG_DIRS on load_logs so no real files are read."""
    import load_logs
    empty_logs_dir = tmp_path / 'logs'
    empty_logs_dir.mkdir()
    empty_bench_dir = tmp_path / 'bench'
    empty_bench_dir.mkdir()
    monkeypatch.setattr(load_logs, 'LOG_FILES', [str(empty_logs_dir / 'empty.jsonl')])
    monkeypatch.setattr(load_logs, 'BENCHMARK_LOG_DIRS', [str(empty_bench_dir)])

@pytest.fixture
def _populated_logs(tmp_path, monkeypatch):
    """Set up LOG_FILES and BENCHMARK_LOG_DIRS on load_logs pointing to tmp_path with sample records."""
    import load_logs
    main_log = tmp_path / 'llm_interactions.jsonl'
    main_records = [{'step_index': 1, 'timestamp': '2026-10-25T10:46:48.322973+00:00', 'agent': 'initial_task_planner', 'provider': 'ollama', 'model_tier': 'LRM', 'model_name': 'qwen3-coder:latest', 'elapsed_ms': 32360.46, 'decision_summary': 'test', 'system_prompt': '', 'user_payload': {}, 'combined_prompt': '', 'raw_response': '', 'parsed_output': {}}, {'step_index': 2, 'timestamp': '2026-10-25T10:47:07.981874+00:00', 'agent': 'task_critic_guard', 'provider': 'ollama', 'model_tier': 'SML', 'model_name': 'gemma4:e2b', 'elapsed_ms': 18129.65, 'decision_summary': 'test', 'system_prompt': '', 'user_payload': {}, 'combined_prompt': '', 'raw_response': '', 'parsed_output': {}}]
    with open(main_log, 'w', encoding='utf-8') as f:
        for rec in main_records:
            f.write(json.dumps(rec) + '\n')
    bench_dir = tmp_path / 'bench_logs'
    bench_dir.mkdir()
    trace_log = bench_dir / 'agent_trace.jsonl'
    bench_records = [{'elapsed_ms': 5000.0, 'agent': 'seed_coder', 'model_tier': 'LRM', 'model_name': 'qwen3-coder:latest', 'provider': 'ollama'}]
    with open(trace_log, 'w', encoding='utf-8') as f:
        for rec in bench_records:
            f.write(json.dumps(rec) + '\n')
    monkeypatch.setattr(load_logs, 'LOG_FILES', [str(main_log)])
    monkeypatch.setattr(load_logs, 'BENCHMARK_LOG_DIRS', [str(bench_dir)])
    return {'main_log': main_log, 'bench_dir': bench_dir, 'main_records': main_records}

class TestRequiredFields:

    def test_type_is_list(self):
        assert isinstance(REQUIRED_FIELDS, list)

    def test_all_elements_are_strings(self):
        assert all((isinstance(f, str) for f in REQUIRED_FIELDS))

    def test_contains_expected_fields(self):
        expected = {'elapsed_ms', 'agent', 'model_tier', 'model_name', 'provider'}
        assert set(REQUIRED_FIELDS) == expected

class TestLoadAllInteractionsNoFiles:

    def test_returns_dict(self):
        result = load_all_interactions()
        assert isinstance(result, dict)

    def test_has_data_key(self):
        result = load_all_interactions()
        assert 'data' in result

    def test_has_n_source_files_key(self):
        result = load_all_interactions()
        assert 'n_source_files' in result

    def test_n_source_files_is_zero(self, tmp_path, monkeypatch):
        import load_logs
        empty_dir = tmp_path / 'empty'
        empty_dir.mkdir()
        monkeypatch.setattr(load_logs, 'LOG_FILES', [])
        monkeypatch.setattr(load_logs, 'BENCHMARK_LOG_DIRS', [str(empty_dir)])
        result = load_all_interactions()
        assert result['n_source_files'] == 0

    def test_data_is_empty_dataframe(self, tmp_path, monkeypatch):
        import pandas as pd
        import load_logs
        empty_dir = tmp_path / 'empty'
        empty_dir.mkdir()
        monkeypatch.setattr(load_logs, 'LOG_FILES', [])
        monkeypatch.setattr(load_logs, 'BENCHMARK_LOG_DIRS', [str(empty_dir)])
        result = load_all_interactions()
        assert isinstance(result['data'], pd.DataFrame)
        assert len(result['data']) == 0

    def test_empty_dataframe_has_correct_columns(self):
        expected_cols = {'elapsed_ms', 'agent', 'model_tier', 'model_name', 'provider', 'phase', 'source_file'}
        result = load_all_interactions()
        assert set(result['data'].columns) == expected_cols

    def test_no_files_returns_same_result(self):
        r1 = load_all_interactions()
        r2 = load_all_interactions()
        assert r1['n_source_files'] == r2['n_source_files']

class TestLoadAllInteractionsWithFiles:

    def test_positive_data_loaded(self, _populated_logs):
        result = load_all_interactions()
        assert len(result['data']) > 0

    def test_n_source_files_positive(self, _populated_logs):
        result = load_all_interactions()
        assert result['n_source_files'] > 0

    def test_n_source_files_count(self, _populated_logs):
        result = load_all_interactions()
        assert result['n_source_files'] >= 1

    def test_dataframe_columns(self, _populated_logs):
        expected_cols = {'elapsed_ms', 'agent', 'model_tier', 'model_name', 'provider', 'phase', 'source_file'}
        result = load_all_interactions()
        assert set(result['data'].columns) == expected_cols

    def test_elapsed_ms_values_from_main_log(self, _populated_logs):
        result = load_all_interactions()
        values = sorted(result['data']['elapsed_ms'].tolist())
        assert 18129.65 in values
        assert 32360.46 in values

    def test_agents_present(self, _populated_logs):
        result = load_all_interactions()
        agents = set(result['data']['agent'].tolist())
        assert 'initial_task_planner' in agents
        assert 'task_critic_guard' in agents

    def test_model_tiers_present(self, _populated_logs):
        result = load_all_interactions()
        tiers = set(result['data']['model_tier'].tolist())
        assert 'LRM' in tiers
        assert 'SML' in tiers

    def test_provider_present(self, _populated_logs):
        result = load_all_interactions()
        providers = set(result['data']['provider'].tolist())
        assert 'ollama' in providers

    def test_phase_assigned(self, _populated_logs):
        from parameters import AGENT_PHASE_MAP
        result = load_all_interactions()
        df = result['data']
        for agent, expected_phase in [('initial_task_planner', AGENT_PHASE_MAP['initial_task_planner']), ('task_critic_guard', AGENT_PHASE_MAP['task_critic_guard'])]:
            row = df[df['agent'] == agent]
            assert len(row) > 0, f'No rows found for agent {agent}'
            assert row['phase'].iloc[0] == expected_phase, f"Expected phase '{expected_phase}' for agent '{agent}', got '{row['phase'].iloc[0]}'"

    def test_source_file_populated(self, _populated_logs):
        result = load_all_interactions()
        sources = result['data']['source_file'].tolist()
        assert all((isinstance(s, str) for s in sources))
        assert all((len(s) > 0 for s in sources))

    def test_benchmark_records_included(self, _populated_logs):
        result = load_all_interactions()
        agents = set(result['data']['agent'].tolist())
        assert 'seed_coder' in agents

    def test_benchmark_elapsed_ms_included(self, _populated_logs):
        result = load_all_interactions()
        assert 5000.0 in result['data']['elapsed_ms'].tolist()

    def test_incomplete_record_skipped(self, tmp_path, monkeypatch):
        import load_logs
        log_file = tmp_path / 'partial.jsonl'
        records = [{'elapsed_ms': 1000.0, 'agent': 'seed_coder', 'model_tier': 'LRM', 'model_name': 'qwen3-coder:latest', 'provider': 'ollama'}, {'elapsed_ms': 2000.0, 'agent': 'task_critic_guard'}]
        with open(log_file, 'w', encoding='utf-8') as f:
            for rec in records:
                f.write(json.dumps(rec) + '\n')
        empty_dir = tmp_path / 'no_bench'
        empty_dir.mkdir()
        monkeypatch.setattr(load_logs, 'LOG_FILES', [str(log_file)])
        monkeypatch.setattr(load_logs, 'BENCHMARK_LOG_DIRS', [str(empty_dir)])
        result = load_all_interactions()
        assert len(result['data']) == 1
        assert result['data']['agent'].iloc[0] == 'seed_coder'

    def test_deterministic_results(self, _populated_logs):
        r1 = load_all_interactions()
        r2 = load_all_interactions()
        assert r1['n_source_files'] == r2['n_source_files']
        assert len(r1['data']) == len(r2['data'])
        assert sorted(r1['data']['agent'].tolist()) == sorted(r2['data']['agent'].tolist())
        assert sorted(r1['data']['elapsed_ms'].tolist()) == sorted(r2['data']['elapsed_ms'].tolist())

    def test_dataframe_has_default_integer_index(self, _populated_logs):
        result = load_all_interactions()
        df = result['data']
        assert df.index.tolist() == list(range(len(df)))
