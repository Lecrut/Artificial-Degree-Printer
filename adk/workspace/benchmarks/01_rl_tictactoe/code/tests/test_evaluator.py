import numpy as np
from evaluator import evaluate_agent
from q_learning_agent import QLearningAgent


def _make_agent() -> QLearningAgent:
    """Create a QLearningAgent initialized with standard parameters."""
    return QLearningAgent(
        n_states=3**9,
        n_actions=9,
        alpha=0.1,
        gamma=0.9,
        epsilon=0.1
    )


def test_evaluate_agent_returns_correct_keys() -> None:
    """Test that evaluate_agent returns a dict with the expected keys."""
    agent = _make_agent()
    result = evaluate_agent(agent, episodes=5, seed=42)
    assert isinstance(result, dict)
    assert 'win_rate' in result
    assert 'avg_moves' in result
    assert 'q_value_norm' in result


def test_evaluate_agent_win_rate_range() -> None:
    """Test that win_rate is within [0.0, 1.0]."""
    agent = _make_agent()
    result = evaluate_agent(agent, episodes=10, seed=123)
    assert 0.0 <= result['win_rate'] <= 1.0


def test_evaluate_agent_avg_moves_range() -> None:
    """Test that avg_moves is within [1, 9]."""
    agent = _make_agent()
    result = evaluate_agent(agent, episodes=10, seed=456)
    assert 1 <= result['avg_moves'] <= 9


def test_evaluate_agent_q_value_norm_positive() -> None:
    """Test that q_value_norm is a positive float."""
    agent = _make_agent()
    result = evaluate_agent(agent, episodes=5, seed=789)
    assert isinstance(result['q_value_norm'], float)
    assert result['q_value_norm'] >= 0.0


def test_evaluate_agent_deterministic_with_same_seed() -> None:
    """Test that two calls with the same seed return identical results."""
    agent = _make_agent()
    result1 = evaluate_agent(agent, episodes=10, seed=42)
    result2 = evaluate_agent(agent, episodes=10, seed=42)
    assert result1['win_rate'] == result2['win_rate']
    assert result1['avg_moves'] == result2['avg_moves']
    assert result1['q_value_norm'] == result2['q_value_norm']


def test_evaluate_agent_different_seeds_may_differ() -> None:
    """Test that different seeds may produce different results (non-determinism check)."""
    agent = _make_agent()
    result1 = evaluate_agent(agent, episodes=50, seed=1)
    result2 = evaluate_agent(agent, episodes=50, seed=2)
    # With enough episodes and a non-perfect agent, results should likely differ
    # This test just ensures the function doesn't crash with different seeds
    assert 'win_rate' in result1
    assert 'win_rate' in result2


def test_evaluate_agent_handles_zero_epsilons() -> None:
    """Test that evaluate_agent works with an agent set to pure exploitation."""
    agent = QLearningAgent(
        n_states=3**9,
        n_actions=9,
        alpha=0.1,
        gamma=0.9,
        epsilon=0.0
    )
    # Initialize q_table with some values to test non-trivial behavior
    agent.q_table = np.ones((3**9, 9)) * 0.5
    result = evaluate_agent(agent, episodes=10, seed=42)
    assert isinstance(result, dict)
    assert 'win_rate' in result
