import pytest
from q_learning_agent import (
    QLearningAgent,
    DEFAULT_LEARNING_RATE,
    DEFAULT_EPSILON,
    DEFAULT_GAMMA,
    INITIAL_Q_VALUE,
)

EMPTY_BOARD = (0, 0, 0, 0, 0, 0, 0, 0, 0)
PARTIAL_BOARD = (1, 2, 0, 0, 1, 0, 2, 0, 0)
NEAR_FULL = (1, 2, 1, 2, 1, 2, 2, 0, 0)
ALL_EMPTY_ACTIONS = list(range(9))
PARTIAL_ACTIONS = [2, 4, 5, 7, 8]
NEAR_FULL_ACTIONS = [7, 8]


class TestConstants:

    def test_default_learning_rate_positive(self):
        assert isinstance(DEFAULT_LEARNING_RATE, float)
        assert DEFAULT_LEARNING_RATE > 0

    def test_default_epsilon_positive(self):
        assert isinstance(DEFAULT_EPSILON, float)
        assert DEFAULT_EPSILON > 0

    def test_default_gamma_in_unit_interval(self):
        assert isinstance(DEFAULT_GAMMA, float)
        assert 0 < DEFAULT_GAMMA <= 1

    def test_initial_q_value_is_zero(self):
        assert INITIAL_Q_VALUE == pytest.approx(0.0)


class TestInit:

    def test_stores_hyperparameters(self):
        agent = QLearningAgent(learning_rate=0.2, epsilon=0.3, gamma=0.8, seed=123)
        assert agent.learning_rate == pytest.approx(0.2)
        assert agent.epsilon == pytest.approx(0.3)
        assert agent.gamma == pytest.approx(0.8)

    def test_default_hyperparameters(self):
        agent = QLearningAgent()
        assert agent.learning_rate == pytest.approx(DEFAULT_LEARNING_RATE)
        assert agent.epsilon == pytest.approx(DEFAULT_EPSILON)
        assert agent.gamma == pytest.approx(DEFAULT_GAMMA)

    def test_q_table_starts_empty(self):
        agent = QLearningAgent()
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

    def test_q_table_not_shared_between_instances(self):
        a1 = QLearningAgent(seed=1)
        a2 = QLearningAgent(seed=2)
        a1.update(EMPTY_BOARD, 0, 1.0, EMPTY_BOARD, False)
        assert len(a1.q_table) > 0
        assert len(a2.q_table) == 0

    def test_same_seed_same_actions(self):
        a1 = QLearningAgent(seed=7)
        a2 = QLearningAgent(seed=7)
        a1.epsilon = 1.0
        a2.epsilon = 1.0
        actions1 = [a1.select_action(EMPTY_BOARD, ALL_EMPTY_ACTIONS) for _ in range(20)]
        actions2 = [a2.select_action(EMPTY_BOARD, ALL_EMPTY_ACTIONS) for _ in range(20)]
        assert actions1 == actions2

    def test_different_seed_different_actions(self):
        a1 = QLearningAgent(seed=1)
        a2 = QLearningAgent(seed=99)
        a1.epsilon = 1.0
        a2.epsilon = 1.0
        actions1 = [a1.select_action(EMPTY_BOARD, ALL_EMPTY_ACTIONS) for _ in range(50)]
        actions2 = [a2.select_action(EMPTY_BOARD, ALL_EMPTY_ACTIONS) for _ in range(50)]
        assert actions1 != actions2


class TestReset:

    def test_reset_clears_q_table(self):
        agent = QLearningAgent()
        agent.update(EMPTY_BOARD, 0, 1.0, EMPTY_BOARD, False)
        assert len(agent.q_table) > 0
        agent.reset()
        assert len(agent.q_table) == 0

    def test_reset_preserves_hyperparameters(self):
        agent = QLearningAgent(learning_rate=0.5, epsilon=0.3, gamma=0.7, seed=42)
        agent.reset()
        assert agent.learning_rate == pytest.approx(0.5)
        assert agent.epsilon == pytest.approx(0.3)
        assert agent.gamma == pytest.approx(0.7)


class TestSelectAction:

    def test_returns_valid_action(self):
        agent = QLearningAgent()
        action = agent.select_action(EMPTY_BOARD, ALL_EMPTY_ACTIONS)
        assert isinstance(action, int)
        assert action in ALL_EMPTY_ACTIONS

    def test_action_from_partial_board(self):
        agent = QLearningAgent()
        action = agent.select_action(PARTIAL_BOARD, PARTIAL_ACTIONS)
        assert action in PARTIAL_ACTIONS

    def test_action_only_from_valid_actions(self):
        agent = QLearningAgent()
        for _ in range(50):
            action = agent.select_action(PARTIAL_BOARD, PARTIAL_ACTIONS)
            assert action in PARTIAL_ACTIONS

    def test_epsilon_one_explores_randomly(self):
        agent = QLearningAgent(epsilon=1.0)
        actions = set()
        for _ in range(200):
            actions.add(agent.select_action(NEAR_FULL, NEAR_FULL_ACTIONS))
        assert actions == {7, 8}

    def test_epsilon_zero_is_greedy(self):
        agent = QLearningAgent(epsilon=0.0)
        board = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.q_table[board, 2] = 1.0
        agent.q_table[board, 4] = 1.0
        agent.q_table[board, 5] = 0.5
        agent.q_table[board, 7] = 0.1
        agent.q_table[board, 8] = 0.0
        for _ in range(20):
            assert agent.select_action(board, valid) in {2, 4}

    def test_exploration_covers_all_valid_actions(self):
        agent = QLearningAgent(epsilon=1.0)
        actions = set()
        for _ in range(300):
            actions.add(agent.select_action(EMPTY_BOARD, ALL_EMPTY_ACTIONS))
        assert actions == set(range(9))

    def test_uses_internal_rng(self):
        agent = QLearningAgent(epsilon=1.0, seed=5)
        state = EMPTY_BOARD
        actions = []
        for _ in range(10):
            actions.append(agent.select_action(state, ALL_EMPTY_ACTIONS))
        agent2 = QLearningAgent(epsilon=1.0, seed=5)
        actions2 = []
        for _ in range(10):
            actions2.append(agent2.select_action(state, ALL_EMPTY_ACTIONS))
        assert actions == actions2

    def test_select_action_learns_preferred_action(self):
        """Positive test: with epsilon=0 after learning, agent picks best action."""
        agent = QLearningAgent(epsilon=0.0)
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.q_table[state, 2] = 5.0
        agent.q_table[state, 5] = 0.1
        action = agent.select_action(state, valid)
        assert action == 2

    def test_respects_subset_of_valid_actions(self):
        """Agent only ever picks from the provided valid_actions, not all empty cells."""
        agent = QLearningAgent(epsilon=0.0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        valid = [0, 1, 2]
        agent.q_table[state, 0] = 1.0
        agent.q_table[state, 1] = 2.0
        agent.q_table[state, 2] = 3.0
        for _ in range(10):
            assert agent.select_action(state, valid) == 2

    def test_unvisited_actions_use_initial_q_value(self):
        """When no valid action has a Q-table entry, all tie at INITIAL_Q_VALUE."""
        agent = QLearningAgent(epsilon=1.0, seed=42)
        actions = set()
        for _ in range(100):
            actions.add(agent.select_action(EMPTY_BOARD, ALL_EMPTY_ACTIONS))
        assert actions == set(range(9))


class TestUpdate:

    def test_terminal_update_with_zero_q(self):
        agent = QLearningAgent(learning_rate=0.1)
        state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        agent.update(state, 5, 1.0, EMPTY_BOARD, True)
        expected = INITIAL_Q_VALUE + 0.1 * (1.0 - INITIAL_Q_VALUE)
        assert agent.q_table[state, 5] == pytest.approx(expected)

    def test_terminal_update_with_nonzero_q(self):
        agent = QLearningAgent(learning_rate=0.2)
        state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        agent.q_table[state, 5] = 0.5
        agent.update(state, 5, 1.0, EMPTY_BOARD, True)
        expected = 0.5 + 0.2 * (1.0 - 0.5)
        assert agent.q_table[state, 5] == pytest.approx(expected)

    def test_terminal_update_negative_reward(self):
        agent = QLearningAgent(learning_rate=0.1)
        state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        agent.update(state, 5, -1.0, EMPTY_BOARD, True)
        expected = INITIAL_Q_VALUE + 0.1 * (-1.0 - INITIAL_Q_VALUE)
        assert agent.q_table[state, 5] == pytest.approx(expected)
        assert agent.q_table[state, 5] < 0

    def test_non_terminal_update_computes_max(self):
        agent = QLearningAgent(learning_rate=0.1, gamma=0.9)
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        next_state = (1, 2, 1, 0, 1, 0, 2, 0, 0)
        agent.q_table[next_state, 3] = 1.0
        agent.q_table[next_state, 4] = 2.0
        agent.update(state, 2, 0.0, next_state, False)
        expected = INITIAL_Q_VALUE + 0.1 * (0.0 + 0.9 * 2.0 - INITIAL_Q_VALUE)
        assert agent.q_table[state, 2] == pytest.approx(expected)

    def test_non_terminal_all_unvisited_defaults_to_zero(self):
        agent = QLearningAgent(learning_rate=0.1, gamma=0.9)
        state = EMPTY_BOARD
        next_state = (1, 2, 1, 2, 1, 2, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, False)
        expected = INITIAL_Q_VALUE + 0.1 * (1.0 + 0.9 * INITIAL_Q_VALUE - INITIAL_Q_VALUE)
        assert agent.q_table[state, 0] == pytest.approx(expected)

    def test_update_creates_q_table_entry(self):
        agent = QLearningAgent()
        state = (1, 2, 1, 2, 1, 2, 2, 0, 0)
        assert (state, 7) not in agent.q_table
        agent.update(state, 7, 1.0, state, True)
        assert (state, 7) in agent.q_table

    def test_update_modifies_q_table_in_place(self):
        agent = QLearningAgent()
        table = agent.q_table
        state = (1, 2, 1, 2, 1, 2, 2, 0, 0)
        agent.update(state, 7, 1.0, state, True)
        assert agent.q_table is table

    def test_returns_none(self):
        agent = QLearningAgent()
        result = agent.update(EMPTY_BOARD, 0, 1.0, EMPTY_BOARD, True)
        assert result is None

    def test_learning_increases_q_toward_reward(self):
        """Positive test: repeated positive rewards increase Q-value."""
        agent = QLearningAgent(learning_rate=0.5)
        state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        agent.update(state, 5, 1.0, state, True)
        v1 = agent.q_table[state, 5]
        assert v1 > INITIAL_Q_VALUE
        agent.update(state, 5, 1.0, state, True)
        v2 = agent.q_table[state, 5]
        assert v2 > v1

    def test_terminal_ignores_next_state_max(self):
        """When done=True, max over next_state is treated as 0."""
        agent = QLearningAgent(learning_rate=0.1, gamma=0.9)
        state = (1, 2, 1, 0, 1, 0, 2, 0, 0)
        next_state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        agent.q_table[next_state, 3] = 10.0
        agent.q_table[next_state, 5] = 20.0
        agent.update(state, 3, 1.0, next_state, True)
        expected = INITIAL_Q_VALUE + 0.1 * (1.0 - INITIAL_Q_VALUE)
        assert agent.q_table[state, 3] == pytest.approx(expected)

    def test_non_terminal_uses_gamma_discount(self):
        """Positive test: gamma correctly discounts future value in non-terminal update."""
        agent_a = QLearningAgent(learning_rate=0.5, gamma=0.9)
        agent_b = QLearningAgent(learning_rate=0.5, gamma=0.1)
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        next_state = (1, 2, 1, 0, 1, 0, 2, 0, 0)
        for ag in (agent_a, agent_b):
            ag.q_table[next_state, 3] = 10.0
        agent_a.update(state, 2, 0.0, next_state, False)
        agent_b.update(state, 2, 0.0, next_state, False)
        assert agent_a.q_table[state, 2] > agent_b.q_table[state, 2]


class TestGreedyPolicy:

    def test_returns_highest_q_action(self):
        agent = QLearningAgent()
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.q_table[state, 2] = 1.0
        agent.q_table[state, 4] = 5.0
        agent.q_table[state, 5] = 6.0
        agent.q_table[state, 7] = 0.5
        agent.q_table[state, 8] = 0.1
        assert agent.greedy_policy(state, valid) == 5

    def test_deterministic_does_not_use_rng(self):
        agent = QLearningAgent(epsilon=1.0, seed=10)
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.q_table[state, 2] = 1.0
        agent.q_table[state, 5] = 3.0
        results = [agent.greedy_policy(state, valid) for _ in range(20)]
        assert all(r == 5 for r in results)

    def test_tie_returns_lowest_index(self):
        agent = QLearningAgent()
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.q_table[state, 2] = 1.0
        agent.q_table[state, 4] = 1.0
        agent.q_table[state, 5] = 1.0
        assert agent.greedy_policy(state, valid) == 2

    def test_no_entries_returns_lowest_valid_index(self):
        agent = QLearningAgent()
        board = (1, 2, 1, 2, 1, 2, 2, 0, 0)
        valid = [7, 8]
        assert agent.greedy_policy(board, valid) == 7

    def test_returns_int_in_valid_actions(self):
        agent = QLearningAgent()
        valid = [2, 4, 5, 7, 8]
        action = agent.greedy_policy(PARTIAL_BOARD, valid)
        assert isinstance(action, int)
        assert action in valid

    def test_prefers_high_q_over_low_q(self):
        agent = QLearningAgent()
        state = (0, 0, 0, 1, 2, 0, 0, 0, 0)
        valid = [0, 1, 2, 5, 6, 7, 8]
        agent.q_table[state, 0] = 10.0
        agent.q_table[state, 1] = 0.01
        agent.q_table[state, 2] = 0.5
        agent.q_table[state, 5] = 2.0
        agent.q_table[state, 6] = 1.0
        agent.q_table[state, 7] = 3.0
        agent.q_table[state, 8] = 7.0
        assert agent.greedy_policy(state, valid) == 0

    def test_greedy_policy_learns_from_updates(self):
        """Positive test: after training, greedy_policy picks improved action."""
        agent = QLearningAgent(learning_rate=0.5)
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.update(state, 5, 1.0, state, True)
        agent.update(state, 5, 1.0, state, True)
        agent.update(state, 2, 0.0, state, True)
        assert agent.greedy_policy(state, valid) == 5

    def test_only_considers_valid_actions(self):
        """Even if a higher Q exists for an invalid action, it is ignored."""
        agent = QLearningAgent()
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [5, 7]
        agent.q_table[state, 2] = 100.0  # not in valid_actions
        agent.q_table[state, 5] = 1.0
        agent.q_table[state, 7] = 2.0
        assert agent.greedy_policy(state, valid) == 7


class TestGreedyPolicyFn:

    def test_returns_callable(self):
        agent = QLearningAgent()
        fn = agent.greedy_policy_fn()
        assert callable(fn)

    def test_callable_delegates_to_greedy_policy(self):
        agent = QLearningAgent()
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.q_table[state, 2] = 1.0
        agent.q_table[state, 5] = 5.0
        fn = agent.greedy_policy_fn()
        assert fn(state, valid) == agent.greedy_policy(state, valid)

    def test_callable_deterministic(self):
        agent = QLearningAgent(epsilon=1.0, seed=42)
        state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        valid = [5, 7]
        agent.q_table[state, 5] = 3.0
        fn = agent.greedy_policy_fn()
        results = [fn(state, valid) for _ in range(15)]
        assert all(r == 5 for r in results)

    def test_callable_uses_current_q_table(self):
        agent = QLearningAgent()
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        agent.q_table[state, 5] = 1.0
        fn = agent.greedy_policy_fn()
        assert fn(state, valid) == 5
        agent.q_table[state, 2] = 10.0
        assert fn(state, valid) == 2

    def test_fn_after_learning_prefers_winning_move(self):
        """Positive test: after learning, greedy fn picks high-reward action."""
        agent = QLearningAgent(learning_rate=0.5)
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        valid = [2, 4, 5, 7, 8]
        fn = agent.greedy_policy_fn()
        agent.update(state, 5, 1.0, state, True)
        agent.update(state, 5, 1.0, state, True)
        assert fn(state, valid) == 5


class TestQTableType:

    def test_q_table_is_dict(self):
        agent = QLearningAgent()
        assert isinstance(agent.q_table, dict)

    def test_q_table_keys_are_tuples(self):
        agent = QLearningAgent()
        state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        agent.update(state, 5, 1.0, state, True)
        for key in agent.q_table:
            assert isinstance(key, tuple)
            assert len(key) == 2
            assert isinstance(key[0], tuple)
            assert isinstance(key[1], int)

    def test_q_table_values_are_floats(self):
        agent = QLearningAgent()
        state = (1, 2, 1, 2, 1, 0, 2, 0, 0)
        agent.update(state, 5, 1.0, state, True)
        for val in agent.q_table.values():
            assert isinstance(val, float)
