import pytest
import numpy as np
from collections import Counter
from random import Random
from random_agent import RandomAgent


def test_rng_is_random_instance():
    agent = RandomAgent(seed=42)
    assert isinstance(agent.rng, Random)


def test_deterministic_action_sequence():
    agent1 = RandomAgent(seed=123)
    agent2 = RandomAgent(seed=123)
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    actions1 = [agent1.select_action(legal) for _ in range(50)]
    actions2 = [agent2.select_action(legal) for _ in range(50)]
    assert actions1 == actions2


def test_different_seeds_differ():
    agent1 = RandomAgent(seed=1)
    agent2 = RandomAgent(seed=2)
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    actions1 = [agent1.select_action(legal) for _ in range(30)]
    actions2 = [agent2.select_action(legal) for _ in range(30)]
    assert actions1 != actions2


def test_action_within_legal_moves():
    agent = RandomAgent(seed=7)
    for _ in range(100):
        legal = [0, 2, 4, 7]
        action = agent.select_action(legal)
        assert action in legal
        assert isinstance(action, int)


def test_single_legal_move():
    agent = RandomAgent(seed=99)
    for _ in range(20):
        assert agent.select_action([5]) == 5


def test_empty_legal_moves_raises():
    agent = RandomAgent(seed=0)
    with pytest.raises(ValueError):
        agent.select_action([])


def test_uniform_distribution():
    agent = RandomAgent(seed=2024)
    legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    n = 9000
    counts = Counter(agent.select_action(legal) for _ in range(n))
    assert set(counts.keys()) == set(legal)
    expected = n / len(legal)
    for cell in legal:
        assert abs(counts[cell] - expected) < 0.15 * expected


def test_return_type_is_int():
    agent = RandomAgent(seed=55)
    action = agent.select_action([0, 1, 2])
    assert type(action) is int
