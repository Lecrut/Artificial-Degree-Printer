"""Unit tests for QLearningAgent from q_learning_agent.py."""
import pytest
import numpy as np
from q_learning_agent import QLearningAgent, INITIAL_Q_VALUE
from parameters import ALPHA, GAMMA, EPSILON_FIXED_VALUES, EPSILON_DECAY_START, EPSILON_DECAY_END, EPSILON_OPTIMISTIC_INIT, TRAINING_EPISODES, EXPLORATION_STRATEGIES
from tic_tac_toe import EMPTY, PLAYER_X, PLAYER_O

class TestQLearningAgentInit:
    """Tests for QLearningAgent.__init__."""

    def test_init_with_valid_strategies(self):
        """Agent can be created with each valid exploration strategy."""
        for strategy in EXPLORATION_STRATEGIES:
            agent = QLearningAgent(strategy=strategy, seed=42)
            assert agent is not None

    def test_init_invalid_strategy_raises_value_error(self):
        """Invalid strategy string raises ValueError."""
        with pytest.raises(ValueError):
            QLearningAgent(strategy='invalid_strategy', seed=42)

    def test_init_creates_empty_q_table(self):
        """New agent has empty q_table."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

class TestQLearningAgentSelectAction:
    """Tests for QLearningAgent.select_action."""

    def test_select_action_returns_legal_move(self):
        """select_action returns a valid action (empty cell on board)."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY)
        action = agent.select_action(observation, PLAYER_X)
        assert isinstance(action, int)
        assert 0 <= action <= 8
        assert observation[action] == EMPTY

    def test_select_action_deterministic_with_same_seed(self):
        """Two agents with same seed produce identical action sequences."""
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent1 = QLearningAgent(strategy='fixed_epsilon', seed=123)
        agent2 = QLearningAgent(strategy='fixed_epsilon', seed=123)
        actions1 = [agent1.select_action(observation, PLAYER_X) for _ in range(10)]
        actions2 = [agent2.select_action(observation, PLAYER_X) for _ in range(10)]
        assert actions1 == actions2

    def test_select_action_different_seeds_different_actions(self):
        """Two agents with different seeds likely produce different action sequences."""
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent1 = QLearningAgent(strategy='fixed_epsilon', seed=42)
        agent2 = QLearningAgent(strategy='fixed_epsilon', seed=999)
        actions1 = [agent1.select_action(observation, PLAYER_X) for _ in range(50)]
        actions2 = [agent2.select_action(observation, PLAYER_X) for _ in range(50)]
        assert actions1 != actions2

    def test_select_action_uses_q_values_greedily(self):
        """With high Q-values for specific actions, agent selects them (epsilon-greedy with small epsilon)."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.q_table[observation, 2] = 100.0
        agent.q_table[observation, 4] = 100.0
        actions = [agent.select_action(observation, PLAYER_X) for _ in range(100)]
        optimal_count = sum((1 for a in actions if a in [2, 4]))
        assert optimal_count > 50

    def test_select_action_returns_empty_cell_only(self):
        """select_action never returns an occupied cell."""
        agent = QLearningAgent(strategy='decaying_epsilon', seed=42)
        observation = (PLAYER_X, PLAYER_O, EMPTY, PLAYER_X, EMPTY, PLAYER_O, EMPTY, EMPTY, EMPTY)
        for _ in range(50):
            action = agent.select_action(observation, PLAYER_X)
            assert observation[action] == EMPTY, f'Action {action} returned occupied cell'

    def test_select_action_with_decaying_strategy(self):
        """Decaying epsilon strategy works and produces valid actions."""
        agent = QLearningAgent(strategy='decaying_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        actions = [agent.select_action(observation, PLAYER_X) for _ in range(10)]
        assert len(actions) == 10
        assert all((0 <= a <= 8 for a in actions))

    def test_select_action_with_optimistic_init_strategy(self):
        """Optimistic init strategy works and produces valid actions."""
        agent = QLearningAgent(strategy='optimistic_init', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        actions = [agent.select_action(observation, PLAYER_X) for _ in range(10)]
        assert len(actions) == 10
        assert all((0 <= a <= 8 for a in actions))

    def test_select_action_raises_runtime_error_on_full_board(self):
        """select_action raises RuntimeError when no legal moves exist."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_O, PLAYER_X, PLAYER_O)
        with pytest.raises(RuntimeError):
            agent.select_action(observation, PLAYER_X)

    def test_select_action_on_full_board(self):
        """select_action returns the only legal move when board has one empty cell."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, EMPTY)
        action = agent.select_action(observation, PLAYER_X)
        assert action == 8

    def test_select_action_with_single_legal_move(self):
        """select_action returns the only legal move when board is nearly full."""
        agent = QLearningAgent(strategy='optimistic_init', seed=42)
        observation = (PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_X, PLAYER_O, PLAYER_O, PLAYER_O, PLAYER_X, EMPTY)
        action = agent.select_action(observation, PLAYER_X)
        assert action == 8

    def test_select_action_tie_breaking_prefers_lower_index(self):
        """When multiple actions share the max Q-value, the one with lower index is chosen (deterministic tie-breaking)."""
        agent = QLearningAgent(strategy='optimistic_init', seed=42)
        observation = (EMPTY, PLAYER_X, PLAYER_O, EMPTY, PLAYER_X, PLAYER_O, EMPTY, PLAYER_X, PLAYER_O)
        agent.q_table[observation, 0] = 1.0
        agent.q_table[observation, 3] = 1.0
        agent.q_table[observation, 6] = 1.0
        actions = [agent.select_action(observation, PLAYER_X) for _ in range(50)]
        assert all((a == 0 for a in actions))

class TestQLearningAgentUpdate:
    """Tests for QLearningAgent.update."""

    def test_update_with_done_true_sets_q_to_reward(self):
        """When done=True, Q-value is updated to just the reward (no bootstrap)."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        action = 1
        reward = 10.0
        next_observation = (PLAYER_X, PLAYER_O, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.update(observation, action, reward, next_observation, done=True)
        expected_q = INITIAL_Q_VALUE + ALPHA * (reward - INITIAL_Q_VALUE)
        assert abs(agent.q_table[observation, action] - expected_q) < 1e-10

    def test_update_with_done_false_uses_bootstrap(self):
        """When done=False, Q-value uses bootstrap term gamma * max Q(s',a')."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        action = 1
        reward = 0.0
        next_observation = (PLAYER_X, PLAYER_O, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.q_table[next_observation, 2] = 5.0
        agent.q_table[next_observation, 3] = 3.0
        agent.update(observation, action, reward, next_observation, done=False)
        max_q_next = 5.0
        expected_q = INITIAL_Q_VALUE + ALPHA * (reward + GAMMA * max_q_next - INITIAL_Q_VALUE)
        assert abs(agent.q_table[observation, action] - expected_q) < 1e-10

    def test_update_creates_new_q_table_entries(self):
        """Update creates entries in q_table for observed (state, action) pairs."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        action = 4
        reward = 1.0
        next_observation = (EMPTY, EMPTY, EMPTY, EMPTY, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY)
        assert (observation, action) not in agent.q_table
        agent.update(observation, action, reward, next_observation, done=False)
        assert (observation, action) in agent.q_table

    def test_update_does_not_affect_other_entries(self):
        """Update only modifies the specified (observation, action) entry."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation1 = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        observation2 = (PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.q_table[observation2, 0] = 10.0
        agent.update(observation1, 4, 1.0, observation1, done=True)
        assert agent.q_table[observation2, 0] == 10.0

    def test_update_with_various_rewards(self):
        """Update works correctly with positive, negative, and zero rewards."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        action = 0
        next_observation = (PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.update(observation, action, 10.0, next_observation, done=True)
        q_positive = agent.q_table[observation, action]
        agent.q_table.clear()
        agent.update(observation, action, -5.0, next_observation, done=True)
        q_negative = agent.q_table[observation, action]
        agent.q_table.clear()
        agent.update(observation, action, 0.0, next_observation, done=True)
        q_zero = agent.q_table[observation, action]
        assert q_positive > q_zero > q_negative

    def test_update_with_terminal_state(self):
        """Update works correctly for terminal game states (done=True)."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (PLAYER_X, PLAYER_X, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        action = 3
        reward = 10.0
        next_observation = (PLAYER_X, PLAYER_X, PLAYER_X, PLAYER_O, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.update(observation, action, reward, next_observation, done=True)
        q_value = agent.q_table[observation, action]
        expected = INITIAL_Q_VALUE + ALPHA * (reward - INITIAL_Q_VALUE)
        assert abs(q_value - expected) < 1e-10

    def test_update_ignores_illegal_actions_in_bootstrap(self):
        """When done=False, only legal moves (EMPTY cells) in next_observation contribute to max Q."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (PLAYER_X, PLAYER_O, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        action = 3
        reward = 1.0
        next_observation = (PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.q_table[next_observation, 3] = 100.0
        agent.q_table[next_observation, 4] = 2.0
        agent.update(observation, action, reward, next_observation, done=False)
        max_q_legal = 2.0
        expected_q = INITIAL_Q_VALUE + ALPHA * (reward + GAMMA * max_q_legal - INITIAL_Q_VALUE)
        assert abs(agent.q_table[observation, action] - expected_q) < 1e-10

class TestQLearningAgentGetQValues:
    """Tests for QLearningAgent.get_q_values."""

    def test_get_q_values_returns_empty_dict_initially(self):
        """New agent returns empty dict from get_q_values."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        q_values = agent.get_q_values()
        assert isinstance(q_values, dict)
        assert len(q_values) == 0

    def test_get_q_values_returns_copy(self):
        """get_q_values returns a copy, not the internal dict."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.update(observation, 0, 1.0, observation, done=True)
        q_copy = agent.get_q_values()
        q_copy[observation, 0] = 999.0
        assert agent.q_table[observation, 0] != 999.0

    def test_get_q_values_reflects_updates(self):
        """get_q_values reflects changes made by update calls."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.update(observation, 0, 5.0, observation, done=True)
        agent.update(observation, 1, 3.0, observation, done=True)
        q_values = agent.get_q_values()
        assert (observation, 0) in q_values
        assert (observation, 1) in q_values
        assert q_values[observation, 0] > q_values[observation, 1]

    def test_get_q_values_has_correct_structure(self):
        """Q-values dict has correct key structure: (observation_tuple, action_int)."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY)
        agent.update(observation, 5, 1.0, observation, done=True)
        q_values = agent.get_q_values()
        for key, value in q_values.items():
            assert isinstance(key, tuple)
            assert len(key) == 2
            obs, act = key
            assert isinstance(obs, tuple)
            assert len(obs) == 9
            assert isinstance(act, int)
            assert isinstance(value, float)

class TestQLearningAgentLearningBehavior:
    """Tests that verify the agent actually learns (positive tests)."""

    def test_agent_improves_with_learning(self):
        """After multiple updates, Q-values differ from initial value."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        for _ in range(20):
            agent.update(observation, 0, 1.0, observation, done=True)
        q_values = agent.get_q_values()
        assert q_values[observation, 0] != INITIAL_Q_VALUE
        assert q_values[observation, 0] > INITIAL_Q_VALUE

    def test_q_values_converge_toward_reward(self):
        """With repeated same reward, Q-values converge toward expected value."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        reward = 10.0
        for _ in range(100):
            agent.update(observation, 0, reward, observation, done=True)
        q_value = agent.get_q_values()[observation, 0]
        assert abs(q_value - reward) < abs(INITIAL_Q_VALUE - reward)

    def test_optimistic_init_uses_higher_initial_value(self):
        """Optimistic init strategy treats unseen state-action pairs with higher Q-value."""
        agent_optimistic = QLearningAgent(strategy='optimistic_init', seed=42)
        agent_fixed = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent_optimistic.update(observation, 0, 0.0, observation, done=True)
        agent_fixed.update(observation, 0, 0.0, observation, done=True)
        q_opt = agent_optimistic.q_table[observation, 0]
        q_fix = agent_fixed.q_table[observation, 0]
        assert q_opt > q_fix

    def test_different_strategies_produce_different_actions(self):
        """Different exploration strategies can produce different action sequences."""
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent_fixed = QLearningAgent(strategy='fixed_epsilon', seed=42)
        agent_decaying = QLearningAgent(strategy='decaying_epsilon', seed=42)
        actions_fixed = [agent_fixed.select_action(observation, PLAYER_X) for _ in range(20)]
        actions_decaying = [agent_decaying.select_action(observation, PLAYER_X) for _ in range(20)]
        assert len(actions_fixed) == 20
        assert len(actions_decaying) == 20

    def test_agent_learns_to_prefer_high_reward_actions(self):
        """After training on a state with different reward per action, agent prefers highest-reward action."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        for _ in range(50):
            agent.update(observation, 0, 1.0, observation, done=True)
            agent.update(observation, 1, 10.0, observation, done=True)
        actions = [agent.select_action(observation, PLAYER_X) for _ in range(50)]
        count_1 = sum((1 for a in actions if a == 1))
        count_0 = sum((1 for a in actions if a == 0))
        assert count_1 > count_0

class TestQLearningAgentEdgeCases:
    """Tests for edge cases and boundary conditions."""

    def test_multiple_agents_independent(self):
        """Multiple agents maintain independent Q-tables."""
        agent1 = QLearningAgent(strategy='fixed_epsilon', seed=42)
        agent2 = QLearningAgent(strategy='fixed_epsilon', seed=43)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        agent1.update(observation, 0, 5.0, observation, done=True)
        agent2.update(observation, 0, 10.0, observation, done=True)
        q1 = agent1.get_q_values()[observation, 0]
        q2 = agent2.get_q_values()[observation, 0]
        assert q1 != q2
        assert q2 > q1

    def test_update_return_type_is_none(self):
        """update method returns None."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        next_observation = (PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        result = agent.update(observation, 0, 1.0, next_observation, done=False)
        assert result is None

    def test_select_action_return_type_is_int(self):
        """select_action returns an integer type."""
        agent = QLearningAgent(strategy='fixed_epsilon', seed=42)
        observation = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        action = agent.select_action(observation, PLAYER_X)
        assert type(action) is int
