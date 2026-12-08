import pytest
from baseline import RandomPolicy
from config import SEEDS


def test_default_seed_behavior() -> None:
    """Test that the default seed results in a deterministic sequence."""
    # Create two policies with default seeds
    policy1 = RandomPolicy()
    policy2 = RandomPolicy()
    
    valid_moves = list(range(9))
    actions1 = [policy1.get_action(valid_moves) for _ in range(5)]
    actions2 = [policy2.get_action(valid_moves) for _ in range(5)]
    
    assert actions1 == actions2


def test_custom_seed_reproducibility() -> None:
    """Test that two policies with the same custom seed produce the same sequence."""
    seed = 12345
    policy1 = RandomPolicy(seed=seed)
    policy2 = RandomPolicy(seed=seed)
    
    valid_moves = list(range(9))
    actions1 = [policy1.get_action(valid_moves) for _ in range(10)]
    actions2 = [policy2.get_action(valid_moves) for _ in range(10)]
    
    assert actions1 == actions2


def test_get_action_returns_valid_move() -> None:
    """Test that get_action returns an element from the valid_moves list."""
    policy = RandomPolicy(seed=SEEDS[0])
    valid_moves = [1, 3, 5, 7]
    
    for _ in range(10):
        action = policy.get_action(valid_moves)
        assert action in valid_moves
        assert isinstance(action, int)


def test_get_action_single_move() -> None:
    """Test that get_action always returns the only valid move when list has one element."""
    policy = RandomPolicy(seed=SEEDS[0])
    valid_moves = [4]
    
    for _ in range(10):
        action = policy.get_action(valid_moves)
        assert action == 4


def test_get_action_empty_moves() -> None:
    """Test that get_action returns -1 when valid_moves is empty."""
    policy = RandomPolicy(seed=SEEDS[0])
    action = policy.get_action([])
    assert action == -1


def test_different_seeds_different_sequences() -> None:
    """Test that policies with different seeds produce different sequences."""
    policy1 = RandomPolicy(seed=1)
    policy2 = RandomPolicy(seed=2)
    
    valid_moves = list(range(9))
    actions1 = [policy1.get_action(valid_moves) for _ in range(20)]
    actions2 = [policy2.get_action(valid_moves) for _ in range(20)]
    
    # It is extremely unlikely that all 20 actions are identical with different seeds
    assert actions1 != actions2


def test_action_distribution() -> None:
    """Test that over many steps, all valid moves are eventually chosen."""
    policy = RandomPolicy(seed=SEEDS[0])
    valid_moves = [0, 1, 2]
    
    chosen_moves = set()
    for _ in range(100):
        action = policy.get_action(valid_moves)
        chosen_moves.add(action)
    
    # With 100 steps and 3 choices, it's highly probable all are chosen
    assert chosen_moves == set(valid_moves)
