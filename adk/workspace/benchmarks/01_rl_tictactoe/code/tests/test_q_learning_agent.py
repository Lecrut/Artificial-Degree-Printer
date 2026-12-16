"""Unit tests for the QLearningAgent class in q_learning_agent.py."""
import numpy as np
import pytest
from q_learning_agent import QLearningAgent

class TestInit:

    def test_q_table_shape(self):
        rng = np.random.default_rng(42)
        agent = QLearningAgent(n_states=10, n_actions=5, alpha=0.1, gamma=0.9, epsilon=0.2, rng=rng)
        assert agent.q_table.shape[0] >= 10
        assert agent.q_table.shape[1] == 5

    def test_q_table_all_zeros(self):
        rng = np.random.default_rng(0)
        agent = QLearningAgent(n_states=8, n_actions=4, alpha=0.1, gamma=0.95, epsilon=0.1, rng=rng)
        assert np.all(agent.q_table == 0.0)

    def test_hyperparameters_stored(self):
        rng = np.random.default_rng(1)
        agent = QLearningAgent(n_states=6, n_actions=3, alpha=0.05, gamma=0.99, epsilon=0.3, rng=rng)
        assert agent.alpha == pytest.approx(0.05)
        assert agent.gamma == pytest.approx(0.99)
        assert agent.epsilon == pytest.approx(0.3)

class TestSelectAction:

    def test_returns_valid_action_range(self):
        rng = np.random.default_rng(7)
        agent = QLearningAgent(n_states=5, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.2, rng=rng)
        for state in range(5):
            action = agent.select_action(state)
            assert isinstance(action, int)
            assert 0 <= action < 3

    def test_does_not_modify_q_table(self):
        rng = np.random.default_rng(3)
        agent = QLearningAgent(n_states=4, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.5, rng=rng)
        before = agent.q_table.copy()
        agent.select_action(2)
        assert np.array_equal(agent.q_table, before)

    def test_greedy_when_no_exploration(self):
        rng = np.random.default_rng(5)
        agent = QLearningAgent(n_states=3, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.0, rng=rng)
        agent.q_table[1] = np.array([0.0, 5.0, 1.0])
        action = agent.select_action(1)
        assert action == 1

    def test_greedy_breaks_ties_deterministically(self):
        rng1 = np.random.default_rng(10)
        agent1 = QLearningAgent(n_states=2, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.0, rng=rng1)
        agent1.q_table[0] = np.array([1.0, 1.0, 0.0])
        rng2 = np.random.default_rng(10)
        agent2 = QLearningAgent(n_states=2, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.0, rng=rng2)
        agent2.q_table[0] = np.array([1.0, 1.0, 0.0])
        assert agent1.select_action(0) == agent2.select_action(0)

    def test_reproducible_with_same_rng_seed(self):
        agent1 = QLearningAgent(n_states=5, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.5, rng=np.random.default_rng(99))
        agent2 = QLearningAgent(n_states=5, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.5, rng=np.random.default_rng(99))
        actions1 = [agent1.select_action(s) for s in range(5)]
        actions2 = [agent2.select_action(s) for s in range(5)]
        assert actions1 == actions2

class TestUpdate:

    def test_terminal_state_update(self):
        rng = np.random.default_rng(42)
        agent = QLearningAgent(n_states=4, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.1, rng=rng)
        agent.update(state=0, action=1, reward=5.0, next_state=3, done=True)
        expected = 0.0 + 0.1 * (5.0 - 0.0)
        assert agent.q_table[0, 1] == pytest.approx(expected)

    def test_non_terminal_state_update(self):
        rng = np.random.default_rng(42)
        agent = QLearningAgent(n_states=4, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.1, rng=rng)
        agent.q_table[2] = np.array([1.0, 2.0, 0.5])
        agent.update(state=1, action=2, reward=3.0, next_state=2, done=False)
        max_q_next = 2.0
        expected = 0.0 + 0.1 * (3.0 + 0.9 * max_q_next - 0.0)
        assert agent.q_table[1, 2] == pytest.approx(expected)

    def test_update_modifies_q_table_in_place(self):
        rng = np.random.default_rng(0)
        agent = QLearningAgent(n_states=3, n_actions=2, alpha=0.5, gamma=0.9, epsilon=0.1, rng=rng)
        before = agent.q_table.copy()
        result = agent.update(state=0, action=0, reward=1.0, next_state=1, done=True)
        assert result is None
        assert not np.array_equal(agent.q_table, before)

    def test_non_terminal_with_max_bootstrap(self):
        rng = np.random.default_rng(11)
        agent = QLearningAgent(n_states=3, n_actions=3, alpha=0.2, gamma=0.8, epsilon=0.1, rng=rng)
        agent.q_table[1] = np.array([4.0, 1.0, 2.0])
        agent.update(state=0, action=0, reward=2.0, next_state=1, done=False)
        max_q_next = 4.0
        expected = 0.0 + 0.2 * (2.0 + 0.8 * max_q_next - 0.0)
        assert agent.q_table[0, 0] == pytest.approx(expected)

    def test_repeated_update_accumulates(self):
        rng = np.random.default_rng(7)
        agent = QLearningAgent(n_states=2, n_actions=2, alpha=0.5, gamma=0.0, epsilon=0.1, rng=rng)
        agent.update(state=0, action=1, reward=1.0, next_state=1, done=True)
        first = agent.q_table[0, 1].item()
        agent.update(state=0, action=1, reward=1.0, next_state=1, done=True)
        second = agent.q_table[0, 1].item()
        assert second > first

class TestReset:

    def test_reset_clears_q_table(self):
        rng = np.random.default_rng(42)
        agent = QLearningAgent(n_states=4, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.2, rng=rng)
        agent.update(state=0, action=1, reward=10.0, next_state=1, done=True)
        assert not np.all(agent.q_table == 0.0)
        result = agent.reset()
        assert result is None
        assert np.all(agent.q_table == 0.0)

    def test_reset_preserves_hyperparameters(self):
        rng = np.random.default_rng(5)
        agent = QLearningAgent(n_states=3, n_actions=2, alpha=0.3, gamma=0.7, epsilon=0.15, rng=rng)
        agent.update(state=0, action=0, reward=1.0, next_state=1, done=True)
        agent.reset()
        assert agent.alpha == pytest.approx(0.3)
        assert agent.gamma == pytest.approx(0.7)
        assert agent.epsilon == pytest.approx(0.15)

    def test_reset_preserves_q_table_shape(self):
        rng = np.random.default_rng(1)
        agent = QLearningAgent(n_states=6, n_actions=4, alpha=0.1, gamma=0.9, epsilon=0.2, rng=rng)
        agent.reset()
        assert agent.q_table.shape[0] >= 6
        assert agent.q_table.shape[1] == 4
        assert np.all(agent.q_table == 0.0)

class TestLearningBehaviour:

    def test_agent_learns_positive_reward_action(self):
        """After repeated updates favoring one action, the agent should prefer it in greedy mode."""
        rng = np.random.default_rng(123)
        n_states = 3
        n_actions = 3
        agent = QLearningAgent(n_states=n_states, n_actions=n_actions, alpha=0.5, gamma=0.9, epsilon=1.0, rng=rng)
        for _ in range(50):
            agent.update(state=0, action=1, reward=10.0, next_state=0, done=True)
        agent.epsilon = 0.0
        chosen = agent.select_action(0)
        assert chosen == 1
