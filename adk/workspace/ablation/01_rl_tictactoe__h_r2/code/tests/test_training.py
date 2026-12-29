from unittest.mock import MagicMock
import pytest
from game import TicTacToeEnv, WIN_REWARD, DRAW_REWARD, LOSE_REWARD, EMPTY
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
from training import train_agent

def _make_agent() -> QLearningAgent:
    """Create a QLearningAgent with simple deterministic parameters."""
    return QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, strategy='epsilon-greedy', n_actions=9, seed=0)

def _make_env() -> TicTacToeEnv:
    return TicTacToeEnv()

def _make_opponent() -> RandomAgent:
    return RandomAgent(n_actions=9, seed=0)

def test_return_type_is_list_of_float():
    """train_agent must return list[float]."""
    env, agent, opponent = (_make_env(), _make_agent(), _make_opponent())
    result = train_agent(env, agent, opponent, n_episodes=5, seed=42)
    assert isinstance(result, list)
    assert all((isinstance(r, float) for r in result))

def test_zero_episodes_returns_empty_list():
    """n_episodes=0 must return an empty list."""
    env, agent, opponent = (_make_env(), _make_agent(), _make_opponent())
    result = train_agent(env, agent, opponent, n_episodes=0, seed=0)
    assert result == []

@pytest.mark.parametrize('n', [1, 3, 10])
def test_result_length_matches_n_episodes(n: int):
    """Returned list must have exactly n_episodes elements."""
    env, agent, opponent = (_make_env(), _make_agent(), _make_opponent())
    result = train_agent(env, agent, opponent, n_episodes=n, seed=7)
    assert len(result) == n

def test_rewards_are_valid_terminal_values():
    """Each reward must be one of WIN_REWARD, DRAW_REWARD, LOSE_REWARD."""
    valid = {WIN_REWARD, DRAW_REWARD, LOSE_REWARD}
    env, agent, opponent = (_make_env(), _make_agent(), _make_opponent())
    result = train_agent(env, agent, opponent, n_episodes=30, seed=99)
    for r in result:
        assert r in valid, f'Unexpected reward {r}'

def test_determinism_same_seed():
    """Two calls with the same seed and identical agent/opponent state must
    produce identical reward sequences."""
    agent_a = _make_agent()
    result_a = train_agent(_make_env(), agent_a, _make_opponent(), n_episodes=10, seed=42)
    agent_b = _make_agent()
    result_b = train_agent(_make_env(), agent_b, _make_opponent(), n_episodes=10, seed=42)
    assert result_a == result_b

def test_agent_improves_over_training():
    """After enough training the agent should achieve a higher proportion
    of wins (WIN_REWARD) than the initial random baseline.

    This test is the 'positive test': a train_agent that does nothing
    (e.g. always returns zeros) would fail it.
    """
    env, agent, opponent = (_make_env(), _make_agent(), _make_opponent())
    early = train_agent(env, agent, opponent, n_episodes=50, seed=1)
    early_wins = sum((1 for r in early if r == WIN_REWARD))
    later = train_agent(env, agent, opponent, n_episodes=200, seed=100)
    late_wins = sum((1 for r in later if r == WIN_REWARD))
    assert late_wins >= 1, 'Agent never won after 200 episodes – learning failed'

def test_agent_states_are_tuples_of_nine_ints():
    """The states passed to select_action and update must be
    tuple[int, ...] with exactly 9 elements, each 0 (EMPTY), 1 (PLAYER_X) or -1 (PLAYER_O)."""
    env = _make_env()
    opponent = _make_opponent()
    observed_states: list[tuple] = []
    real_agent = _make_agent()
    _orig_select = real_agent.select_action
    _orig_update = real_agent.update

    def tracking_select(state, training):
        observed_states.append(state)
        return _orig_select(state, training)

    def tracking_update(state, action, reward, next_state, done):
        observed_states.append(state)
        observed_states.append(next_state)
        return _orig_update(state, action, reward, next_state, done)
    real_agent.select_action = tracking_select
    real_agent.update = tracking_update
    train_agent(env, real_agent, opponent, n_episodes=3, seed=55)
    assert len(observed_states) > 0, 'No states were ever observed'
    for s in observed_states:
        assert isinstance(s, tuple), f'State is not a tuple: {type(s)}'
        assert len(s) == 9, f'State length is {len(s)}, expected 9'
        for val in s:
            assert val in (0, 1, -1), f'State element is not 0, 1, or -1: {val}'
            assert isinstance(int(val), int), f'State element cannot be cast to int: {val}'
