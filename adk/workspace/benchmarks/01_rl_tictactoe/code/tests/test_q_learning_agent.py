import pytest
import random
import numpy as np
from q_learning_agent import QLearningAgent, INITIAL_Q_VALUE

class TestQLearningAgentInit:

    def test_initial_q_value_is_zero(self):
        assert INITIAL_Q_VALUE == 0.0

    def test_attributes_set_correctly(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        assert agent.alpha == 0.1
        assert agent.epsilon == 0.2
        assert agent.gamma == 0.9
        assert isinstance(agent.rng, random.Random)

    def test_q_table_starts_empty(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        assert agent.q_table == {}

class TestQLearningAgentSelectAction:

    def test_select_action_returns_legal_action(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal_actions = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        action = agent.select_action(state, legal_actions)
        assert action in legal_actions
        assert isinstance(action, int)

    def test_select_action_does_not_modify_q_table(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal_actions = [0, 1, 2]
        agent.select_action(state, legal_actions)
        assert agent.q_table == {}

    def test_select_action_uses_seed_for_reproducibility(self):
        agent1 = QLearningAgent(alpha=0.1, epsilon=0.5, gamma=0.9, seed=42)
        agent2 = QLearningAgent(alpha=0.1, epsilon=0.5, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal_actions = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        actions1 = [agent1.select_action(state, legal_actions) for _ in range(10)]
        actions2 = [agent2.select_action(state, legal_actions) for _ in range(10)]
        assert actions1 == actions2

    def test_select_action_prefers_high_q_values_when_epsilon_zero(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.0, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal_actions = [0, 1, 2]
        agent.q_table[state, 0] = 1.0
        agent.q_table[state, 1] = 5.0
        agent.q_table[state, 2] = 2.0
        action = agent.select_action(state, legal_actions)
        assert action == 1

    def test_select_action_explores_when_epsilon_one(self):
        agent = QLearningAgent(alpha=0.1, epsilon=1.0, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal_actions = [0, 1, 2]
        agent.q_table[state, 0] = 1.0
        agent.q_table[state, 1] = 5.0
        agent.q_table[state, 2] = 2.0
        actions = [agent.select_action(state, legal_actions) for _ in range(300)]
        assert set(actions).issubset(set(legal_actions))
        assert set(actions) == set(legal_actions)
        n = len(actions)
        for a in legal_actions:
            count = actions.count(a)
            assert abs(count - n / 3) < 0.15 * n, f'Action {a} appeared {count}/{n} times, expected ~{n / 3:.0f} for uniform exploration'

    def test_select_action_single_legal_action(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal_actions = [4]
        action = agent.select_action(state, legal_actions)
        assert action == 4

class TestQLearningAgentUpdateStateAction:

    def test_update_modifies_q_table(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = 1.0
        legal_actions_next = [1, 2, 3]
        agent.update_state_action(state, action, next_state, reward, legal_actions_next)
        assert (state, action) in agent.q_table

    def test_update_terminal_state(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = 1.0
        legal_actions_next = []
        agent.update_state_action(state, action, next_state, reward, legal_actions_next)
        expected = 0.0 + 0.1 * (1.0 - 0.0)
        assert agent.q_table[state, action] == pytest.approx(expected)

    def test_update_non_terminal_state_with_zero_q_values(self):
        agent = QLearningAgent(alpha=0.5, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = 1.0
        legal_actions_next = [1, 2, 3]
        agent.update_state_action(state, action, next_state, reward, legal_actions_next)
        expected = 1.0 + 0.9 * 0.0
        actual = agent.q_table[state, action]
        expected_q = 0.0 + 0.5 * (expected - 0.0)
        assert actual == pytest.approx(expected_q)

    def test_update_with_existing_q_value(self):
        agent = QLearningAgent(alpha=0.5, epsilon=0.2, gamma=0.8, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = 1.0
        legal_actions_next = [1, 2]
        agent.q_table[state, action] = 2.0
        agent.q_table[next_state, 1] = 3.0
        agent.q_table[next_state, 2] = 1.0
        agent.update_state_action(state, action, next_state, reward, legal_actions_next)
        max_next_q = 3.0
        target = reward + 0.8 * max_next_q
        expected = 2.0 + 0.5 * (target - 2.0)
        assert agent.q_table[state, action] == pytest.approx(expected)

    def test_update_returns_none(self):
        agent = QLearningAgent(alpha=0.1, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = 1.0
        legal_actions_next = [1, 2]
        result = agent.update_state_action(state, action, next_state, reward, legal_actions_next)
        assert result is None

    def test_update_with_negative_reward(self):
        agent = QLearningAgent(alpha=0.5, epsilon=0.2, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = -1.0
        legal_actions_next = []
        agent.update_state_action(state, action, next_state, reward, legal_actions_next)
        expected = 0.0 + 0.5 * (-1.0 - 0.0)
        assert agent.q_table[state, action] == pytest.approx(expected)

class TestQLearningAgentLearningBehaviour:

    def test_agent_learns_to_prefer_high_reward_action(self):
        agent = QLearningAgent(alpha=0.5, epsilon=0.0, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal_actions = [0, 1, 2]
        next_state = (1, 1, 1, 0, 0, 0, 0, 0, 0)
        for _ in range(10):
            agent.update_state_action(state, 0, next_state, 1.0, [])
            agent.update_state_action(state, 1, next_state, -1.0, [])
            agent.update_state_action(state, 2, next_state, 0.0, [])
        best_action = agent.select_action(state, legal_actions)
        assert best_action == 0

    def test_q_values_increase_with_repeated_positive_reward(self):
        agent = QLearningAgent(alpha=0.3, epsilon=0.0, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        initial_q = INITIAL_Q_VALUE
        for _ in range(5):
            agent.update_state_action(state, action, next_state, 1.0, [])
        final_q = agent.q_table[state, action]
        assert final_q > initial_q

    def test_q_values_converge_toward_expected_value(self):
        agent = QLearningAgent(alpha=1.0, epsilon=0.0, gamma=0.9, seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        for _ in range(100):
            agent.update_state_action(state, action, next_state, 1.0, [])
        expected_value = 1.0
        actual_value = agent.q_table[state, action]
        assert actual_value == pytest.approx(expected_value, rel=0.01)
