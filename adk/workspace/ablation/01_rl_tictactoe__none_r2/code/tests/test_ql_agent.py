import numpy as np
import pytest
from ql_agent import QLearningAgent


class TestQLearningAgentInit:
    """Tests for QLearningAgent.__init__."""

    def test_q_table_is_dict_with_correct_keys(self):
        """q_table should be a dict with keys for every state in [0, n_states)."""
        n_states, n_actions = (100, 9)
        agent = QLearningAgent(n_states, n_actions)
        assert isinstance(agent.q_table, dict)
        assert set(agent.q_table.keys()) == set(range(n_states))

    def test_q_table_values_are_zero_arrays(self):
        """Every Q-value should start at 0.0."""
        n_states, n_actions = (50, 9)
        agent = QLearningAgent(n_states, n_actions)
        for state_idx in range(n_states):
            row = agent.q_table[state_idx]
            assert isinstance(row, np.ndarray)
            assert np.all(row == 0.0)

    def test_q_table_array_length_and_dtype(self):
        """Each row should be a float64 array of length n_actions."""
        agent = QLearningAgent(10, 5)
        for row in agent.q_table.values():
            assert row.shape == (5,)
            assert row.dtype == np.float64

    def test_epsilon_starts_at_initial(self):
        """epsilon should equal the initial_epsilon argument."""
        agent = QLearningAgent(10, 9, initial_epsilon=0.75)
        assert agent.epsilon == pytest.approx(0.75)

    def test_deterministic_initialisation(self):
        """Two agents with same args should have identical q_table initialisation."""
        a1 = QLearningAgent(20, 9)
        a2 = QLearningAgent(20, 9)
        assert set(a1.q_table.keys()) == set(a2.q_table.keys())
        for k in a1.q_table:
            assert np.array_equal(a1.q_table[k], a2.q_table[k])


class TestSelectAction:
    """Tests for QLearningAgent.select_action."""

    def test_returns_action_from_legal_actions(self):
        """select_action must return one of the legal_actions."""
        agent = QLearningAgent(50, 9, initial_epsilon=0.0, final_epsilon=0.0)
        legal = [1, 3, 5, 7]
        action = agent.select_action(0, legal)
        assert isinstance(action, int)
        assert action in legal

    def test_greedy_selects_best_q_value(self):
        """With epsilon=0 the agent must pick the action with the highest Q-value."""
        agent = QLearningAgent(10, 9, initial_epsilon=0.0, final_epsilon=0.0)
        agent.q_table[3] = np.array([0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0, 0.0])
        agent.q_table[3][2] = 5.0
        agent.q_table[3][4] = 1.0
        agent.q_table[3][7] = 2.0
        action = agent.select_action(3, [2, 4, 7])
        assert action == 2

    def test_greedy_tie_breaks_to_lowest_index(self):
        """When Q-values are tied, numpy argmax picks the first (lowest index)."""
        agent = QLearningAgent(10, 9, initial_epsilon=0.0, final_epsilon=0.0)
        agent.q_table[0] = np.zeros(9)
        agent.q_table[0][1] = 3.0
        agent.q_table[0][5] = 3.0
        agent.q_table[0][8] = 3.0
        action = agent.select_action(0, [1, 5, 8])
        assert action == 1

    def test_epsilon_one_always_returns_legal_action(self):
        """With epsilon=1 the agent explores, but action is still from legal_actions."""
        agent = QLearningAgent(10, 9, initial_epsilon=1.0, final_epsilon=1.0)
        legal = [0, 2, 4, 6, 8]
        for _ in range(50):
            action = agent.select_action(0, legal)
            assert action in legal

    def test_single_legal_action_always_returned(self):
        """When only one action is legal it is always returned."""
        agent = QLearningAgent(10, 9, initial_epsilon=1.0, final_epsilon=1.0)
        action = agent.select_action(0, [4])
        assert action == 4

    def test_unvisited_state_selects_first_legal(self):
        """For an unvisited state all Q-values are 0.0; argmax picks the first element of legal_actions.

        The docstring states: 'If the observation does not exist in q_table, treat its
        Q-values as 0.0 (all actions equally valued) and select accordingly.' With all
        Q-values equal to 0.0 and epsilon=0, numpy argmax over [0,0,0] returns index 0,
        which maps to legal_actions[0].
        """
        agent = QLearningAgent(10, 9, initial_epsilon=0.0, final_epsilon=0.0)
        # legal_actions[0] is 2 -- argmax over uniform zeros picks lowest index
        action = agent.select_action(999, [2, 5, 8])
        assert action == 2

    def test_unvisited_state_picks_first_of_non_zero_start_legal(self):
        """Even when legal_actions does not start at 0, argmax over uniform zeros
        picks the first element. This verifies the documented argmax behaviour rather
        than an implementation shortcut that might return a hard-coded index.
        """
        agent = QLearningAgent(10, 9, initial_epsilon=0.0, final_epsilon=0.0)
        # legal_actions starts at 5 -- argmax over [0,0] returns index 0 -> legal_actions[0] = 5
        action = agent.select_action(999, [5, 8])
        assert action == 5

    def test_unvisited_state_argmax_over_uniform_zeros(self):
        """Documented behaviour: unvisited state treated as all-zeros Q-values.

        With epsilon=0 and all Q-values equal, argmax returns the position of the first
        maximum, which corresponds to legal_actions[0]. This test uses a different
        legal_actions list to confirm the argmax tie-breaking is exercised, not a shortcut.
        """
        agent = QLearningAgent(10, 9, initial_epsilon=0.0, final_epsilon=0.0)
        legal = [1, 4, 7]
        action = agent.select_action(888, legal)
        # argmax([0.0, 0.0, 0.0]) == 0 -> legal[0] == 1
        assert action == 1


class TestUpdate:
    """Tests for QLearningAgent.update."""

    def test_terminal_update_with_positive_reward(self):
        """When done=True with positive reward, Q[s,a] should increase."""
        agent = QLearningAgent(10, 9, learning_rate=0.1)
        old_q = agent.q_table[2][4]
        agent.update(2, 4, reward=1.0, next_observation=0, done=True)
        assert agent.q_table[2][4] > old_q

    def test_terminal_update_exact_value(self):
        """Verify the Bellman update for terminal: Q += lr * (reward - Q)."""
        lr = 0.1
        agent = QLearningAgent(10, 9, learning_rate=lr)
        reward = 1.0
        agent.update(5, 3, reward=reward, next_observation=0, done=True)
        expected = 0.0 + lr * (reward - 0.0)
        assert agent.q_table[5][3] == pytest.approx(expected)

    def test_non_terminal_update_with_discount(self):
        """When done=False, target includes discounted future value.

        Q[s,a] <- Q[s,a] + lr * (reward + gamma * max(Q[next_obs,:]) - Q[s,a])
        Q=1.0, lr=0.1, reward=0.0, gamma=0.95, max_q_next=3.0
        expected = 1.0 + 0.1 * (0.0 + 0.95*3.0 - 1.0) = 1.0 + 0.1*1.85 = 1.185
        """
        lr, gamma = 0.1, 0.95
        agent = QLearningAgent(10, 9, learning_rate=lr, discount_factor=gamma)
        # Set state 7 action 2 Q-value to 1.0
        agent.q_table[7][2] = 1.0
        # Set state 8 action 5 Q-value to 3.0 (max of state 8)
        agent.q_table[8][5] = 3.0
        # Compute expected: max_Q_next = max(all state 8 Q-values) = 3.0
        max_q_next = np.max(agent.q_table[8])
        assert max_q_next == pytest.approx(3.0)
        # Bellman: Q = 1.0 + 0.1 * (0.0 + 0.95*3.0 - 1.0) = 1.0 + 0.1*1.85 = 1.185
        expected = 1.0 + lr * (0.0 + gamma * max_q_next - 1.0)
        agent.update(7, 2, reward=0.0, next_observation=8, done=False)
        assert agent.q_table[7][2] == pytest.approx(expected)

    def test_non_terminal_uses_max_of_next_state(self):
        """The update uses max Q-value of the next observation.

        Q[s,a] <- Q[s,a] + lr * (reward + gamma * max(Q[next,:]) - Q[s,a])
        Q=2.0, lr=0.5, reward=0.0, gamma=0.9, max_q_next=5.0
        expected = 2.0 + 0.5 * (0.0 + 0.9*5.0 - 2.0) = 2.0 + 0.5*2.5 = 3.25
        """
        lr, gamma = 0.5, 0.9
        agent = QLearningAgent(10, 9, learning_rate=lr, discount_factor=gamma)
        # Set state 1 action 3 Q-value to 2.0
        agent.q_table[1][3] = 2.0
        # Set state 2: action 1 = 5.0 (max), others smaller
        agent.q_table[2][0] = 1.0
        agent.q_table[2][1] = 5.0
        agent.q_table[2][3] = 0.5
        # max of state 2 is 5.0
        max_q_next = np.max(agent.q_table[2])
        assert max_q_next == pytest.approx(5.0)
        # Expected: 2.0 + 0.5 * (0.0 + 0.9*5.0 - 2.0) = 2.0 + 0.5*2.5 = 3.25
        expected = 2.0 + lr * (0.0 + gamma * max_q_next - 2.0)
        agent.update(1, 3, reward=0.0, next_observation=2, done=False)
        assert agent.q_table[1][3] == pytest.approx(expected)

    def test_update_returns_none(self):
        """update() should return None."""
        agent = QLearningAgent(10, 9)
        result = agent.update(0, 0, 1.0, 1, False)
        assert result is None

    def test_update_creates_missing_state(self):
        """If the state index is not in q_table it is created with zeros."""
        agent = QLearningAgent(10, 9)
        assert 999 not in agent.q_table
        agent.update(999, 2, reward=1.0, next_observation=0, done=True)
        assert 999 in agent.q_table
        assert agent.q_table[999][2] > 0.0

    def test_update_negative_reward_terminal(self):
        """Terminal update with negative reward should decrease Q-value."""
        lr = 0.1
        agent = QLearningAgent(10, 9, learning_rate=lr)
        agent.update(3, 5, reward=-1.0, next_observation=0, done=True)
        expected = 0.0 + lr * (-1.0 - 0.0)
        assert agent.q_table[3][5] == pytest.approx(expected)
        assert agent.q_table[3][5] < 0.0

    def test_non_terminal_next_state_has_higher_value(self):
        """When next state has a higher max Q-value, update should increase current Q."""
        agent = QLearningAgent(10, 9, learning_rate=0.1, discount_factor=0.9)
        agent.q_table[0][1] = 1.0
        agent.q_table[1][2] = 10.0  # very high max for next state
        old_q = agent.q_table[0][1]
        agent.update(0, 1, reward=0.0, next_observation=1, done=False)
        assert agent.q_table[0][1] > old_q


class TestDecayEpsilon:
    """Tests for QLearningAgent.decay_epsilon."""

    def test_epsilon_decreases_with_each_call(self):
        """Epsilon should strictly decrease with each decay_epsilon call."""
        agent = QLearningAgent(10, 9, initial_epsilon=1.0, final_epsilon=0.01, epsilon_decay_episodes=100)
        prev = agent.epsilon
        for _ in range(50):
            agent.decay_epsilon()
            assert agent.epsilon < prev
            prev = agent.epsilon

    def test_epsilon_reaches_final_after_decay_episodes(self):
        """After epsilon_decay_episodes calls, epsilon should equal final_epsilon."""
        agent = QLearningAgent(10, 9, initial_epsilon=1.0, final_epsilon=0.05, epsilon_decay_episodes=200)
        for _ in range(200):
            agent.decay_epsilon()
        assert agent.epsilon == pytest.approx(0.05)

    def test_epsilon_stays_at_final_after_over_decay(self):
        """Beyond epsilon_decay_episodes, epsilon should remain at final_epsilon."""
        agent = QLearningAgent(10, 9, initial_epsilon=1.0, final_epsilon=0.01, epsilon_decay_episodes=50)
        for _ in range(100):
            agent.decay_epsilon()
        assert agent.epsilon == pytest.approx(0.01)

    def test_decay_is_linear(self):
        """The decay should be linear: equal decrements each step."""
        init, final, n = 1.0, 0.0, 100
        agent = QLearningAgent(10, 9, initial_epsilon=init, final_epsilon=final, epsilon_decay_episodes=n)
        step_size = (init - final) / n
        agent.decay_epsilon()
        expected = init - step_size * 1
        assert agent.epsilon == pytest.approx(expected)
        agent.decay_epsilon()
        expected = init - step_size * 2
        assert agent.epsilon == pytest.approx(expected)


class TestGetQValues:
    """Tests for QLearningAgent.get_q_values."""

    def test_returns_list_of_correct_length(self):
        """Returned list length must match legal_actions length."""
        agent = QLearningAgent(10, 9)
        legal = [0, 2, 4, 6, 8]
        result = agent.get_q_values(3, legal)
        assert isinstance(result, list)
        assert len(result) == len(legal)

    def test_unvisited_state_returns_zeros(self):
        """For an unvisited state, all Q-values should be 0.0."""
        agent = QLearningAgent(10, 9)
        result = agent.get_q_values(5, [1, 3, 5])
        assert all(v == pytest.approx(0.0) for v in result)

    def test_returns_correct_values(self):
        """get_q_values should return the Q-values for the given legal actions."""
        agent = QLearningAgent(10, 9)
        agent.q_table[2] = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
        result = agent.get_q_values(2, [1, 5, 8])
        assert result[0] == pytest.approx(0.2)
        assert result[1] == pytest.approx(0.6)
        assert result[2] == pytest.approx(0.9)

    def test_returns_snapshot_not_alias(self):
        """Returned list should not alias the internal q_table array."""
        agent = QLearningAgent(10, 9)
        agent.q_table[0] = np.array([0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7, 0.8, 0.9])
        result = agent.get_q_values(0, [0, 1])
        agent.q_table[0][0] = 999.0
        assert result[0] == pytest.approx(0.1)

    def test_unvisited_state_returns_correct_length(self):
        """get_q_values for unseen state returns list of zeros with correct length."""
        agent = QLearningAgent(10, 9)
        result = agent.get_q_values(999, [0, 1, 2, 3, 4])
        assert isinstance(result, list)
        assert len(result) == 5
        assert all(v == pytest.approx(0.0) for v in result)


class TestReset:
    """Tests for QLearningAgent.reset."""

    def test_reset_restores_epsilon_to_initial(self):
        """After reset, epsilon should return to initial_epsilon."""
        agent = QLearningAgent(10, 9, initial_epsilon=0.8, final_epsilon=0.01, epsilon_decay_episodes=50)
        for _ in range(30):
            agent.decay_epsilon()
        assert agent.epsilon < 0.8
        agent.reset()
        assert agent.epsilon == pytest.approx(0.8)

    def test_reset_preserves_q_table(self):
        """reset() should not clear the learned Q-values."""
        agent = QLearningAgent(10, 9)
        agent.update(3, 4, reward=1.0, next_observation=0, done=True)
        q_before = agent.q_table[3][4].copy()
        assert q_before > 0.0
        agent.reset()
        assert np.array_equal(agent.q_table[3][4], q_before)

    def test_reset_resets_step_counter(self):
        """After reset, decay_epsilon should restart the linear decay from initial."""
        agent = QLearningAgent(10, 9, initial_epsilon=1.0, final_epsilon=0.01, epsilon_decay_episodes=100)
        for _ in range(50):
            agent.decay_epsilon()
        mid_epsilon = agent.epsilon
        assert mid_epsilon < 1.0
        agent.reset()
        agent.decay_epsilon()
        step_size = (1.0 - 0.01) / 100
        assert agent.epsilon == pytest.approx(1.0 - step_size)

    def test_reset_returns_none(self):
        """reset() should return None."""
        agent = QLearningAgent(10, 9)
        result = agent.reset()
        assert result is None


class TestLearningBehaviour:
    """Positive tests demonstrating the agent actually learns."""

    def test_agent_improves_q_values_over_iterations(self):
        """Repeated updates with positive reward should increase Q-values significantly."""
        agent = QLearningAgent(10, 9, learning_rate=0.1)
        initial_q = agent.q_table[0][2].copy()
        for _ in range(100):
            agent.update(0, 2, reward=1.0, next_observation=0, done=True)
        assert agent.q_table[0][2] > initial_q
        assert agent.q_table[0][2] == pytest.approx(1.0, abs=0.05)

    def test_different_rewards_produce_different_q_values(self):
        """Actions receiving different rewards should have different Q-values."""
        agent = QLearningAgent(10, 9, learning_rate=0.1)
        for _ in range(50):
            agent.update(0, 1, reward=1.0, next_observation=0, done=True)
            agent.update(0, 3, reward=-1.0, next_observation=0, done=True)
        assert agent.q_table[0][1] > agent.q_table[0][3]
        assert agent.q_table[0][1] > 0.0
        assert agent.q_table[0][3] < 0.0

    def test_greedy_policy_changes_after_learning(self):
        """After learning, the greedy action should differ from untrained uniform choice."""
        agent = QLearningAgent(10, 9, initial_epsilon=0.0, final_epsilon=0.0, learning_rate=0.1)
        legal = [1, 3, 5, 7]
        initial_action = agent.select_action(2, legal)
        assert initial_action == 1
        for _ in range(50):
            agent.update(2, 5, reward=1.0, next_observation=0, done=True)
        learned_action = agent.select_action(2, legal)
        assert learned_action == 5
