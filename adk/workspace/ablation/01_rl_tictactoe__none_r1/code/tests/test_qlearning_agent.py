import pytest
import numpy as np
from qlearning_agent import QLearningAgent
from parameters import ALPHA_LEARNING_RATE, GAMMA_DISCOUNT, TRAINING_EPISODES

class TestInit:

    def test_default_attributes(self):
        agent = QLearningAgent('constant')
        assert agent.epsilon_strategy == 'constant'
        assert agent.alpha == ALPHA_LEARNING_RATE
        assert agent.gamma == GAMMA_DISCOUNT
        assert agent.total_episodes == TRAINING_EPISODES

    def test_custom_attributes(self):
        agent = QLearningAgent('linear_decay', alpha=0.5, gamma=0.8, total_episodes=200)
        assert agent.alpha == 0.5
        assert agent.gamma == 0.8
        assert agent.total_episodes == 200

    def test_valid_constant_strategy(self):
        agent = QLearningAgent('constant')
        assert agent.epsilon_strategy == 'constant'

    def test_valid_exponential_decay_strategy(self):
        agent = QLearningAgent('exponential_decay')
        assert agent.epsilon_strategy == 'exponential_decay'

    def test_valid_linear_decay_strategy(self):
        agent = QLearningAgent('linear_decay')
        assert agent.epsilon_strategy == 'linear_decay'

    def test_invalid_strategy_raises_value_error(self):
        with pytest.raises(ValueError):
            QLearningAgent('invalid_strategy')

    def test_initial_q_table_empty(self):
        agent = QLearningAgent('constant')
        assert agent.q_table() == {}

class TestSetEpisode:

    def test_set_episode_updates_internally(self):
        agent = QLearningAgent('constant', total_episodes=100)
        agent.set_episode(50)
        rng = np.random.default_rng(42)
        action = agent.select_action([0, 1, 2], rng)
        assert action in [0, 1, 2]

class TestSetCurrentState:

    def test_set_current_state_allows_lookup(self):
        agent = QLearningAgent('constant')
        state = '.........'
        agent.set_current_state(state)
        rng = np.random.default_rng(0)
        action = agent.select_action([0, 1, 2], rng)
        assert action in [0, 1, 2]

    def test_no_state_set_defaults_to_first(self):
        agent = QLearningAgent('constant')
        rng = np.random.default_rng(1)
        legal = [3, 5, 7]
        agent.set_episode(0)
        action = agent.select_action(legal, rng)
        assert action in legal

class TestSelectAction:

    def test_returns_element_of_legal_actions(self):
        agent = QLearningAgent('constant')
        agent.set_episode(0)
        agent.set_current_state('.........')
        rng = np.random.default_rng(123)
        legal = [0, 2, 4, 6, 8]
        action = agent.select_action(legal, rng)
        assert action in legal

    def test_raises_value_error_on_empty_legal_actions(self):
        agent = QLearningAgent('constant')
        rng = np.random.default_rng(0)
        with pytest.raises(ValueError):
            agent.select_action([], rng)

    def test_greedy_selects_best_known_action(self):
        agent = QLearningAgent('constant')
        state = 'XXXXXXXX.'
        agent.q_table()[state] = {0: 0.0, 1: 0.0, 2: 0.0}
        agent.q_table()[state][2] = 100.0
        agent = QLearningAgent('exponential_decay', total_episodes=100)
        agent.q_table()[state] = {0: 0.0, 1: 0.0, 2: 100.0}
        agent.set_episode(100)
        agent.set_current_state(state)
        rng = np.random.default_rng(999)
        actions = [agent.select_action([0, 1, 2], rng) for _ in range(200)]
        assert actions.count(2) > 150

    def test_exploration_with_high_epsilon(self):
        agent = QLearningAgent('constant')
        agent.set_episode(0)
        agent.set_current_state('.........')
        state = '.........'
        agent.q_table()[state] = {0: 100.0, 1: -100.0, 2: -100.0}
        rng = np.random.default_rng(42)
        actions = [agent.select_action([0, 1, 2], rng) for _ in range(500)]
        assert 0 in actions
        assert 1 in actions
        assert 2 in actions
        non_greedy = sum((1 for a in actions if a != 0))
        assert non_greedy > 0
        assert actions.count(0) > non_greedy

class TestUpdate:

    def test_basic_bellman_update_non_terminal(self):
        agent = QLearningAgent('constant', alpha=0.1, gamma=0.9)
        s = '...XX.O..'
        s_next = '...XX.OX.'
        legal_next = [4, 7, 8]
        agent.q_table()[s] = {0: 0.0, 1: 0.0, 2: 0.0}
        agent.q_table()[s_next] = {4: 1.0, 7: 0.5, 8: 0.2}
        agent.update(s, 0, 0.0, s_next, legal_next)
        assert np.isclose(agent.q_table()[s][0], 0.09, atol=1e-09)

    def test_bellman_update_terminal_state(self):
        agent = QLearningAgent('constant', alpha=0.1, gamma=0.9)
        s = 'XXXOO...'
        agent.q_table()[s] = {0: 0.0, 1: 0.0, 2: 0.0}
        agent.update(s, 0, 1.0, '', [])
        assert np.isclose(agent.q_table()[s][0], 0.1, atol=1e-09)

    def test_unvisited_state_action_initialized_to_zero(self):
        agent = QLearningAgent('constant', alpha=0.1, gamma=0.9)
        s = 'OOX......'
        s_next = 'OOX...X..'
        legal_next = [3, 6]
        agent.q_table().pop(s, None)
        agent.q_table().pop(s_next, None)
        agent.update(s, 3, -1.0, s_next, legal_next)
        assert np.isclose(agent.q_table()[s][3], -0.1, atol=1e-09)

    def test_update_sets_current_state_to_next(self):
        agent = QLearningAgent('exponential_decay', total_episodes=100)
        s = '.........'
        s_next = 'X........'
        agent.set_current_state(s)
        agent.q_table()[s_next] = {0: 5.0, 1: 1.0, 2: 1.0}
        agent.update(s, 0, 0.0, s_next, [1, 2])
        agent.set_episode(100)
        rng = np.random.default_rng(7)
        actions = [agent.select_action([0, 1, 2], rng) for _ in range(100)]
        assert actions.count(0) > 80

    def test_update_returns_none(self):
        agent = QLearningAgent('constant')
        result = agent.update('.........', 0, 0.0, 'X........', [1, 2])
        assert result is None

    def test_repeated_updates_accumulate(self):
        agent = QLearningAgent('constant', alpha=0.1, gamma=0.9)
        s = '..OXX....'
        s_next = '..OXX..X.'
        legal_next = [6, 7, 8]
        agent.q_table()[s] = {0: 0.0}
        agent.q_table()[s_next] = {6: 2.0}
        agent.update(s, 0, 1.0, s_next, legal_next)
        q1 = agent.q_table()[s][0]
        agent.update(s, 0, 1.0, s_next, legal_next)
        q2 = agent.q_table()[s][0]
        assert q1 < q2
        assert q2 < 2.8

class TestQTable:

    def test_returns_reference_not_copy(self):
        agent = QLearningAgent('constant')
        qt = agent.q_table()
        qt['test_state'] = {0: 1.0}
        assert 'test_state' in agent.q_table()
        assert agent.q_table()['test_state'][0] == 1.0

    def test_q_table_structure(self):
        agent = QLearningAgent('constant')
        agent.update('X........', 0, 0.5, '.X.......', [1, 2, 3])
        qt = agent.q_table()
        assert isinstance(qt, dict)
        assert 'X........' in qt
        inner = qt['X........']
        assert isinstance(inner, dict)
        assert 0 in inner
        assert isinstance(inner[0], float)

    def test_empty_q_table_before_any_update(self):
        agent = QLearningAgent('exponential_decay')
        assert agent.q_table() == {}

class TestEpsilonStrategies:

    def test_constant_exploration_is_stable(self):
        agent = QLearningAgent('constant')
        state = 'X........'
        agent.q_table()[state] = {0: 10.0, 1: 0.0, 2: 0.0}
        agent.set_current_state(state)
        agent.set_episode(0)
        rng = np.random.default_rng(55)
        actions_early = [agent.select_action([0, 1, 2], rng) for _ in range(500)]
        agent.set_episode(500)
        rng = np.random.default_rng(55)
        actions_late = [agent.select_action([0, 1, 2], rng) for _ in range(500)]
        random_ratio_early = sum((1 for a in actions_early if a != 0)) / 500
        random_ratio_late = sum((1 for a in actions_late if a != 0)) / 500
        assert abs(random_ratio_early - random_ratio_late) < 0.1

    def test_exponential_decay_reduces_exploration(self):
        agent = QLearningAgent('exponential_decay', total_episodes=100)
        state = 'XX.......'
        agent.q_table()[state] = {0: 10.0, 1: 0.0, 2: 0.0}
        agent.set_current_state(state)
        agent.set_episode(0)
        rng = np.random.default_rng(77)
        actions_early = [agent.select_action([0, 1, 2], rng) for _ in range(300)]
        agent.set_episode(100)
        rng = np.random.default_rng(77)
        actions_late = [agent.select_action([0, 1, 2], rng) for _ in range(300)]
        random_early = sum((1 for a in actions_early if a != 0)) / 300
        random_late = sum((1 for a in actions_late if a != 0)) / 300
        assert random_late < random_early

    def test_linear_decay_reduces_exploration(self):
        agent = QLearningAgent('linear_decay', total_episodes=100)
        state = 'X.O......'
        agent.q_table()[state] = {0: 10.0, 1: 0.0, 2: 0.0}
        agent.set_current_state(state)
        agent.set_episode(0)
        rng = np.random.default_rng(88)
        actions_early = [agent.select_action([0, 1, 2], rng) for _ in range(300)]
        agent.set_episode(100)
        rng = np.random.default_rng(88)
        actions_late = [agent.select_action([0, 1, 2], rng) for _ in range(300)]
        random_early = sum((1 for a in actions_early if a != 0)) / 300
        random_late = sum((1 for a in actions_late if a != 0)) / 300
        assert random_late < random_early

    def test_decay_strategies_reach_low_exploration(self):
        for strategy in ['exponential_decay', 'linear_decay']:
            agent = QLearningAgent(strategy, total_episodes=100)
            state = 'XXXOO....'
            agent.q_table()[state] = {0: 50.0, 1: 0.0, 2: 0.0}
            agent.set_current_state(state)
            agent.set_episode(100)
            rng = np.random.default_rng(33)
            actions = [agent.select_action([0, 1, 2], rng) for _ in range(500)]
            random_count = sum((1 for a in actions if a != 0))
            assert random_count < 50
