import random
from random_agent import RandomAgent
import pytest


def test_select_action_empty_list():
    """Test if select_action returns -1 for an empty list of valid actions."""
    agent = RandomAgent(seed=0)
    action = agent.select_action([])
    assert action == -1


def test_select_action_single_element():
    """Test if select_action returns the only element in a single-element list."""
    agent = RandomAgent(seed=0)
    action = agent.select_action([42])
    assert action == 42


def test_select_action_range():
    """Test if select_action returns a value from the valid_actions list."""
    agent = RandomAgent(seed=42)
    valid_actions = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    
    # Run multiple times to ensure it picks from the set
    for _ in range(100):
        action = agent.select_action(valid_actions)
        assert action in valid_actions


def test_select_action_deterministic_with_seed():
    """Test that two agents with the same seed produce the same sequence of actions."""
    agent1 = RandomAgent(seed=123)
    agent2 = RandomAgent(seed=123)
    
    valid_actions = [0, 1, 2, 3, 4]
    
    action1_seq = [agent1.select_action(valid_actions) for _ in range(10)]
    action2_seq = [agent2.select_action(valid_actions) for _ in range(10)]
    
    assert action1_seq == action2_seq


def test_select_action_different_seeds_differ():
    """Test that agents with different seeds are likely to produce different sequences."""
    agent1 = RandomAgent(seed=1)
    agent2 = RandomAgent(seed=2)
    
    valid_actions = list(range(100))
    
    # Generate a sequence of length 10. It's highly unlikely they are identical.
    action1_seq = [agent1.select_action(valid_actions) for _ in range(10)]
    action2_seq = [agent2.select_action(valid_actions) for _ in range(10)]
    
    # While theoretically possible, in practice they should differ.
    # To be robust, we just check they are lists of ints. A stronger test would require
    # checking the distribution, but simple inequality is a good sanity check for randomness.
    assert action1_seq != action2_seq


def test_rng_attribute_exists():
    """Test that the agent has an rng attribute of type random.Random."""
    agent = RandomAgent(seed=0)
    assert hasattr(agent, "rng")
    assert isinstance(agent.rng, random.Random)


def test_rng_is_seeded():
    """Test that the rng can be seeded and behaves accordingly."""
    agent = RandomAgent(seed=999)
    # We can't access the internal state easily without implementation details,
    # but we can verify the rng is an instance and works.
    val = agent.rng.randint(0, 10)
    assert 0 <= val <= 10


def test_select_action_with_large_list():
    """Test select_action with a larger list to ensure no off-by-one or index errors."""
    agent = RandomAgent(seed=0)
    valid_actions = list(range(1000))
    action = agent.select_action(valid_actions)
    assert action in valid_actions
