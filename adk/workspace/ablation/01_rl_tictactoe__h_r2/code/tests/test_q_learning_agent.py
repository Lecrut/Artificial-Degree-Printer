import numpy as np
import pytest
import parameters
from q_learning_agent import QLearningAgent

class TestInitialization:

    def test_attributes_stored_correctly(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, strategy='constant', n_actions=9, seed=42)
        assert agent.alpha == 0.1
        assert agent.gamma == 0.9
        assert agent.epsilon == 0.2
        assert agent.strategy == 'constant'
        assert agent.n_actions == 9

    def test_q_table_is_empty_dict(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, strategy='constant', n_actions=9, seed=42)
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

    def test_rng_is_numpy_generator(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, strategy='constant', n_actions=9, seed=42)
        assert isinstance(agent.rng, np.random.Generator)

    def test_same_seed_gives_identical_sequences(self):
        kwargs = dict(alpha=0.1, gamma=0.9, epsilon=0.5, strategy='constant', n_actions=9, seed=123)
        a1 = QLearningAgent(**kwargs)
        a2 = QLearningAgent(**kwargs)
        state = (0,) * 9
        actions1 = [a1.select_action(state, training=True) for _ in range(30)]
        actions2 = [a2.select_action(state, training=True) for _ in range(30)]
        assert actions1 == actions2

    def test_different_seed_gives_different_sequences(self):
        state = (0,) * 9
        a1 = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0, strategy='constant', n_actions=9, seed=100)
        a2 = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0, strategy='constant', n_actions=9, seed=999)
        actions1 = [a1.select_action(state, training=True) for _ in range(50)]
        actions2 = [a2.select_action(state, training=True) for _ in range(50)]
        assert actions1 != actions2

class TestSelectAction:

    def test_returns_int_in_valid_range(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.3, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        action = agent.select_action(state, training=True)
        assert isinstance(action, int)
        assert 0 <= action < agent.n_actions

    def test_evaluation_mode_in_greedy(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        action = agent.select_action(state, training=False)
        assert action == 0

    def test_lazy_initialization_of_q_table(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        assert len(agent.q_table) == 0
        agent.select_action(state, training=False)
        assert len(agent.q_table) == 1
        assert state in agent.q_table

    def test_q_table_row_shape_and_dtype(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.2, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        agent.select_action(state, training=False)
        row = agent.q_table[state]
        assert isinstance(row, np.ndarray)
        assert row.shape == (9,)
        assert row.dtype == np.float64

    def test_constant_epsilon_not_changed_during_training(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.3, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        for _ in range(20):
            agent.select_action(state, training=True)
        assert agent.epsilon == 0.3

    def test_constant_epsilon_not_changed_during_evaluation(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.3, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        for _ in range(20):
            agent.select_action(state, training=False)
        assert agent.epsilon == 0.3

    def test_decay_epsilon_reduces_per_training_call(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.5, strategy='decay', n_actions=9, seed=42)
        state = (0,) * 9
        for i in range(3):
            agent.select_action(state, training=True)
            expected = max(0.0, 0.5 * parameters.DECAY_FACTOR ** (i + 1))
            assert agent.epsilon == pytest.approx(expected)

    def test_decay_epsilon_not_reduced_in_evaluation_mode(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.5, strategy='decay', n_actions=9, seed=42)
        state = (0,) * 9
        initial_epsilon = agent.epsilon
        for _ in range(10):
            agent.select_action(state, training=False)
        assert agent.epsilon == initial_epsilon

    def test_decay_epsilon_floored_at_zero(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1e-10, strategy='decay', n_actions=9, seed=42)
        state = (0,) * 9
        for _ in range(10):
            agent.select_action(state, training=True)
        assert agent.epsilon >= 0.0
        assert agent.epsilon < 1e-10

    def test_greedy_selects_after_update(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        next_state = (0,) * 8 + (1,)
        agent.update(state, 4, 1.0, next_state, done=True)
        selected = agent.select_action(state, training=False)
        assert selected == 4

class TestUpdate:

    def test_update_with_done_true_sets_q_to_reward(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        next_state = (1,) * 9
        agent.update(state, 3, 1.0, next_state, done=True)
        assert agent.q_table[state][3] == pytest.approx(0.5)

    def test_update_with_done_false_includes_discounted_next_max(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        next_state = (0,) * 8 + (1,)
        next_state_key = tuple(next_state)
        agent.q_table[next_state_key] = np.array([0.5] * 9, dtype=np.float64)
        agent.update(state, 0, 1.0, next_state, done=False)
        expected = 0.5 * (1.0 + 0.9 * 0.5)
        assert agent.q_table[state][0] == pytest.approx(expected)

    def test_update_lazy_init_both_states(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1, strategy='constant', n_actions=9, seed=42)
        state_a = tuple(np.zeros(9, dtype=int))
        state_b = tuple(np.ones(9, dtype=int))
        assert len(agent.q_table) == 0
        agent.update(state_a, 0, 0.0, state_b, done=True)
        assert state_a in agent.q_table
        assert state_b in agent.q_table
        assert len(agent.q_table) == 2

    def test_update_modifies_in_place_and_returns_none(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        next_state = (1,) * 9
        result = agent.update(state, 0, 1.0, next_state, done=True)
        assert result is None
        assert len(agent.q_table) > 0

    def test_update_only_chosen_action_changes(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, strategy='constant', n_actions=9, seed=42)
        state = tuple(np.zeros(9, dtype=int))
        next_state = tuple(np.ones(9, dtype=int))
        agent.update(state, 5, 1.0, next_state, done=True)
        q_row = agent.q_table[state]
        assert q_row[5] != 0.0
        for i in range(9):
            if i != 5:
                assert q_row[i] == 0.0

    def test_multiple_updates_accumulate(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        next_state = (1,) * 9
        agent.update(state, 2, 1.0, next_state, done=True)
        q1 = agent.q_table[state][2]
        agent.update(state, 2, 1.0, next_state, done=True)
        q2 = agent.q_table[state][2]
        assert q2 != pytest.approx(q1)

    def test_q_values_converge_to_reward_with_repeated_updates(self):
        alpha = 0.5
        gamma = 0.9
        reward = 1.0
        agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=0.0, strategy='constant', n_actions=9, seed=42)
        state = (0,) * 9
        next_state = (0,) * 8 + (1,)
        ns_key = tuple(next_state)
        agent.q_table[ns_key] = np.zeros(9, dtype=np.float64)
        q_val = 0.0
        for _ in range(100):
            agent.update(state, 0, reward, next_state, done=True)
            q_val = q_val + alpha * (reward - q_val)
        assert agent.q_table[state][0] == pytest.approx(q_val, abs=1e-09)
