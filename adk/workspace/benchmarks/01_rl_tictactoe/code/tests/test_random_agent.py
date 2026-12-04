import pytest
from src.random_agent import RandomAgent


def test_initialization_with_seed():
    """Tests that RandomAgent is initialized correctly with a seed and has an rng attribute."""
    seed = 42
    agent = RandomAgent(seed=seed)
    assert hasattr(agent, 'rng')


def test_initialization_default():
    """Tests that RandomAgent can be initialized with default arguments."""
    agent = RandomAgent()
    assert hasattr(agent, 'rng')


def test_choose_action_returns_int():
    """Tests that choose_action returns an integer."""
    agent = RandomAgent(seed=42)
    state = "XXXOO     "
    action = agent.choose_action(state)
    assert isinstance(action, int)


def test_choose_action_valid_move_empty_board():
    """Tests that on an empty board, the action is a valid free cell (0-8)."""
    agent = RandomAgent(seed=42)
    state = "         "
    valid_cells = set(range(9))
    action = agent.choose_action(state)
    assert action in valid_cells


def test_choose_action_valid_move_partial_board():
    """Tests that on a board with some moves played, the action is a valid free cell."""
    agent = RandomAgent(seed=42)
    state = "XXOO     "
    # Free cells are indices 4, 5, 6, 7, 8
    free_set = {4, 5, 6, 7, 8}
    for _ in range(10):
        action = agent.choose_action(state)
        assert action in free_set


def test_choose_action_full_board_returns_minus_one():
    """Tests that choose_action returns -1 when the board is full."""
    agent = RandomAgent(seed=42)
    state = "XXXOOOOXX"
    action = agent.choose_action(state)
    assert action == -1


def test_choose_action_deterministic_with_seed():
    """Tests that the same seed produces the same sequence of actions."""
    state = "XOXO     "
    # Free cells: 4, 5, 6, 7, 8
    
    agent1 = RandomAgent(seed=123)
    agent2 = RandomAgent(seed=123)
    
    actions1 = [agent1.choose_action(state) for _ in range(5)]
    actions2 = [agent2.choose_action(state) for _ in range(5)]
    
    assert actions1 == actions2


def test_choose_action_different_seeds():
    """Tests that different seeds are likely to produce different sequences."""
    state = "         "
    
    agent1 = RandomAgent(seed=1)
    agent2 = RandomAgent(seed=2)
    
    actions1 = [agent1.choose_action(state) for _ in range(10)]
    actions2 = [agent2.choose_action(state) for _ in range(10)]
    
    # It's theoretically possible for them to be the same, but very unlikely with different seeds
    # So we check that they are not identical sequences
    assert actions1 != actions2
