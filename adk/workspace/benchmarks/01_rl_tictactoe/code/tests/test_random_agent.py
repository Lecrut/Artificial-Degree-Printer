import numpy as np
import pytest
from collections import Counter
from random_agent import RandomAgent, evaluate_random_as_agent
from tic_tac_toe import TicTacToeEnv, EMPTY, PLAYER_X, PLAYER_O

def test_init_same_seed_same_actions():
    """Two instances with the same seed produce the same sequence of random moves."""
    obs = (EMPTY,) * 9
    agent1 = RandomAgent(seed=42)
    agent2 = RandomAgent(seed=42)
    actions1 = [agent1.select_action(obs, PLAYER_X) for _ in range(10)]
    actions2 = [agent2.select_action(obs, PLAYER_X) for _ in range(10)]
    assert actions1 == actions2

def test_init_different_seed_different_actions():
    """Two instances with different seeds produce different sequences."""
    obs = (EMPTY,) * 9
    agent1 = RandomAgent(seed=1)
    agent2 = RandomAgent(seed=2)
    actions1 = [agent1.select_action(obs, PLAYER_X) for _ in range(20)]
    actions2 = [agent2.select_action(obs, PLAYER_X) for _ in range(20)]
    assert actions1 != actions2

def test_select_action_returns_legal_move():
    """select_action returns an index of an empty cell."""
    agent = RandomAgent(seed=7)
    obs = (PLAYER_X, EMPTY, PLAYER_O, EMPTY, EMPTY, EMPTY, PLAYER_X, EMPTY, EMPTY)
    legal = [i for i, v in enumerate(obs) if v == EMPTY]
    for _ in range(50):
        action = agent.select_action(obs, PLAYER_X)
        assert isinstance(action, int)
        assert action in legal

def test_select_action_respects_nonempty_cells():
    """select_action never returns a cell occupied by a player."""
    agent = RandomAgent(seed=123)
    obs = (PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X, EMPTY, PLAYER_O, PLAYER_X, EMPTY)
    occupied = [i for i, v in enumerate(obs) if v != EMPTY]
    for _ in range(100):
        action = agent.select_action(obs, PLAYER_O)
        assert action not in occupied

def test_select_action_raises_on_full_board():
    """select_action raises ValueError when the board has no legal moves."""
    agent = RandomAgent(seed=0)
    full_board = (PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_O, PLAYER_X, PLAYER_X)
    with pytest.raises(ValueError):
        agent.select_action(full_board, PLAYER_X)

def test_select_action_consumes_rng_sequentially():
    """Repeated calls on the same agent may return different actions (not stuck)."""
    agent = RandomAgent(seed=99)
    obs = (EMPTY,) * 9
    actions = set()
    for _ in range(200):
        actions.add(agent.select_action(obs, PLAYER_X))
    assert len(actions) > 1

def test_select_action_uniform_distribution():
    """Over many draws, each legal move is selected with roughly equal frequency."""
    agent = RandomAgent(seed=55)
    obs = (PLAYER_X, EMPTY, PLAYER_O, EMPTY, EMPTY, EMPTY, PLAYER_O, EMPTY, PLAYER_X)
    legal = [i for i, v in enumerate(obs) if v == EMPTY]
    n_draws = 4000
    counts = Counter()
    for _ in range(n_draws):
        counts[agent.select_action(obs, PLAYER_X)] += 1
    for idx in legal:
        assert idx in counts, f'Legal move {idx} was never selected'
    expected = n_draws / len(legal)
    for idx in legal:
        assert abs(counts[idx] - expected) < 0.25 * expected, f'Move {idx} frequency deviates from uniform'

def test_evaluate_deterministic_same_seed():
    """Two calls with the same seed produce identical results."""
    env = TicTacToeEnv()
    agent_x = RandomAgent(seed=10)
    agent_o = RandomAgent(seed=20)

    def x_select(obs, player):
        return agent_x.select_action(obs, player)

    def o_select(obs, player):
        return agent_o.select_action(obs, player)
    r1 = evaluate_random_as_agent(env, x_select, o_select, 20, seed=100)
    agent_x2 = RandomAgent(seed=10)
    agent_o2 = RandomAgent(seed=20)

    def x_select2(obs, player):
        return agent_x2.select_action(obs, player)

    def o_select2(obs, player):
        return agent_o2.select_action(obs, player)
    r2 = evaluate_random_as_agent(env, x_select2, o_select2, 20, seed=100)
    assert r1 == r2

def test_evaluate_rates_sum_to_one():
    """Win rates and draw rate sum to 1.0."""
    env = TicTacToeEnv()
    rng = np.random.default_rng(42)
    agent_x = RandomAgent(seed=3)
    agent_o = RandomAgent(seed=4)

    def x_select(obs, player):
        return agent_x.select_action(obs, player)

    def o_select(obs, player):
        return agent_o.select_action(obs, player)
    win_x, win_o, draw = evaluate_random_as_agent(env, x_select, o_select, 50, seed=200)
    assert isinstance(win_x, float)
    assert isinstance(win_o, float)
    assert isinstance(draw, float)
    assert 0.0 <= win_x <= 1.0
    assert 0.0 <= win_o <= 1.0
    assert 0.0 <= draw <= 1.0
    assert abs(win_x + win_o + draw - 1.0) < 1e-09

def test_evaluate_zero_episodes():
    """n_episodes=0 returns (0.0, 0.0, 0.0)."""
    env = TicTacToeEnv()
    rng = np.random.default_rng(0)
    agent = RandomAgent(seed=0)

    def x_select(obs, player):
        return agent.select_action(obs, player)
    result = evaluate_random_as_agent(env, x_select, x_select, 0, seed=5)
    assert result == (0.0, 0.0, 0.0)

def test_evaluate_rates_are_valid_probabilities():
    """All rates are in [0, 1] and sum to 1.0 for various episode counts."""
    env = TicTacToeEnv()
    rng = np.random.default_rng(123)
    agent_x = RandomAgent(seed=11)
    agent_o = RandomAgent(seed=22)

    def x_select(obs, player):
        return agent_x.select_action(obs, player)

    def o_select(obs, player):
        return agent_o.select_action(obs, player)
    for n in [1, 5, 10, 30]:
        win_x, win_o, draw = evaluate_random_as_agent(env, x_select, o_select, n, seed=n)
        assert 0.0 <= win_x <= 1.0
        assert 0.0 <= win_o <= 1.0
        assert 0.0 <= draw <= 1.0
        assert abs(win_x + win_o + draw - 1.0) < 1e-09
