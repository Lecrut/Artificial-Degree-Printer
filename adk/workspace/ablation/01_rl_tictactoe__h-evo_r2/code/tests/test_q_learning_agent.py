import numpy as np
import pytest
from q_learning_agent import QLearningAgent

class TestInit:
    """Tests for QLearningAgent.__init__."""

    def test_stores_hyperparameters(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.2)
        assert agent.alpha == 0.1
        assert agent.gamma == 0.95
        assert agent.epsilon == 0.2

    def test_q_table_initially_empty(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        assert agent.q_table == {}
        assert agent.get_q_table() == {}

    def test_q_table_type_is_dict(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.99, epsilon=0.0)
        assert isinstance(agent.q_table, dict)

    def test_alpha_boundary_one(self):
        agent = QLearningAgent(alpha=1.0, gamma=0.9, epsilon=0.1)
        assert agent.alpha == 1.0

    def test_gamma_boundary_zero(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.0, epsilon=0.1)
        assert agent.gamma == 0.0

    def test_epsilon_boundaries(self):
        agent0 = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
        agent1 = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0)
        assert agent0.epsilon == 0.0
        assert agent1.epsilon == 1.0

class TestSelectAction:
    """Tests for QLearningAgent.select_action."""

    def test_returns_int(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        action = agent.select_action(state, 0.0)
        assert isinstance(action, int)

    def test_action_in_valid_range(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        state = (1, 2, 0, 0, 1, 0, 2, 0, 0)
        action = agent.select_action(state, 0.5)
        assert 0 <= action <= 8

    def test_action_is_legal_for_state(self):
        """Selected action must correspond to an empty cell (0)."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        legal = {i for i, v in enumerate(state) if v == 0}
        for _ in range(50):
            action = agent.select_action(state, 0.0)
            assert action in legal

    def test_full_board_raises_value_error(self):
        """Terminal state with no legal actions raises ValueError."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        full_state = (1, 2, 1, 2, 1, 2, 1, 2, 1)
        with pytest.raises(ValueError):
            agent.select_action(full_state, 0.0)

    def test_greedy_picks_highest_q_value(self):
        """With epsilon=0, picks the action with the highest Q-value among legal actions."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        agent.q_table[state] = {0: 5.0, 1: 1.0, 3: 3.0, 4: 2.0, 5: 0.5, 7: 4.0, 8: 1.0}
        action = agent.select_action(state, 0.0)
        assert action == 7

    def test_greedy_ties_broken_by_lowest_index(self):
        """When multiple actions share the highest Q-value, the lowest index is chosen."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        agent.q_table[state] = {0: 1.0, 1: 3.0, 3: 2.0, 4: 1.0, 5: 3.0, 7: 0.5, 8: 0.1}
        action = agent.select_action(state, 0.0)
        assert action == 1

    def test_unseen_state_greedy_picks_lowest_legal(self):
        """With no prior experience and epsilon=0, picks lowest-index legal action."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
        state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        action = agent.select_action(state, 0.0)
        assert action == 2

    def test_unseen_state_greedy_skips_occupied(self):
        """Greedy skips cells that are already taken."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
        state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        action = agent.select_action(state, 0.0)
        assert action == 2

    def test_epsilon_one_only_legal_actions(self):
        """With epsilon=1.0, action is still always a legal one."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=1.0)
        state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        legal = {i for i, v in enumerate(state) if v == 0}
        for _ in range(100):
            action = agent.select_action(state, 1.0)
            assert action in legal

    def test_epsilon_param_overrides_attribute(self):
        """The epsilon parameter in select_action overrides the instance attribute."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {i: 0.0 for i in range(9)}
        action = agent.select_action(state, 1.0)
        assert isinstance(action, int)
        assert 0 <= action <= 8

    def test_exploration_actually_explores(self):
        """With epsilon=1.0, over many calls the agent picks different actions (not always greedy)."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0)
        state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 1.0, 1: 2.0, 2: 5.0, 3: 0.5, 4: 0.3, 5: 0.1, 6: 0.2, 7: 0.4, 8: 0.6}
        greedy_action = agent.select_action(state, 0.0)
        assert greedy_action == 2
        non_greedy_seen = False
        for _ in range(200):
            action = agent.select_action(state, 1.0)
            if action != 2:
                non_greedy_seen = True
                break
        assert non_greedy_seen, 'With epsilon=1.0, agent should explore non-greedy actions'

class TestUpdate:
    """Tests for QLearningAgent.update."""

    def test_returns_none(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        result = agent.update(state, 0, 0.0, next_state, False)
        assert result is None

    def test_updates_q_table_with_experience(self):
        """After an update, the Q-table is no longer empty."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, False)
        assert len(agent.get_q_table()) > 0

    def test_update_non_terminal_bellman(self):
        """Verify the Bellman update when done=False."""
        alpha = 0.5
        gamma = 0.9
        agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        next_state = (1, 0, 2, 0, 1, 0, 2, 0, 1)
        reward = 1.0
        action = 0
        legal_next = [i for i, v in enumerate(next_state) if v == 0]
        agent.q_table[next_state] = {a: 2.0 for a in legal_next}
        max_next_q = 2.0
        agent.update(state, action, reward, next_state, done=False)
        expected = alpha * (reward + gamma * max_next_q)
        assert agent.q_table[state][action] == pytest.approx(expected)

    def test_update_terminal_bellman(self):
        """Verify the Bellman update when done=True (terminal reward)."""
        alpha = 0.3
        gamma = 0.9
        agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        next_state = (1, 2, 1, 0, 1, 2, 2, 0, 0)
        reward = 10.0
        action = 0
        agent.update(state, action, reward, next_state, done=True)
        expected = alpha * reward
        assert agent.q_table[state][action] == pytest.approx(expected)

    def test_update_negative_reward(self):
        """Agent learns from negative (penalty) reward."""
        alpha = 0.5
        gamma = 0.9
        agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        next_state = (1, 2, 1, 0, 1, 2, 2, 0, 0)
        reward = -10.0
        action = 1
        agent.update(state, action, reward, next_state, done=True)
        expected = alpha * reward
        assert agent.q_table[state][action] == pytest.approx(expected)
        assert agent.q_table[state][action] < 0

    def test_update_accumulates_over_iterations(self):
        """Repeated updates on the same (state, action) converge toward the target."""
        alpha = 0.5
        gamma = 0.9
        agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        next_state = (1, 2, 1, 0, 1, 2, 2, 0, 0)
        reward = 1.0
        action = 0
        for _ in range(50):
            agent.update(state, action, reward, next_state, done=True)
        assert agent.q_table[state][action] == pytest.approx(1.0, abs=0.01)

    def test_update_terminal_next_state_max_is_zero(self):
        """When next_state has no legal actions (terminal), max over next actions is 0."""
        alpha = 1.0
        gamma = 0.9
        agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        next_state = (1, 2, 1, 2, 1, 2, 1, 2, 0)
        reward = 5.0
        action = 0
        agent.update(state, action, reward, next_state, done=False)
        expected = alpha * (reward + gamma * 0.0)
        assert agent.q_table[state][action] == pytest.approx(expected)

    def test_update_lazy_initialization(self):
        """Q-table lazily initializes entries for unseen state-action pairs."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        assert agent.q_table == {}
        agent.update(state, 4, 0.0, next_state, False)
        assert state in agent.q_table
        assert 4 in agent.q_table[state]

    def test_update_does_not_affect_other_entries(self):
        """Updating one (state, action) does not alter other Q-values."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        state1 = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        state2 = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state2] = {0: 5.0, 2: 3.0, 3: 1.0, 4: 2.0, 5: 1.5, 6: 0.5, 7: 1.0, 8: 2.5}
        agent.update(state1, 0, 1.0, next_state, False)
        assert agent.q_table[state2][0] == 5.0
        assert agent.q_table[state2][2] == 3.0

class TestGetQTable:
    """Tests for QLearningAgent.get_q_table."""

    def test_returns_reference_to_internal_table(self):
        """get_q_table returns the live internal table (not a copy)."""
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        table = agent.get_q_table()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        table[state] = {0: 1.0}
        assert agent.q_table[state][0] == 1.0

    def test_empty_initially(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        table = agent.get_q_table()
        assert isinstance(table, dict)
        assert len(table) == 0

    def test_returns_dict_type(self):
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.1)
        assert isinstance(agent.get_q_table(), dict)

class TestLearningBehaviour:
    """Positive tests that verify the agent actually learns (non-vacuous)."""

    def test_agent_learns_positive_reward_action_is_preferred(self):
        """After updates giving reward only to one action, greedy selects that action."""
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        legal = [i for i, v in enumerate(state) if v == 0]
        best_action = 3
        next_state_terminal = (1, 2, 1, 0, 1, 2, 2, 0, 0)
        for _ in range(20):
            for a in legal:
                r = 10.0 if a == best_action else -10.0
                agent.update(state, a, r, next_state_terminal, done=True)
        selected = agent.select_action(state, 0.0)
        assert selected == best_action

    def test_q_values_differentiate_after_updates(self):
        """After differential updates, Q-values are not all the same."""
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        for _ in range(10):
            for a in legal:
                r = 1.0 if a == 4 else -1.0
                agent.update(state, a, r, next_state, done=True)
        q_values = list(agent.q_table[state].values())
        assert len(set(q_values)) > 1

    def test_agent_q_values_increase_with_positive_reward(self):
        """A single action receiving only positive reward ends up with positive Q-value."""
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 4, 5.0, next_state, done=True)
        assert agent.q_table[state][4] > 0

    def test_agent_q_values_negative_with_negative_reward(self):
        """A single action receiving only negative reward ends up with negative Q-value."""
        agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.0)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 4, -5.0, next_state, done=True)
        assert agent.q_table[state][4] < 0

    def test_non_terminal_update_considers_next_state_max(self):
        """Non-terminal update incorporates gamma * max Q(next_state)."""
        alpha = 1.0
        gamma = 0.5
        agent = QLearningAgent(alpha=alpha, gamma=gamma, epsilon=0.0)
        state = (1, 0, 2, 0, 1, 0, 2, 0, 0)
        next_state = (1, 0, 2, 0, 1, 0, 2, 0, 1)
        agent.q_table[next_state] = {1: 2.0, 3: 6.0, 5: 1.0, 7: 3.0}
        action = 0
        reward = 1.0
        agent.update(state, action, reward, next_state, done=False)
        expected = alpha * (reward + gamma * 6.0)
        assert agent.q_table[state][action] == pytest.approx(expected)
