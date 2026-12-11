"""Unit tests for the RandomAgent class."""
import random

import pytest

from random_agent import RandomAgent


def test_rng_is_random_instance():
    """The rng attribute should be an instance of random.Random."""
    agent = RandomAgent(seed=42)
    assert isinstance(agent.rng, random.Random)


def test_determinism_same_seed_same_sequence():
    """Two agents with the same seed must produce the same sequence of actions."""
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    a1 = RandomAgent(seed=7)
    a2 = RandomAgent(seed=7)
    seq1 = [a1.select_action(legal) for _ in range(30)]
    seq2 = [a2.select_action(legal) for _ in range(30)]
    assert seq1 == seq2


def test_different_seeds_diverge():
    """Two agents with different seeds should produce different action sequences (positive test)."""
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    a1 = RandomAgent(seed=1)
    a2 = RandomAgent(seed=2)
    seq1 = [a1.select_action(legal) for _ in range(50)]
    seq2 = [a2.select_action(legal) for _ in range(50)]
    assert seq1 != seq2


def test_returns_element_of_legal_actions():
    """Every returned action must be one of the legal actions."""
    agent = RandomAgent(seed=99)
    legal = [0, 2, 4, 7]
    for _ in range(100):
        action = agent.select_action(legal)
        assert action in legal


def test_single_legal_action_always_returned():
    """When there is only one legal action, it must always be returned."""
    agent = RandomAgent(seed=0)
    for _ in range(20):
        assert agent.select_action([5]) == 5


def test_raises_index_error_on_empty_list():
    """An empty legal_actions list must raise IndexError."""
    agent = RandomAgent(seed=0)
    with pytest.raises(IndexError):
        agent.select_action([])


def test_all_legal_actions_eventually_selected():
    """Over many draws every legal action should be selected at least once."""
    agent = RandomAgent(seed=3)
    legal = list(range(9))
    selected = set()
    for _ in range(500):
        selected.add(agent.select_action(legal))
    assert selected == set(legal)


def test_returns_integer():
    """The returned action must be an integer."""
    agent = RandomAgent(seed=42)
    action = agent.select_action([0, 1, 2, 3, 4, 5, 6, 7, 8])
    assert isinstance(action, int)


def test_state_advances_between_calls():
    """The internal RNG state must advance between calls, producing variety."""
    agent = RandomAgent(seed=0)
    legal = list(range(9))
    first = agent.select_action(legal)
    second = agent.select_action(legal)
    # Over a short sequence, not all results should be identical
    results = [first] + [agent.select_action(legal) for _ in range(19)]
    assert len(set(results)) > 1
