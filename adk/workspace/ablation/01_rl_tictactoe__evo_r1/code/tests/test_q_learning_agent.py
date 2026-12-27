import pytest
import numpy as np
from q_learning_agent import QLearningAgent, EPSILON_FIXED_0_1, EPSILON_FIXED_0_2
from parameters import EPSILON_START, EPSILON_END, DEFAULT_ALPHA, DEFAULT_GAMMA, TRAINING_EPISODES


class TestQLearningAgentInit:
    """Tests for QLearningAgent.__init__ and declared attributes."""

    def test_default_attributes(self):
        agent = QLearningAgent()
        assert agent.alpha == DEFAULT_ALPHA
        assert agent.gamma == DEFAULT_GAMMA
        assert agent.epsilon_strategy == 'dynamic'
        assert agent.training_episodes == TRAINING_EPISODES
        assert agent.episode_count == 0

    def test_custom_attributes(self):
        agent = QLearningAgent(alpha=0.3, gamma=0.7, epsilon_strategy='fixed_0.1', training_episodes=2000)
        assert agent.alpha == 0.3
        assert agent.gamma == 0.7
        assert agent.epsilon_strategy == 'fixed_0.1'
        assert agent.training_episodes == 2000
        assert agent.episode_count == 0

    def test_q_table_is_empty_dict(self):
        agent = QLearningAgent()
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

    def test_invalid_epsilon_strategy_raises(self):
        with pytest.raises(ValueError):
            QLearningAgent(epsilon_strategy='invalid')

    def test_valid_epsilon_strategies(self):
        for strat in ['fixed_0.1', 'fixed_0.2', 'dynamic']:
            agent = QLearningAgent(epsilon_strategy=strat)
            assert agent.epsilon_strategy == strat

    def test_constants(self):
        assert EPSILON_FIXED_0_1 == 0.1
        assert EPSILON_FIXED_0_2 == 0.2


class TestQLearningAgentReset:
    """Tests for QLearningAgent.reset."""

    def test_reset_clears_q_table(self):
        agent = QLearningAgent()
        agent.update((0, 0, 0, 0, 0, 0, 0, 0, 0), 0, 1.0, (0, 0, 0, 0, 0, 0, 0, 0, 0), True)
        assert len(agent.get_q_table()) > 0
        agent.reset()
        assert len(agent.get_q_table()) == 0

    def test_reset_clears_episode_count(self):
        agent = QLearningAgent()
        agent.increment_episode()
        agent.increment_episode()
        assert agent.episode_count == 2
        agent.reset()
        assert agent.episode_count == 0

    def test_reset_preserves_hyperparams(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.3, epsilon_strategy='fixed_0.2', training_episodes=3000)
        agent.reset()
        assert agent.alpha == 0.5
        assert agent.gamma == 0.3
        assert agent.epsilon_strategy == 'fixed_0.2'
        assert agent.training_episodes == 3000


class TestQLearningAgentSelectAction:
    """Tests for QLearningAgent.select_action."""

    def test_empty_legal_actions_raises(self):
        agent = QLearningAgent()
        with pytest.raises(ValueError):
            agent.select_action((0,)*9, [], training=False)

    def test_returns_int_from_legal_actions(self):
        agent = QLearningAgent()
        legal = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        action = agent.select_action((0,)*9, legal, training=True)
        assert isinstance(action, int)
        assert action in legal

    def test_greedy_selects_highest_q_value(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 0.5, 1: 1.0, 2: 0.3, 3: 0.1, 4: 2.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0}
        action = agent.select_action(state, [0, 1, 2, 3, 4, 5, 6, 7, 8], training=False)
        assert action == 4

    def test_greedy_tie_break_lowest_index(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 0.0, 1: 0.0, 2: -1.0, 3: -1.0, 4: -1.0, 5: -1.0, 6: -1.0, 7: -1.0, 8: -1.0}
        action = agent.select_action(state, [0, 1, 2, 3, 4, 5, 6, 7, 8], training=False)
        assert action == 0

    def test_unvisited_state_picks_first_legal(self):
        agent = QLearningAgent()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal = [3, 5, 7]
        action = agent.select_action(state, legal, training=False)
        assert action == 3

    def test_evaluation_mode_is_greedy(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {0: 0.0, 1: 0.0, 2: 0.0, 3: 5.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0}
        for _ in range(20):
            action = agent.select_action(state, [0, 1, 2, 3, 4, 5, 6, 7, 8], training=False)
            assert action == 3

    def test_training_mode_explores_with_epsilon(self):
        """With a high fixed epsilon, we expect some random actions over many trials."""
        import random
        random.seed(42)
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.2')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {i: 0.0 for i in range(9)}
        agent.q_table[state][4] = 100.0
        legal = list(range(9))
        actions = [agent.select_action(state, legal, training=True) for _ in range(200)]
        non_four = [a for a in actions if a != 4]
        assert len(non_four) > 0

    def test_select_action_subset_legal(self):
        agent = QLearningAgent()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        legal = [2, 5, 8]
        action = agent.select_action(state, legal, training=True)
        assert action in legal


class TestQLearningAgentIncrementEpisode:
    """Tests for QLearningAgent.increment_episode."""

    def test_increments_count(self):
        agent = QLearningAgent()
        assert agent.episode_count == 0
        agent.increment_episode()
        assert agent.episode_count == 1
        agent.increment_episode()
        agent.increment_episode()
        assert agent.episode_count == 3

    def test_many_increments(self):
        agent = QLearningAgent()
        for _ in range(100):
            agent.increment_episode()
        assert agent.episode_count == 100


class TestQLearningAgentUpdate:
    """Tests for QLearningAgent.update (Bellman equation)."""

    def test_terminal_update_no_future(self):
        """When done=True, target=reward, no future term."""
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, True)
        q_table = agent.get_q_table()
        assert q_table[state][0] == pytest.approx(0.5)

    def test_non_terminal_with_known_next(self):
        """When done=False and next_state has Q-values, future term is included."""
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[next_state] = {1: 2.0, 2: 3.0, 3: 1.0}
        agent.update(state, 0, 0.0, next_state, False)
        q_table = agent.get_q_table()
        assert q_table[state][0] == pytest.approx(0.75)

    def test_non_terminal_unknown_next_state(self):
        """When done=False and next_state has no Q-values, max is 0.0 (pessimistic)."""
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 0.0, next_state, False)
        q_table = agent.get_q_table()
        assert q_table[state][0] == pytest.approx(0.0)

    def test_update_negative_reward(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 4, -1.0, next_state, True)
        q_table = agent.get_q_table()
        assert q_table[state][4] == pytest.approx(-0.5)

    def test_update_draw_reward(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 2, 1, 2, 2, 1, 1, 2, 2)
        agent.update(state, 4, 0.0, next_state, True)
        q_table = agent.get_q_table()
        assert q_table[state][4] == pytest.approx(0.0)

    def test_update_accumulates_over_iterations(self):
        """Repeated updates should move Q-value toward the target."""
        agent = QLearningAgent(alpha=0.5, gamma=0.0, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, True)
        assert agent.q_table[state][0] == pytest.approx(0.5)
        agent.update(state, 0, 1.0, next_state, True)
        assert agent.q_table[state][0] == pytest.approx(0.75)

    def test_update_creates_state_entry_lazily(self):
        agent = QLearningAgent()
        state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        assert state not in agent.get_q_table()
        agent.update(state, 3, 1.0, (1, 2, 0, 0, 0, 0, 0, 0, 0), True)
        assert state in agent.get_q_table()
        assert 3 in agent.get_q_table()[state]

    def test_update_action_value_initialization(self):
        """Unseen action in an existing state is initialized to 0.0 before update."""
        agent = QLearningAgent(alpha=1.0, gamma=0.0, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, next_state, True)
        agent.update(state, 5, -1.0, next_state, True)
        q_table = agent.get_q_table()
        assert q_table[state][0] == pytest.approx(1.0)
        assert q_table[state][5] == pytest.approx(-1.0)

    def test_update_does_not_affect_other_states(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='fixed_0.1')
        state1 = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        state2 = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 2, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state1, 0, 1.0, next_state, True)
        assert state2 not in agent.get_q_table()


class TestQLearningAgentGetQTable:
    """Tests for QLearningAgent.get_q_table."""

    def test_initial_empty(self):
        agent = QLearningAgent()
        q = agent.get_q_table()
        assert isinstance(q, dict)
        assert len(q) == 0

    def test_returns_live_reference(self):
        """Mutating the returned dict affects the internal table."""
        agent = QLearningAgent()
        q = agent.get_q_table()
        state = (0,)*9
        q[state] = {0: 99.0}
        assert agent.q_table[state][0] == 99.0
        assert agent.get_q_table() is q

    def test_reflects_updates(self):
        agent = QLearningAgent(alpha=0.5, gamma=0.0, epsilon_strategy='fixed_0.1')
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 4, 1.0, next_state, True)
        q = agent.get_q_table()
        assert state in q
        assert 4 in q[state]


class TestQLearningAgentDynamicEpsilon:
    """Tests that verify the dynamic epsilon strategy behaviour."""

    def test_dynamic_epsilon_decays_with_episodes(self):
        """As episode_count increases, exploration behaviour should decrease."""
        import random
        random.seed(123)
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='dynamic', training_episodes=100)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {i: float(i) for i in range(9)}
        agent.episode_count = 99
        legal = list(range(9))
        actions = [agent.select_action(state, legal, training=True) for _ in range(100)]
        best_count = actions.count(8)
        assert best_count >= 80

    def test_dynamic_epsilon_high_at_start(self):
        """At episode_count=0, epsilon is EPSILON_START, so lots of exploration."""
        import random
        random.seed(456)
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='dynamic', training_episodes=100)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.q_table[state] = {i: float(i) for i in range(9)}
        legal = list(range(9))
        actions = [agent.select_action(state, legal, training=True) for _ in range(100)]
        best_count = actions.count(8)
        assert best_count < 100

    def test_increment_episode_affects_dynamic_epsilon(self):
        """increment_episode changes episode_count which affects epsilon in dynamic mode."""
        agent = QLearningAgent(alpha=0.5, gamma=0.5, epsilon_strategy='dynamic', training_episodes=1000)
        assert agent.episode_count == 0
        for i in range(1, 101):
            agent.increment_episode()
            assert agent.episode_count == i


class TestQLearningAgentLearning:
    """Positive tests: the agent actually learns something useful."""

    def test_agent_learns_winning_move(self):
        """After repeated updates rewarding a specific action, the agent should
        prefer that action in greedy mode."""
        import random
        random.seed(789)
        agent = QLearningAgent(alpha=0.9, gamma=0.0, epsilon_strategy='fixed_0.1', training_episodes=100)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        for _ in range(50):
            agent.update(state, 4, 1.0, next_state, True)
            for a in [0, 1, 2, 3, 5, 6, 7, 8]:
                agent.update(state, a, -1.0, next_state, True)
        action = agent.select_action(state, list(range(9)), training=False)
        assert action == 4

    def test_q_values_diverge_for_different_rewards(self):
        """Actions with different reward histories should have different Q-values."""
        agent = QLearningAgent(alpha=0.5, gamma=0.0, epsilon_strategy='fixed_0.1', training_episodes=100)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        next_state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        for _ in range(10):
            agent.update(state, 0, 1.0, next_state, True)
        for _ in range(10):
            agent.update(state, 1, -1.0, next_state, True)
        q = agent.get_q_table()
        assert q[state][0] > q[state][1]
