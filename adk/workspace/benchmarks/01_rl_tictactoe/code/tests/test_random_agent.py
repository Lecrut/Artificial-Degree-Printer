import numpy as np
import pytest
from random_agent import RandomAgent

def test_init_creates_agent() -> None:
    """RandomAgent can be instantiated with a seed."""
    agent = RandomAgent(seed=42)
    assert agent is not None

def test_init_default_seed() -> None:
    """RandomAgent can be instantiated without providing a seed (default)."""
    agent = RandomAgent()
    assert agent is not None

def test_deterministic_actions_same_seed() -> None:
    """Two agents with the same seed and same observations produce identical action sequences."""
    obs = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]])
    agent1 = RandomAgent(seed=123)
    agent2 = RandomAgent(seed=123)
    actions1 = [agent1.select_action(obs) for _ in range(20)]
    actions2 = [agent2.select_action(obs) for _ in range(20)]
    assert actions1 == actions2

def test_different_seeds_differ() -> None:
    """Two agents with different seeds produce different action sequences (over many calls)."""
    obs = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]])
    agent1 = RandomAgent(seed=1)
    agent2 = RandomAgent(seed=2)
    actions1 = [agent1.select_action(obs) for _ in range(50)]
    actions2 = [agent2.select_action(obs) for _ in range(50)]
    assert actions1 != actions2

def test_select_action_returns_valid_int() -> None:
    """select_action returns an integer in [0, 9)."""
    agent = RandomAgent(seed=0)
    obs = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]])
    for _ in range(30):
        action = agent.select_action(obs)
        assert isinstance(action, int)
        assert 0 <= action < 9

def test_select_action_chooses_empty_cell() -> None:
    """select_action only returns indices of empty cells (value 0)."""
    agent = RandomAgent(seed=7)
    obs = np.array([[1, -1, 0], [-1, 0, 1], [0, 1, 0]])
    expected_legal = {2, 4, 6, 8}
    for _ in range(50):
        action = agent.select_action(obs)
        assert action in expected_legal

def test_select_action_single_legal_move() -> None:
    """When only one cell is empty, select_action returns that cell index."""
    agent = RandomAgent(seed=99)
    obs = np.array([[1, -1, 1], [-1, 0, -1], [1, -1, 1]])
    for _ in range(20):
        action = agent.select_action(obs)
        assert action == 4

def test_select_action_raises_runtime_error_when_full() -> None:
    """select_action raises RuntimeError when all cells are occupied."""
    agent = RandomAgent(seed=0)
    obs = np.array([[1, -1, 1], [-1, 1, -1], [1, -1, 1]])
    with pytest.raises(RuntimeError):
        agent.select_action(obs)

def test_select_action_does_not_modify_observation() -> None:
    """Calling select_action does not modify the observation array."""
    agent = RandomAgent(seed=42)
    obs = np.array([0, 0, 0, 0, 0, 0, 1, -1, 0])
    obs_copy = obs.copy()
    expected_legal = {0, 1, 2, 3, 4, 5, 8}
    for _ in range(50):
        action = agent.select_action(obs)
        assert action in expected_legal, f'Action {action} outside expected legal set {expected_legal}; observation was likely mutated by select_action'
    assert np.array_equal(obs, obs_copy), 'select_action modified the observation array'

def test_select_action_covers_all_legal_moves() -> None:
    """Over many calls, the agent selects all available legal moves (uniformity)."""
    agent = RandomAgent(seed=55)
    obs = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]])
    all_moves = set(range(9))
    seen = set()
    for _ in range(200):
        action = agent.select_action(obs)
        seen.add(action)
    assert seen == all_moves

def test_reset_restores_deterministic_sequence() -> None:
    """After reset, the agent produces the same actions as a fresh instance with that seed."""
    obs = np.array([[0, 0, 0], [0, 0, 0], [0, 0, 0]])
    target_seed = 77
    reference_agent = RandomAgent(seed=target_seed)
    reference_actions = [reference_agent.select_action(obs) for _ in range(15)]
    agent = RandomAgent(seed=999)
    _ = [agent.select_action(obs) for _ in range(5)]
    agent.reset(target_seed)
    post_reset_actions = [agent.select_action(obs) for _ in range(15)]
    assert post_reset_actions == reference_actions

def test_select_action_partial_board_respects_legal_moves() -> None:
    """Agent only picks from empty cells on partially filled boards."""
    agent = RandomAgent(seed=13)
    obs = np.array([[0, 0, 1], [0, 0, 0], [-1, 0, 0]])
    expected_legal = {0, 1, 3, 4, 5, 7, 8}
    for _ in range(100):
        action = agent.select_action(obs)
        assert action in expected_legal
