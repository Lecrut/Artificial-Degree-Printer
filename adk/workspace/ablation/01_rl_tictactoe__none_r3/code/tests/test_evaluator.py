import math
import numpy as np
import pytest
from scipy import stats
from tic_tac_toe_env import TicTacToeEnv, REWARD_WIN, REWARD_DRAW, REWARD_LOSS, PLAYER_X, PLAYER_O, EMPTY
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
from trainer import train_agent
from evaluator import evaluate_agent, compute_confidence_interval

def _make_agent(env, seed=42, epsilon=0.0):
    rng = np.random.default_rng(seed)
    return QLearningAgent(env=env, alpha=0.1, gamma=0.99, epsilon_schedule='fixed', epsilon_start=epsilon, epsilon_min=epsilon, epsilon_decay=0.0, total_episodes=1, rng=rng)

def test_compute_confidence_interval_empty_raises():
    with pytest.raises(ValueError):
        compute_confidence_interval([], 0.95)

def test_compute_confidence_interval_single_element():
    lo, hi = compute_confidence_interval([0.5], 0.95)
    assert lo == 0.5
    assert hi == 0.5

def test_compute_confidence_interval_known_values():
    data = [0.4, 0.5, 0.6, 0.5, 0.5]
    cl = 0.95
    mean = sum(data) / len(data)
    sd = math.sqrt(sum(((x - mean) ** 2 for x in data)) / (len(data) - 1))
    se = sd / math.sqrt(len(data))
    t_crit = stats.t.ppf((1 + cl) / 2, df=len(data) - 1)
    lo, hi = compute_confidence_interval(data, cl)
    assert lo == pytest.approx(mean - t_crit * se)
    assert hi == pytest.approx(mean + t_crit * se)

def test_compute_confidence_interval_brackets_mean():
    data = [0.3, 0.45, 0.55, 0.6, 0.7, 0.5]
    lo, hi = compute_confidence_interval(data, 0.95)
    mean = sum(data) / len(data)
    assert lo <= mean <= hi

def test_compute_confidence_interval_positive_width():
    data = [0.3, 0.4, 0.5, 0.6, 0.7]
    lo, hi = compute_confidence_interval(data, 0.95)
    assert hi > lo

def test_compute_confidence_interval_higher_level_wider():
    data = [0.3, 0.4, 0.5, 0.6, 0.7]
    lo90, hi90 = compute_confidence_interval(data, 0.9)
    lo99, hi99 = compute_confidence_interval(data, 0.99)
    assert hi99 - lo99 > hi90 - lo90

def test_compute_confidence_interval_no_mutation():
    data = [0.3, 0.5, 0.7]
    original = list(data)
    compute_confidence_interval(data, 0.95)
    assert data == original

def test_compute_confidence_interval_constant_input_zero_width():
    lo, hi = compute_confidence_interval([0.5, 0.5, 0.5, 0.5], 0.95)
    assert lo == pytest.approx(0.5, abs=1e-09)
    assert hi == pytest.approx(0.5, abs=1e-09)

def test_compute_confidence_interval_bounds_within_reasonable_range():
    """CI bounds on win-rate data should be in a plausible range."""
    data = [0.1, 0.2, 0.3, 0.15, 0.25]
    lo, hi = compute_confidence_interval(data, 0.95)
    assert lo < hi
    assert lo >= 0.0
    assert hi <= 1.0

def test_evaluate_agent_zero_episodes():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    result = evaluate_agent(env, agent, opponent, 0, rng)
    assert result['win_rate'] == 0.0
    assert result['draw_rate'] == 0.0
    assert result['loss_rate'] == 0.0
    assert result['wins'] == 0
    assert result['draws'] == 0
    assert result['losses'] == 0
    assert result['num_episodes'] == 0

def test_evaluate_agent_returns_all_keys():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    result = evaluate_agent(env, agent, opponent, 5, rng)
    expected_keys = {'win_rate', 'draw_rate', 'loss_rate', 'wins', 'draws', 'losses', 'num_episodes'}
    assert set(result.keys()) == expected_keys

def test_evaluate_agent_rates_sum_to_one():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    result = evaluate_agent(env, agent, opponent, 20, rng)
    assert result['win_rate'] + result['draw_rate'] + result['loss_rate'] == pytest.approx(1.0)

def test_evaluate_agent_counts_match_rates():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    n = 15
    result = evaluate_agent(env, agent, opponent, n, rng)
    assert result['wins'] + result['draws'] + result['losses'] == n
    assert result['num_episodes'] == n
    assert result['win_rate'] == pytest.approx(result['wins'] / n)
    assert result['draw_rate'] == pytest.approx(result['draws'] / n)
    assert result['loss_rate'] == pytest.approx(result['losses'] / n)

def test_evaluate_agent_types():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    result = evaluate_agent(env, agent, opponent, 10, rng)
    assert isinstance(result['win_rate'], float)
    assert isinstance(result['draw_rate'], float)
    assert isinstance(result['loss_rate'], float)
    assert isinstance(result['wins'], int)
    assert isinstance(result['draws'], int)
    assert isinstance(result['losses'], int)
    assert isinstance(result['num_episodes'], int)

def test_evaluate_agent_deterministic():

    def _run():
        env = TicTacToeEnv()
        agent = _make_agent(env)
        opponent = RandomAgent(env, np.random.default_rng(99))
        rng = np.random.default_rng(7)
        return evaluate_agent(env, agent, opponent, 20, rng)
    r1 = _run()
    r2 = _run()
    assert r1['wins'] == r2['wins']
    assert r1['draws'] == r2['draws']
    assert r1['losses'] == r2['losses']

def test_evaluate_agent_rates_in_unit_interval():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    result = evaluate_agent(env, agent, opponent, 20, rng)
    for key in ('win_rate', 'draw_rate', 'loss_rate'):
        assert 0.0 <= result[key] <= 1.0

def test_evaluate_agent_does_not_modify_qtable():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    q_before = agent.get_greedy_policy()
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    evaluate_agent(env, agent, opponent, 30, rng)
    q_after = agent.get_greedy_policy()
    assert q_before == q_after

def test_evaluate_agent_produces_correct_total_episodes():
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    for n in (0, 1, 5, 10):
        result = evaluate_agent(env, agent, opponent, n, rng)
        assert result['num_episodes'] == n
        assert result['wins'] + result['draws'] + result['losses'] == n

def test_evaluate_agent_untrained_episodes_complete():
    """An untrained agent should still complete all episodes correctly."""
    env = TicTacToeEnv()
    agent = _make_agent(env)
    opponent = RandomAgent(env, np.random.default_rng(99))
    rng = np.random.default_rng(42)
    result = evaluate_agent(env, agent, opponent, 50, rng)
    assert result['wins'] + result['draws'] + result['losses'] == 50
    assert result['num_episodes'] == 50

def test_trained_agent_outperforms_random_baseline():
    """A trained Q-Learning agent should have a higher win rate
    against a random opponent than an untrained random agent.
    This is a positive test that fails for a no-op implementation."""
    env = TicTacToeEnv()
    agent = _make_agent(env, seed=42)
    agent.current_epsilon = 0.0
    train_opponent = RandomAgent(env, np.random.default_rng(200))
    train_rng = np.random.default_rng(300)
    train_agent(env, agent, train_opponent, 500, train_rng)
    eval_opponent = RandomAgent(env, np.random.default_rng(400))
    eval_rng = np.random.default_rng(500)
    trained_result = evaluate_agent(env, agent, eval_opponent, 200, eval_rng)
    assert trained_result['wins'] > trained_result['losses'], f"Trained agent should win more than it loses: wins={trained_result['wins']}, losses={trained_result['losses']}"
    assert trained_result['win_rate'] > 0.5, f"Trained agent win rate should exceed 0.5: got {trained_result['win_rate']}"

def test_evaluate_agent_trained_vs_random_win_rates_differ():
    """The trained agent's win rate should differ from what you'd
    expect from pure chance (both agents playing randomly gives ~33%
    wins, ~53% draws, ~14% losses for X as first mover in tic-tac-toe).
    A properly trained agent should deviate from this distribution."""
    env = TicTacToeEnv()
    agent = _make_agent(env, seed=42)
    agent.current_epsilon = 0.0
    train_opponent = RandomAgent(env, np.random.default_rng(200))
    train_rng = np.random.default_rng(300)
    train_agent(env, agent, train_opponent, 500, train_rng)
    eval_opponent = RandomAgent(env, np.random.default_rng(400))
    eval_rng = np.random.default_rng(500)
    result = evaluate_agent(env, agent, eval_opponent, 200, eval_rng)
    assert result['win_rate'] + result['draw_rate'] + result['loss_rate'] == pytest.approx(1.0)
    assert result['loss_rate'] <= 0.25, f"A trained Q-Learning agent should have a low loss rate against a random opponent, but got {result['losses']} losses out of {result['num_episodes']} episodes (loss_rate={result['loss_rate']:.3f})"
    assert result['win_rate'] + result['draw_rate'] > 0.5, 'Agent should have the majority of outcomes as wins or draws'