import numpy as np
import pytest
from collections import Counter

from random_agent import RandomAgent


class TestRandomAgentInit:
    def test_rng_is_numpy_generator(self):
        agent = RandomAgent(seed=42)
        assert isinstance(agent.rng, np.random.Generator)

    def test_same_seed_produces_identical_actions(self):
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        agent_a = RandomAgent(seed=123)
        agent_b = RandomAgent(seed=123)
        actions_a = [agent_a.select_action(legal) for _ in range(50)]
        actions_b = [agent_b.select_action(legal) for _ in range(50)]
        assert actions_a == actions_b

    def test_different_seeds_produce_different_actions(self):
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        agent_a = RandomAgent(seed=1)
        agent_b = RandomAgent(seed=2)
        actions_a = [agent_a.select_action(legal) for _ in range(50)]
        actions_b = [agent_b.select_action(legal) for _ in range(50)]
        assert actions_a != actions_b

    def test_default_seed_zero(self):
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        agent_default = RandomAgent()
        agent_explicit = RandomAgent(seed=0)
        actions_default = [agent_default.select_action(legal) for _ in range(20)]
        actions_explicit = [agent_explicit.select_action(legal) for _ in range(20)]
        assert actions_default == actions_explicit


class TestRandomAgentSelectAction:
    def test_returns_int(self):
        agent = RandomAgent(seed=0)
        action = agent.select_action([0, 1, 2])
        assert isinstance(action, int)

    def test_returned_action_is_in_legal_actions(self):
        legal = [2, 4, 7]
        agent = RandomAgent(seed=10)
        for _ in range(30):
            action = agent.select_action(legal)
            assert action in legal

    def test_single_legal_action_always_returned(self):
        agent = RandomAgent(seed=5)
        for _ in range(20):
            assert agent.select_action([3]) == 3

    def test_raises_value_error_on_empty_list(self):
        agent = RandomAgent(seed=0)
        with pytest.raises(ValueError):
            agent.select_action([])

    def test_actions_are_drawn_from_full_range(self):
        """Over many draws all legal actions should be selected at least once
        (positive test: a stub returning 0 always would fail this)."""
        legal = list(range(9))  # 0-8
        agent = RandomAgent(seed=77)
        actions = [agent.select_action(legal) for _ in range(200)]
        assert set(actions) == set(legal)

    def test_uniform_distribution_approximately(self):
        """Each legal action should be selected roughly 1/len(legal) of the time."""
        legal = [0, 1, 2, 3]
        agent = RandomAgent(seed=42)
        n = 4000
        actions = [agent.select_action(legal) for _ in range(n)]
        counts = Counter(actions)
        expected = n / len(legal)
        for a in legal:
            assert counts[a] > expected * 0.6
            assert counts[a] < expected * 1.4

    def test_only_returns_values_from_legal_actions(self):
        """With a subset of actions, returned values must be from that subset only."""
        legal = [1, 5, 8]
        agent = RandomAgent(seed=99)
        for _ in range(100):
            action = agent.select_action(legal)
            assert action in {1, 5, 8}
