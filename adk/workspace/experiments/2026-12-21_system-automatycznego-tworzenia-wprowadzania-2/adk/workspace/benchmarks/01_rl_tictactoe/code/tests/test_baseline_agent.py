import pytest
import numpy as np
import baseline_agent
from baseline_agent import RandomizedQAgent, BASELINE_EPSILON, DEFAULT_SEED, BASELINE_LEARNING_RATE, BASELINE_GAMMA


def test_constants_have_correct_types_and_values():
    assert BASELINE_EPSILON == 1.0
    assert isinstance(BASELINE_EPSILON, float)
    assert DEFAULT_SEED == 0
    assert isinstance(DEFAULT_SEED, int)
    assert BASELINE_LEARNING_RATE == 0.1
    assert isinstance(BASELINE_LEARNING_RATE, float)
    assert BASELINE_GAMMA == 0.99
    assert isinstance(BASELINE_GAMMA, float)


class TestRandomizedQAgentInit:
    def test_default_attributes(self):
        agent = RandomizedQAgent()
        assert agent.epsilon == BASELINE_EPSILON
        assert agent.learning_rate == BASELINE_LEARNING_RATE
        assert agent.gamma == BASELINE_GAMMA
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

    def test_custom_parameters(self):
        agent = RandomizedQAgent(learning_rate=0.5, gamma=0.8, seed=42)
        assert agent.learning_rate == 0.5
        assert agent.gamma == 0.8
        assert agent.epsilon == BASELINE_EPSILON

    def test_q_table_empty_on_init(self):
        agent = RandomizedQAgent()
        assert agent.q_table == {}


class TestRandomizedQAgentReset:
    def test_reset_clears_q_table(self):
        agent = RandomizedQAgent()
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, state, False)
        assert len(agent.q_table) > 0
        agent.reset()
        assert agent.q_table == {}

    def test_reset_on_fresh_agent_is_noop(self):
        agent = RandomizedQAgent()
        agent.reset()
        assert agent.q_table == {}

    def test_reset_does_not_change_hyperparameters(self):
        agent = RandomizedQAgent(learning_rate=0.3, gamma=0.7)
        agent.reset()
        assert agent.learning_rate == 0.3
        assert agent.gamma == 0.7


class TestSelectAction:
    def test_returns_int_in_valid_range(self):
        agent = RandomizedQAgent(seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        action = agent.select_action(state, list(range(9)))
        assert isinstance(action, int)
        assert 0 <= action < 9

    def test_returns_valid_action_from_empty_cells(self):
        agent = RandomizedQAgent(seed=123)
        state = (1, 1, 0, 1, 1, 0, 1, 1, 0)
        valid_actions = [i for i, v in enumerate(state) if v == 0]
        for _ in range(50):
            action = agent.select_action(state, valid_actions)
            assert state[action] == 0

    def test_raises_runtime_error_on_full_board(self):
        agent = RandomizedQAgent()
        full_board = (1, 2, 1, 2, 1, 2, 1, 2, 1)
        with pytest.raises(RuntimeError):
            agent.select_action(full_board, [])

    def test_deterministic_with_same_seed(self):
        agent1 = RandomizedQAgent(seed=999)
        agent2 = RandomizedQAgent(seed=999)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        valid_actions = list(range(9))
        actions1 = [agent1.select_action(state, valid_actions) for _ in range(10)]
        actions2 = [agent2.select_action(state, valid_actions) for _ in range(10)]
        assert actions1 == actions2

    def test_ignores_q_table_values(self):
        agent = RandomizedQAgent(seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        valid_actions = list(range(9))
        action_counts = {}
        for i in range(100):
            action = agent.select_action(state, valid_actions)
            action_counts[action] = action_counts.get(action, 0) + 1
        assert len(action_counts) > 1

    def test_selects_only_from_empty_cells(self):
        agent = RandomizedQAgent(seed=7)
        state = (1, 0, 2, 0, 0, 0, 2, 0, 0)
        valid_actions = [i for i, v in enumerate(state) if v == 0]
        for _ in range(100):
            action = agent.select_action(state, valid_actions)
            assert action in valid_actions


class TestUpdate:
    def test_q_table_has_entries_after_update(self):
        agent = RandomizedQAgent()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, False)
        assert state in agent.q_table
        assert next_state in agent.q_table

    def test_updates_q_value_correctly(self):
        agent = RandomizedQAgent(learning_rate=0.1, gamma=0.9)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, False)
        assert state in agent.q_table
        assert 0 in agent.q_table[state]
        q_value = agent.q_table[state][0]
        assert q_value > 0.0

    def test_terminal_state_no_bootstrap(self):
        agent = RandomizedQAgent(learning_rate=0.1, gamma=0.9)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 2, 1, 2, 1, 2, 2, 1, 2)
        agent.update(state, 0, 1.0, next_state, True)
        expected_q = agent.learning_rate * 1.0
        assert np.isclose(agent.q_table[state][0], expected_q, rtol=1e-9)

    def test_initializes_q_values_to_zero(self):
        agent = RandomizedQAgent()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 0.5, next_state, False)
        assert state in agent.q_table
        for action_idx in range(9):
            if action_idx in agent.q_table[state]:
                assert isinstance(agent.q_table[state][action_idx], (int, float))

    def test_update_with_positive_reward_increases_q(self):
        agent = RandomizedQAgent(learning_rate=0.1, gamma=0.9)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        initial_q = 0.0
        agent.update(state, 0, 10.0, next_state, False)
        final_q = agent.q_table[state][0]
        assert final_q > initial_q

    def test_update_with_negative_reward_decreases_q(self):
        agent = RandomizedQAgent(learning_rate=0.1, gamma=0.9)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, -10.0, next_state, False)
        final_q = agent.q_table[state][0]
        assert final_q < 0.0


class TestGreedyPolicy:
    def test_returns_int(self):
        agent = RandomizedQAgent()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        valid_actions = list(range(9))
        action = agent.greedy_policy(state, valid_actions)
        assert isinstance(action, int)

    def test_returns_first_valid_action_when_table_empty(self):
        agent = RandomizedQAgent()
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        valid_actions = [i for i, v in enumerate(state) if v == 0]
        action = agent.greedy_policy(state, valid_actions)
        assert action == 1

    def test_raises_runtime_error_on_full_board(self):
        agent = RandomizedQAgent()
        full_board = (1, 2, 1, 2, 1, 2, 1, 2, 1)
        with pytest.raises(RuntimeError):
            agent.greedy_policy(full_board, [])

    def test_returns_highest_q_action(self):
        agent = RandomizedQAgent()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 1.0, 1: 5.0, 2: 2.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0}
        valid_actions = list(range(9))
        action = agent.greedy_policy(state, valid_actions)
        assert action == 1

    def test_tie_breaks_by_smallest_index(self):
        agent = RandomizedQAgent()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 3.0, 1: 3.0, 2: 3.0, 3: 1.0, 4: 1.0, 5: 1.0, 6: 1.0, 7: 1.0, 8: 1.0}
        valid_actions = list(range(9))
        action = agent.greedy_policy(state, valid_actions)
        assert action == 0

    def test_only_considers_valid_actions(self):
        agent = RandomizedQAgent()
        state = (1, 0, 2, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 10.0, 1: 1.0, 2: 10.0, 3: 5.0, 4: 5.0, 5: 5.0, 6: 5.0, 7: 5.0, 8: 5.0}
        valid_actions = [i for i, v in enumerate(state) if v == 0]
        action = agent.greedy_policy(state, valid_actions)
        assert action == 3

    def test_learns_better_action_over_updates(self):
        agent = RandomizedQAgent(learning_rate=0.2, gamma=0.9)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        for _ in range(10):
            agent.update(state, 0, 1.0, next_state, False)
        for _ in range(10):
            agent.update(state, 1, -1.0, next_state, False)
        valid_actions = list(range(9))
        action = agent.greedy_policy(state, valid_actions)
        assert action == 0


class TestGreedyPolicyFn:
    def test_returns_callable(self):
        agent = RandomizedQAgent()
        policy_fn = agent.greedy_policy_fn()
        assert callable(policy_fn)

    def test_callable_has_correct_signature(self):
        agent = RandomizedQAgent()
        policy_fn = agent.greedy_policy_fn()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        valid_actions = list(range(9))
        action = policy_fn(state, valid_actions)
        assert isinstance(action, int)

    def test_reflects_q_table_updates(self):
        agent = RandomizedQAgent()
        policy_fn = agent.greedy_policy_fn()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 1.0, 1: 5.0, 2: 2.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0}
        valid_actions = list(range(9))
        action = policy_fn(state, valid_actions)
        assert action == 1

    def test_propagates_runtime_error(self):
        agent = RandomizedQAgent()
        policy_fn = agent.greedy_policy_fn()
        full_board = (1, 2, 1, 2, 1, 2, 1, 2, 1)
        with pytest.raises(RuntimeError):
            policy_fn(full_board, [])

    def test_shares_q_table_with_agent(self):
        agent = RandomizedQAgent()
        policy_fn = agent.greedy_policy_fn()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, False)
        valid_actions = list(range(9))
        action = policy_fn(state, valid_actions)
        assert isinstance(action, int)
        assert state in agent.q_table
