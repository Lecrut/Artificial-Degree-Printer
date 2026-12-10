import numpy as np
import pytest
from q_learning_agent import QLearningAgent
from parameters import ALPHA, GAMMA, EPSILON_START, EPSILON_END
N_STATES = 10
N_ACTIONS = 4

class TestInit:

    def test_q_table_shape_and_zeros(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        assert agent.q_table.shape[0] >= N_STATES
        assert agent.q_table.shape[1] == N_ACTIONS
        assert np.all(agent.q_table == 0.0)

    def test_epsilon_initial_value(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        assert agent.epsilon == EPSILON_START

    def test_stores_attributes(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        assert agent.n_states == N_STATES
        assert agent.n_actions == N_ACTIONS

class TestSelectAction:

    def test_eval_returns_valid_action(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        for s in range(N_STATES):
            action = agent.select_action(s, training=False)
            assert isinstance(action, int)
            assert 0 <= action < N_ACTIONS

    def test_training_returns_valid_action(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        for _ in range(50):
            s = int(np.random.randint(0, N_STATES))
            action = agent.select_action(s, training=True)
            assert isinstance(action, int)
            assert 0 <= action < N_ACTIONS

    def test_eval_selects_greedy(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s = 3
        agent.q_table[s] = [0.0, 5.0, 1.0, 2.0]
        assert agent.select_action(s, training=False) == 1

    def test_eval_tie_breaks_lowest_index(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s = 2
        agent.q_table[s] = [3.0, 3.0, 3.0, 3.0]
        assert agent.select_action(s, training=False) == 0

    def test_eval_is_deterministic(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        agent.q_table[5] = [1.0, 2.0, 1.5, 0.5]
        actions = [agent.select_action(5, training=False) for _ in range(10)]
        assert all((a == 1 for a in actions))

    def test_training_decays_epsilon(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        initial_eps = agent.epsilon
        agent.select_action(0, training=True)
        assert agent.epsilon < initial_eps

    def test_epsilon_clamped_at_end(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        for _ in range(10000):
            agent.select_action(0, training=True)
        assert agent.epsilon >= EPSILON_END

    def test_training_explores_beyond_greedy(self):
        """With non-zero epsilon, over many calls random actions are chosen even when one action dominates."""
        agent = QLearningAgent(1, 100)
        agent.q_table[0, 0] = 999.0
        actions = set()
        for _ in range(2000):
            actions.add(agent.select_action(0, training=True))
        assert len(actions) > 1, 'Agent never explored random actions'

    def test_epsilon_does_not_decay_during_eval(self):
        """Epsilon should remain unchanged when training=False."""
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        initial_eps = agent.epsilon
        for _ in range(10):
            agent.select_action(0, training=False)
        assert agent.epsilon == initial_eps

    def test_training_greedy_when_epsilon_zero(self):
        """When epsilon is at EPSILON_END and training=True, the agent picks the greedy action deterministically."""
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        agent.q_table[0] = [1.0, 10.0, 2.0, 3.0]
        agent.epsilon = EPSILON_END
        action = agent.select_action(0, training=True)
        assert isinstance(action, int)
        assert 0 <= action < N_ACTIONS
        assert action == 1

class TestUpdate:

    def test_terminal_update_positive_reward(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (2, 1, 1.0, 5)
        agent.update(s, a, r, ns, done=True)
        expected = ALPHA * r
        assert agent.q_table[s, a] == pytest.approx(expected)

    def test_terminal_update_negative_reward(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (0, 3, -1.0, 7)
        agent.update(s, a, r, ns, done=True)
        expected = ALPHA * r
        assert agent.q_table[s, a] == pytest.approx(expected)

    def test_non_terminal_update_formula(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (1, 2, 0.5, 3)
        agent.q_table[ns, :] = [0.0, 2.0, 0.0, 1.0]
        agent.update(s, a, r, ns, done=False)
        max_q_next = 2.0
        expected = ALPHA * (r + GAMMA * max_q_next)
        assert agent.q_table[s, a] == pytest.approx(expected)

    def test_non_terminal_does_not_modify_other_states(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        actual_n = agent.q_table.shape[0]
        snapshot = agent.q_table.copy()
        agent.update(3, 1, 1.0, 4, done=False)
        mask = np.ones((actual_n, N_ACTIONS), dtype=bool)
        mask[3, 1] = False
        assert np.array_equal(agent.q_table[mask], snapshot[mask])

    def test_update_repeated_increases_toward_reward(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (0, 0, 1.0, 1)
        for _ in range(50):
            agent.update(s, a, r, ns, done=True)
        assert agent.q_table[s, a] > 0.5

    def test_terminal_ignores_next_state(self):
        """In terminal state, max Q of next_state should not influence the update."""
        agent1 = QLearningAgent(N_STATES, N_ACTIONS)
        agent2 = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r = (0, 1, 1.0)
        agent1.q_table[5, :] = [10.0, 10.0, 10.0, 10.0]
        agent2.q_table[5, :] = [0.0, 0.0, 0.0, 0.0]
        agent1.update(s, a, r, 5, done=True)
        agent2.update(s, a, r, 5, done=True)
        assert agent1.q_table[s, a] == pytest.approx(agent2.q_table[s, a])

    def test_update_returns_none(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        result = agent.update(0, 0, 1.0, 1, done=True)
        assert result is None

    def test_non_terminal_negative_reward(self):
        """Non-terminal update with negative reward incorporates max Q of next state."""
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (2, 3, -0.5, 4)
        agent.q_table[ns, :] = [0.0, 1.0, 0.5, 0.0]
        agent.update(s, a, r, ns, done=False)
        max_q_next = 1.0
        expected = ALPHA * (r + GAMMA * max_q_next)
        assert agent.q_table[s, a] == pytest.approx(expected)

    def test_terminal_update_with_existing_q_value(self):
        """When Q-table already has a non-zero value, terminal update moves it toward reward."""
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (0, 2, 1.0, 1)
        agent.q_table[s, a] = 5.0
        agent.update(s, a, r, ns, done=True)
        expected = 5.0 + ALPHA * (r - 5.0)
        assert agent.q_table[s, a] == pytest.approx(expected)

    def test_non_terminal_with_existing_q_value(self):
        """When Q-table already has a non-zero value, non-terminal update moves it toward reward + gamma*max_Q_next."""
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (1, 0, 1.0, 2)
        agent.q_table[s, a] = 3.0
        agent.q_table[ns, :] = [0.5, 1.5, 0.8, 0.2]
        agent.update(s, a, r, ns, done=False)
        max_q_next = 1.5
        expected = 3.0 + ALPHA * (r + GAMMA * max_q_next - 3.0)
        assert agent.q_table[s, a] == pytest.approx(expected)

    def test_terminal_convergence_to_reward(self):
        """After many terminal updates with same reward, Q-value converges to the reward."""
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        s, a, r, ns = (0, 1, 1.0, 2)
        for _ in range(200):
            agent.update(s, a, r, ns, done=True)
        assert agent.q_table[s, a] == pytest.approx(r, abs=0.05)

class TestGetGreedyPolicy:

    def test_returns_list(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        policy = agent.get_greedy_policy()
        assert isinstance(policy, list)

    def test_length_equals_n_states(self):
        for ns, na in [(5, 3), (10, 4), (20, 9)]:
            agent = QLearningAgent(ns, na)
            policy = agent.get_greedy_policy()
            assert len(policy) == ns

    def test_elements_are_valid_actions(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        policy = agent.get_greedy_policy()
        for action in policy:
            assert 0 <= action < N_ACTIONS

    def test_learns_nontrivial_policy(self):
        """After training, the greedy policy maps each state to the action with highest learned Q-value."""
        agent = QLearningAgent(3, 3)
        agent.q_table[0] = [10.0, 0.0, 0.0]
        agent.q_table[1] = [0.0, 0.0, 7.0]
        agent.q_table[2] = [0.0, 3.0, 3.0]
        policy = agent.get_greedy_policy()
        assert policy == [0, 2, 1]

    def test_tie_breaks_lowest_index(self):
        agent = QLearningAgent(2, 4)
        agent.q_table[0] = [5.0, 5.0, 5.0, 5.0]
        agent.q_table[1] = [0.0, 5.0, 0.0, 5.0]
        policy = agent.get_greedy_policy()
        assert policy == [0, 1]

    def test_not_numpy_array(self):
        agent = QLearningAgent(N_STATES, N_ACTIONS)
        policy = agent.get_greedy_policy()
        assert not isinstance(policy, np.ndarray)

    def test_elements_are_python_ints(self):
        agent = QLearningAgent(2, 3)
        policy = agent.get_greedy_policy()
        for item in policy:
            assert type(item) is int

    def test_policy_reflects_updates(self):
        """After Q-table updates, the greedy policy reflects the learned action preference."""
        agent = QLearningAgent(2, 3)
        agent.update(0, 1, 10.0, 1, done=True)
        agent.update(1, 2, 5.0, 0, done=True)
        policy = agent.get_greedy_policy()
        assert policy[0] == 1
        assert policy[1] == 2
