import pytest
import numpy as np
from random_agent import RandomAgent


def test_select_action_raises_on_empty_list():
    """Passing an empty list must raise ValueError."""
    agent = RandomAgent()
    rng = np.random.default_rng(42)
    with pytest.raises(ValueError):
        agent.select_action([], rng)


def test_select_action_returns_element_from_legal_actions():
    """The returned value must be one of the provided legal actions."""
    agent = RandomAgent()
    rng = np.random.default_rng(0)
    legal = [0, 2, 4, 6, 8]
    action = agent.select_action(legal, rng)
    assert action in legal


def test_select_action_returns_int():
    """The returned action must be an int."""
    agent = RandomAgent()
    rng = np.random.default_rng(1)
    action = agent.select_action([0, 1, 2, 3, 4, 5, 6, 7, 8], rng)
    assert isinstance(action, int)


def test_select_action_reproducible_with_same_seed():
    """Two calls with the same rng state and same legal_actions return the same action."""
    agent = RandomAgent()
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]

    rng1 = np.random.default_rng(123)
    rng2 = np.random.default_rng(123)

    action1 = agent.select_action(legal, rng1)
    action2 = agent.select_action(legal, rng2)
    assert action1 == action2


def test_select_action_single_element():
    """With a single legal action, the agent must return that action."""
    agent = RandomAgent()
    rng = np.random.default_rng(7)
    action = agent.select_action([5], rng)
    assert action == 5


def test_select_action_covers_all_options_over_many_calls():
    """Over many calls with all 9 actions legal, the agent should produce all different actions (uniform distribution)."""
    agent = RandomAgent()
    rng = np.random.default_rng(99)
    legal = list(range(9))
    selected = set()
    for _ in range(200):
        selected.add(agent.select_action(legal, rng))
    assert len(selected) == 9


def test_select_action_no_internal_state():
    """Calling select_action does not change the agent's behaviour for the same rng state."""
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]

    # First agent: call select_action many times, then reset rng
    rng_a = np.random.default_rng(55)
    agent = RandomAgent()
    # Exhaust some calls
    for _ in range(50):
        agent.select_action(legal, rng_a)

    # Second agent: fresh instance, fresh rng with same seed
    rng_b = np.random.default_rng(55)
    agent2 = RandomAgent()

    # Reset both rngs to the same state by re-creating
    rng_a_reset = np.random.default_rng(55)

    action1 = agent.select_action(legal, rng_a_reset)
    action2 = agent2.select_action(legal, rng_b)
    assert action1 == action2
