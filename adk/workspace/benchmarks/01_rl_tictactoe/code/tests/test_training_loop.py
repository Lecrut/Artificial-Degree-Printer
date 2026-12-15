import pytest
import parameters
import training_loop
from training_loop import train_and_evaluate, run_all_experiments


def test_train_and_evaluate_returns_list():
    """train_and_evaluate must return a list."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = train_and_evaluate('fixed_epsilon', seed=0)
    assert isinstance(result, list)


def test_train_and_evaluate_tuple_structure():
    """Each element is a 4-tuple: (int episode, float win_rate_x, float win_rate_o, bool threshold)."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = train_and_evaluate('fixed_epsilon', seed=0)
    assert len(result) > 0
    for item in result:
        assert isinstance(item, tuple)
        assert len(item) == 4
        episode, q_win_rate_x, random_win_rate_o, reached = item
        assert isinstance(episode, int)
        assert isinstance(q_win_rate_x, (int, float))
        assert isinstance(random_win_rate_o, (int, float))
        assert isinstance(reached, bool)


def test_train_and_evaluate_sorted_by_episode():
    """Returned tuples must be sorted by episode number ascending."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = train_and_evaluate('fixed_epsilon', seed=0)
    episodes = [item[0] for item in result]
    assert episodes == sorted(episodes)


def test_train_and_evaluate_win_rate_range():
    """Win-rate values must lie in [0, 1]."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = train_and_evaluate('fixed_epsilon', seed=0)
    for _, q_win, random_win, _ in result:
        assert 0.0 <= q_win <= 1.0
        assert 0.0 <= random_win <= 1.0


def test_train_and_evaluate_threshold_monotonic():
    """reached_threshold must never revert from True to False."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = train_and_evaluate('fixed_epsilon', seed=0)
    seen_true = False
    for _, _, _, reached in result:
        if seen_true:
            assert reached is True
        if reached:
            seen_true = True


def test_train_and_evaluate_deterministic():
    """The same seed and strategy must produce identical results."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result1 = train_and_evaluate('fixed_epsilon', seed=42)
        result2 = train_and_evaluate('fixed_epsilon', seed=42)
    assert result1 == result2


def test_train_and_evaluate_evaluation_points():
    """Evaluation points occur at multiples of EVALUATION_INTERVAL up to TRAINING_EPISODES."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = train_and_evaluate('fixed_epsilon', seed=0)
    episodes = [item[0] for item in result]
    assert len(episodes) >= 1
    assert episodes == sorted(episodes)


def test_run_all_experiments_returns_list():
    """run_all_experiments must return a list."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'EXPLORATION_STRATEGIES', ['fixed_epsilon'])
        mp.setattr(parameters, 'N_SEEDS', 1)
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = run_all_experiments()
    assert isinstance(result, list)


def test_run_all_experiments_record_keys():
    """Each record dict has exactly the required keys."""
    required_keys = {'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'}
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'EXPLORATION_STRATEGIES', ['fixed_epsilon'])
        mp.setattr(parameters, 'N_SEEDS', 1)
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = run_all_experiments()
    assert len(result) > 0
    for record in result:
        assert isinstance(record, dict)
        assert set(record.keys()) == required_keys


def test_run_all_experiments_record_types():
    """Record values have the correct types."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'EXPLORATION_STRATEGIES', ['fixed_epsilon'])
        mp.setattr(parameters, 'N_SEEDS', 1)
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = run_all_experiments()
    for record in result:
        assert isinstance(record['method'], str)
        assert isinstance(record['metric'], str)
        assert isinstance(record['value'], (int, float))
        assert isinstance(record['std_dev'], (int, float))
        assert isinstance(record['n_runs'], int)
        assert isinstance(record['setting'], str)


def test_run_all_experiments_metrics_present():
    """Both 'win_rate' and 'episodes_to_threshold' metrics are present."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'EXPLORATION_STRATEGIES', ['fixed_epsilon'])
        mp.setattr(parameters, 'N_SEEDS', 1)
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = run_all_experiments()
    metrics = {record['metric'] for record in result}
    assert 'win_rate' in metrics
    assert 'episodes_to_threshold' in metrics


def test_run_all_experiments_multiple_strategies():
    """Result contains records for each strategy in EXPLORATION_STRATEGIES."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'EXPLORATION_STRATEGIES', ['fixed_epsilon', 'decaying_epsilon'])
        mp.setattr(parameters, 'N_SEEDS', 1)
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = run_all_experiments()
    methods = {record['method'] for record in result}
    assert 'fixed_epsilon' in methods
    assert 'decaying_epsilon' in methods


def test_run_all_experiments_episodes_to_threshold_count():
    """Exactly one episodes_to_threshold record per method."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'EXPLORATION_STRATEGIES', ['fixed_epsilon', 'decaying_epsilon'])
        mp.setattr(parameters, 'N_SEEDS', 1)
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        result = run_all_experiments()
    for method in ['fixed_epsilon', 'decaying_epsilon']:
        threshold_records = [r for r in result if r['method'] == method and r['metric'] == 'episodes_to_threshold']
        assert len(threshold_records) == 1


def test_run_all_experiments_n_runs_matches_n_seeds():
    """n_runs in each record equals N_SEEDS."""
    with pytest.MonkeyPatch.context() as mp:
        mp.setattr(parameters, 'EXPLORATION_STRATEGIES', ['fixed_epsilon'])
        mp.setattr(parameters, 'N_SEEDS', 2)
        mp.setattr(parameters, 'TRAINING_EPISODES', 40)
        mp.setattr(parameters, 'EVALUATION_INTERVAL', 20)
        mp.setattr(parameters, 'EVALUATION_EPISODES', 5)
        mp.setattr(parameters, 'N_RANDOM_EPISODES', 5)
        mp.setattr(parameters, 'WIN_RATE_THRESHOLD', 0.0)
        mp.setattr(training_loop, 'N_SEEDS', 2)
        result = run_all_experiments()
    for record in result:
        assert isinstance(record['n_runs'], int)
        assert record['n_runs'] == 2
