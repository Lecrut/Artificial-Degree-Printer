import numpy as np
import pytest

import parameters
from agents import QLearningAgent, RandomAgent


class TestQLearningAgentInit:
    def test_q_table_starts_empty(self):
        agent = QLearningAgent(0.5, 'none', 42)
        assert isinstance(agent.q_table, dict)
        assert len(agent.q_table) == 0

    def test_stores_parameters(self):
        agent = QLearningAgent(0.3, 'linear', 7)
        assert agent.learning_rate == parameters.LEARNING_RATE
        assert agent.discount_factor == parameters.DISCOUNT_FACTOR
        assert agent.epsilon_initial == 0.3
        assert agent.epsilon_current == 0.3
        assert agent.decay_schedule == 'linear'

    def test_rng_is_random_state(self):
        agent = QLearningAgent(0.1, 'none', 42)
        assert isinstance(agent.rng, np.random.RandomState)

    def test_deterministic_construction(self):
        a1 = QLearningAgent(0.2, 'exponential', 99)
        a2 = QLearningAgent(0.2, 'exponential', 99)
        moves = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        for _ in range(20):
            assert a1.select_action(moves, 1.0, 's') == a2.select_action(moves, 1.0, 's')


class TestQLearningAgentSelectAction:
    def test_returns_legal_move(self):
        agent = QLearningAgent(0.5, 'none', 42)
        moves = [0, 2, 4, 7]
        for _ in range(50):
            assert agent.select_action(moves, 0.5, 'state1') in moves

    def test_exploit_picks_lowest_among_tied(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.q_table['s'] = {2: 5.0, 5: 5.0, 7: 5.0}
        result = agent.select_action([2, 5, 7], 0.0, 's')
        assert result == 2

    def test_exploit_picks_highest_q_value(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.q_table['s'] = {0: 1.0, 3: 7.0, 6: 2.0}
        result = agent.select_action([0, 3, 6], 0.0, 's')
        assert result == 3

    def test_unknown_state_returns_smallest_move(self):
        agent = QLearningAgent(0.1, 'none', 42)
        result = agent.select_action([1, 3, 5], 0.0, 'unknown_state')
        assert result == 1

    def test_exploration_diversity(self):
        agent = QLearningAgent(0.5, 'none', 42)
        moves = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        chosen = set()
        for _ in range(200):
            chosen.add(agent.select_action(moves, 1.0, 's'))
        assert len(chosen) >= 2

    def test_single_legal_move_always_selected(self):
        agent = QLearningAgent(0.1, 'none', 42)
        for eps in [0.0, 0.5, 1.0]:
            assert agent.select_action([4], eps, 's') == 4

    def test_greedy_does_not_explore_with_zero_epsilon(self):
        agent = QLearningAgent(0.5, 'none', 42)
        agent.q_table['s'] = {0: 1.0, 4: 10.0, 8: 2.0}
        result = agent.select_action([0, 4, 8], 0.0, 's')
        assert result == 4


class TestQLearningAgentUpdate:
    def test_first_update_positive_reward(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.update('s', 0, 1, 'term')
        assert agent.q_table['s'][0] == pytest.approx(parameters.LEARNING_RATE)

    def test_first_update_zero_reward(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.update('s', 0, 0, 'term')
        assert agent.q_table['s'][0] == pytest.approx(0.0)

    def test_second_update_with_known_next_state(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.update('s1', 0, 0, 's2')
        agent.q_table['s2'] = {3: 5.0}
        agent.update('s1', 0, 0, 's2')
        alpha = parameters.LEARNING_RATE
        gamma = parameters.DISCOUNT_FACTOR
        expected = alpha * gamma * 5.0
        assert agent.q_table['s1'][0] == pytest.approx(expected)

    def test_update_negative_reward(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.update('s', 2, -1, 'end')
        assert agent.q_table['s'][2] == pytest.approx(-parameters.LEARNING_RATE)

    def test_multiple_actions_same_state(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.update('s', 0, 1, 'end')
        agent.update('s', 1, 0, 'end')
        assert agent.q_table['s'][0] == pytest.approx(parameters.LEARNING_RATE)
        assert agent.q_table['s'][1] == pytest.approx(0.0)

    def test_q_values_accumulate_across_updates(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.update('s', 0, 1, 'end')
        first_val = agent.q_table['s'][0]
        agent.update('s', 0, 1, 'end')
        assert agent.q_table['s'][0] > first_val

    def test_update_max_over_next_state_actions(self):
        agent = QLearningAgent(0.1, 'none', 42)
        agent.q_table['next_s'] = {0: 1.0, 3: 8.0, 5: 2.0}
        agent.update('cur_s', 1, 0, 'next_s')
        alpha = parameters.LEARNING_RATE
        gamma = parameters.DISCOUNT_FACTOR
        expected = alpha * gamma * 8.0
        assert agent.q_table['cur_s'][1] == pytest.approx(expected)


class TestRandomAgent:
    def test_returns_legal_move(self):
        agent = RandomAgent()
        rng = np.random.RandomState(42)
        moves = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        for _ in range(50):
            assert agent.select_action(moves, rng) in moves

    def test_deterministic_with_seed(self):
        a1 = RandomAgent()
        a2 = RandomAgent()
        r1 = np.random.RandomState(42)
        r2 = np.random.RandomState(42)
        moves = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        for _ in range(20):
            assert a1.select_action(moves, r1) == a2.select_action(moves, r2)

    def test_diversity_over_many_calls(self):
        agent = RandomAgent()
        rng = np.random.RandomState(42)
        moves = list(range(9))
        chosen = set()
        for _ in range(200):
            chosen.add(agent.select_action(moves, rng))
        assert len(chosen) >= 2

    def test_single_move_always_selected(self):
        agent = RandomAgent()
        rng = np.random.RandomState(42)
        for _ in range(20):
            assert agent.select_action([5], rng) == 5

    def test_subset_of_moves_respected(self):
        agent = RandomAgent()
        rng = np.random.RandomState(123)
        moves = [1, 3, 5, 7]
        for _ in range(50):
            assert agent.select_action(moves, rng) in moves
