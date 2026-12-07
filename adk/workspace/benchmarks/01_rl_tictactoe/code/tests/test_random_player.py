import pytest
from tictactoe.random_player import RandomPlayer


class MockGame:
    def __init__(self, valid_actions):
        self.valid_actions = valid_actions

    def get_valid_actions(self):
        return self.valid_actions


def test_get_action_returns_valid_action():
    """Test that get_action returns an action from the valid actions list."""
    game = MockGame(valid_actions=[0, 1, 2])
    player = RandomPlayer(seed=42)
    
    for _ in range(10):
        action = player.get_action(game)
        assert action in [0, 1, 2]


def test_get_action_random_distribution():
    """Test that over many samples, actions are distributed among all valid options."""
    valid_actions = [0, 1, 2]
    game = MockGame(valid_actions=valid_actions)
    player = RandomPlayer(seed=42)
    
    actions = [player.get_action(game) for _ in range(300)]
    
    # Check that each action appears at least a few times
    for act in valid_actions:
        assert act in actions, f"Action {act} was never sampled"


def test_get_action_single_action():
    """Test that when only one action is valid, it is always returned."""
    game = MockGame(valid_actions=[5])
    player = RandomPlayer(seed=42)
    
    for _ in range(5):
        action = player.get_action(game)
        assert action == 5


def test_get_action_no_valid_actions_raises():
    """Test that an exception is raised when no valid actions are available."""
    game = MockGame(valid_actions=[])
    player = RandomPlayer(seed=42)
    
    with pytest.raises(Exception):
        player.get_action(game)


def test_seed_determinism():
    """Test that the same seed produces the same sequence of actions."""
    valid_actions = [0, 1, 2, 3]
    game = MockGame(valid_actions=valid_actions)
    
    player1 = RandomPlayer(seed=123)
    player2 = RandomPlayer(seed=123)
    
    actions1 = [player1.get_action(game) for _ in range(20)]
    actions2 = [player2.get_action(game) for _ in range(20)]
    
    assert actions1 == actions2


def test_seed_attribute_stored():
    """Test that the seed attribute is stored on the instance."""
    player = RandomPlayer(seed=42)
    assert player.seed == 42
