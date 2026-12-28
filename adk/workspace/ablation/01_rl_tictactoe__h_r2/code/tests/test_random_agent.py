import numpy as np
import pytest
from random_agent import RandomAgent

class TestRandomAgentInit:
    """Tests for RandomAgent.__init__."""

    def test_attributes_set_correctly(self):
        agent = RandomAgent(n_actions=9, seed=42)
        assert agent.n_actions == 9
        assert isinstance(agent.rng, np.random.Generator)

    def test_seed_none_accepted(self):
        agent = RandomAgent(n_actions=9, seed=None)
        assert agent.n_actions == 9
        assert isinstance(agent.rng, np.random.Generator)

class TestRandomAgentSelectAction:
    """Tests for RandomAgent.select_action."""

    def test_return_type_and_range(self):
        agent = RandomAgent(n_actions=9, seed=0)
        state = np.zeros((3, 3), dtype=int)
        action = agent.select_action(state, training=True)
        assert isinstance(action, int)
        assert 0 <= action <= 8

    def test_only_empty_cells_selected(self):
        agent = RandomAgent(n_actions=9, seed=7)
        state = np.array([[1, 0, -1], [0, 1, 0], [-1, 0, 1]], dtype=int)
        empty_indices = [1, 3, 5, 7]
        for _ in range(200):
            action = agent.select_action(state, training=False)
            assert action in empty_indices

    def test_determinism_same_seed(self):
        agent1 = RandomAgent(n_actions=9, seed=123)
        agent2 = RandomAgent(n_actions=9, seed=123)
        state = np.zeros((3, 3), dtype=int)
        actions1 = [agent1.select_action(state, training=True) for _ in range(50)]
        actions2 = [agent2.select_action(state, training=True) for _ in range(50)]
        assert actions1 == actions2

    def test_different_seeds_diverge(self):
        agent1 = RandomAgent(n_actions=9, seed=1)
        agent2 = RandomAgent(n_actions=9, seed=999)
        state = np.zeros((3, 3), dtype=int)
        actions1 = [agent1.select_action(state, training=True) for _ in range(20)]
        actions2 = [agent2.select_action(state, training=True) for _ in range(20)]
        assert actions1 != actions2

    def test_training_flag_ignored(self):
        state = np.zeros((3, 3), dtype=int)
        agent1 = RandomAgent(n_actions=9, seed=55)
        agent2 = RandomAgent(n_actions=9, seed=55)
        train_actions = [agent1.select_action(state, training=True) for _ in range(10)]
        eval_actions = [agent2.select_action(state, training=False) for _ in range(10)]
        assert train_actions == eval_actions

    def test_all_empty_positions_eventually_selected(self):
        agent = RandomAgent(n_actions=9, seed=42)
        state = np.zeros((3, 3), dtype=int)
        selected = set()
        for _ in range(500):
            action = agent.select_action(state, training=True)
            selected.add(action)
        assert selected == set(range(9))

    def test_single_empty_cell_returns_that_index(self):
        agent = RandomAgent(n_actions=9, seed=10)
        state = np.array([[1, 1, -1], [-1, -1, 1], [1, -1, 0]], dtype=int)
        action = agent.select_action(state, training=True)
        assert action == 8
