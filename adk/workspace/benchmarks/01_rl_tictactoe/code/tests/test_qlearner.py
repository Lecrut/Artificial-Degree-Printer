import numpy as np
import pytest
from qlearner import QLearningAgent
import params

class TestQLearningAgentInit:

    def test_init_stores_params(self):
        """Test that __init__ correctly stores board_size, alpha, and gamma."""
        board_size = 3
        alpha = 0.1
        gamma = 0.95
        agent = QLearningAgent(board_size, alpha, gamma)
        assert agent.board_size == board_size
        assert agent.alpha == alpha
        assert agent.gamma == gamma
        assert agent.epsilon == 1.0
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

    def test_init_creates_empty_q_table(self):
        """Test that __init__ creates an empty q_table."""
        agent = QLearningAgent(params.BOARD_SIZE, params.ALPHA, params.GAMMA)
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

class TestQLearningAgentSetEpsilon:

    def test_set_epsilon_updates_attribute(self):
        """Test that set_epsilon updates the epsilon attribute."""
        agent = QLearningAgent(3, 0.1, 0.95)
        assert agent.epsilon == 1.0
        agent.set_epsilon(0.5)
        assert agent.epsilon == 0.5
        agent.set_epsilon(0.0)
        assert agent.epsilon == 0.0

class TestQLearningAgentAct:

    def test_act_returns_valid_action_index(self):
        """Test that act returns an integer within the valid action space."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        available = [4]
        action = agent.act(state, available)
        assert isinstance(action, int)
        assert action in available

    def test_act_respects_available_actions_with_no_q_data(self):
        """Test that act only returns actions present in available_actions when Q-table is empty."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.set_epsilon(0.0)
        available = [2, 4]
        action = agent.act(state, available)
        assert action in available

    def test_act_exploration_returns_valid_action(self):
        """Test that exploration returns a valid action from the available list."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        available = [0, 8]
        for _ in range(10):
            action = agent.act(state, available)
            assert action in available

    def test_act_exploitation_selects_max_q(self):
        """Test that exploitation logic selects the max Q-value action."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.q_table[state] = {0: 1.0, 4: 10.0}
        agent.set_epsilon(0.0)
        available = [0, 4]
        action = agent.act(state, available)
        assert action == 4

    def test_act_tie_breaking_smallest_index(self):
        """Test that ties are broken by selecting the smallest action index during exploitation."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.q_table[state] = {0: -1.0, 2: 5.0, 4: 5.0}
        agent.set_epsilon(0.0)
        available = [2, 4]
        action = agent.act(state, available)
        assert action == 2

class TestQLearningAgentUpdate:

    def test_update_adds_new_state(self):
        """Test that update adds a new state to the Q-table."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '111111111'
        next_state = '000000000'
        agent.update(state, 4, 1.0, next_state)
        assert state in agent.q_table
        assert 4 in agent.q_table[state]

    def test_update_initializes_missing_actions_to_zero(self):
        """Test that accessing a missing action initializes it to 0.0 before update."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.update(state, 5, 1.0, state)
        assert agent.q_table[state][5] == pytest.approx(0.1 * 1.0)

    def test_update_applies_q_formula_correctly(self):
        """Test the specific Q-learning update formula."""
        agent = QLearningAgent(3, 0.2, 0.9)
        state = '111111111'
        next_state = '222222222'
        agent.q_table[state] = {0: 1.0}
        agent.q_table[next_state] = {0: 10.0, 1: -5.0}
        action = 0
        reward = 2.0
        agent.update(state, action, reward, next_state)
        assert agent.q_table[state][action] == pytest.approx(3.0)

    def test_update_handles_missing_next_state_max(self):
        """Test update when next state has no Q-values (max is 0)."""
        agent = QLearningAgent(3, 0.1, 0.95)
        s1 = '111111111'
        s2 = '222222222'
        agent.q_table[s1] = {0: 0.0}
        agent.update(s1, 0, 0.5, s2)
        assert agent.q_table[s1][0] == pytest.approx(0.05)

class TestQLearningAgentGetQValues:

    def test_get_q_values_returns_dict(self):
        """Test that get_q_values returns a dictionary."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        q_vals = agent.get_q_values(state)
        assert isinstance(q_vals, dict)

    def test_get_q_values_empty_state_returns_zeros_for_all_actions(self):
        """Test that get_q_values for unknown state returns zeros for all valid actions (0 to board_size**2 - 1)."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        q_vals = agent.get_q_values(state)
        assert len(q_vals) == 3 ** 2
        for k in range(9):
            assert k in q_vals
            assert q_vals[k] == pytest.approx(0.0)

    def test_get_q_values_existing_state(self):
        """Test that get_q_values returns correct values for known state."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '111111111'
        agent.q_table[state] = {2: 5.0}
        q_vals = agent.get_q_values(state)
        assert q_vals[2] == pytest.approx(5.0)
        for k, v in q_vals.items():
            if k != 2:
                assert v == pytest.approx(0.0)

class TestQLearningAgentGetNormalizedQValues:

    def test_normalized_empty_table(self):
        """Test that normalized Q-values is 0.0 for empty table."""
        agent = QLearningAgent(3, 0.1, 0.95)
        norm = agent.get_normalized_q_values()
        assert isinstance(norm, float)
        assert norm == pytest.approx(0.0)

    def test_normalized_single_positive(self):
        """Test normalization of a single positive value."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.q_table[state] = {0: 10.0}
        norm = agent.get_normalized_q_values()
        assert isinstance(norm, float)
        assert norm == pytest.approx(1.0)

    def test_normalized_single_negative(self):
        """Test normalization of a single negative value."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.q_table[state] = {0: -20.0}
        norm = agent.get_normalized_q_values()
        assert isinstance(norm, float)
        assert norm == pytest.approx(-1.0)

    def test_normalized_mixed_values(self):
        """Test normalization with mixed values."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state1 = '000000000'
        state2 = '111111111'
        agent.q_table[state1] = {0: 10.0}
        agent.q_table[state2] = {0: -10.0}
        norm = agent.get_normalized_q_values()
        assert isinstance(norm, float)
        assert norm == pytest.approx(0.0)

    def test_normalized_zero_max(self):
        """Test normalization when max abs is 0."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.q_table[state] = {0: 0.0}
        norm = agent.get_normalized_q_values()
        assert norm == 0.0

class TestQLearningAgentGetCurrentPolicy:

    def test_policy_returns_dict(self):
        """Test that get_current_policy returns a dictionary."""
        agent = QLearningAgent(3, 0.1, 0.95)
        policy = agent.get_current_policy()
        assert isinstance(policy, dict)

    def test_policy_derives_greedy_action(self):
        """Test that policy selects the action with max Q-value."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.q_table[state] = {0: -5.0, 1: -2.0, 2: 10.0}
        policy = agent.get_current_policy()
        assert policy[state] == 2

    def test_policy_tie_breaking_smallest_index(self):
        """Test that ties are broken by selecting the smallest action index."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state = '000000000'
        agent.q_table[state] = {0: -1.0, 2: 5.0, 4: 5.0}
        policy = agent.get_current_policy()
        assert policy[state] == 2

    def test_policy_only_contains_present_states(self):
        """Test that policy only contains states present in q_table."""
        agent = QLearningAgent(3, 0.1, 0.95)
        state1 = '000000000'
        state2 = '111111111'
        agent.q_table[state1] = {0: 1.0}
        policy = agent.get_current_policy()
        assert len(policy) == 1
        assert state1 in policy
        assert state2 not in policy
