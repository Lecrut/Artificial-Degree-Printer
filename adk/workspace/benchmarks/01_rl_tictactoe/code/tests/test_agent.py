import numpy as np
import pytest
from tictactoe.agent import QLearningAgent
from tictactoe.parameters import LEARNING_RATE, DISCOUNT_FACTOR, EXPLORATION_RATE, EPSILON_DECAY, EPSILON_MIN, NUM_ACTIONS


class TestQLearningAgentInit:

    def test_initial_q_table_empty(self):
        agent = QLearningAgent()
        assert agent.q_table == {}

    def test_initial_epsilon(self):
        agent = QLearningAgent()
        assert agent.epsilon() == EXPLORATION_RATE


class TestChooseAction:

    def test_empty_legal_moves_raises(self):
        agent = QLearningAgent()
        with pytest.raises(ValueError):
            agent.choose_action('state', [])

    def test_greedy_with_epsilon_zero(self):
        agent = QLearningAgent()
        agent.epsilon = lambda: 0.0
        state = 'test_state'
        legal_moves = [0, 1, 2]
        agent.q_table[state] = [0.1, 0.5, 0.3]
        action = agent.choose_action(state, legal_moves)
        assert action == 1

    def test_random_with_epsilon_one(self):
        agent = QLearningAgent()
        agent.epsilon = lambda: 1.0
        state = 'test_state'
        legal_moves = [3, 5, 7]
        agent.q_table[state] = [0.0] * NUM_ACTIONS
        agent.q_table[state][3] = 100.0
        agent.q_table[state][5] = 0.0
        agent.q_table[state][7] = 0.0
        random_choices = [agent.choose_action(state, legal_moves) for _ in range(100)]
        assert set(random_choices).issubset({3, 5, 7})
        assert len(set(random_choices)) > 1

    def test_returns_int(self):
        agent = QLearningAgent()
        agent.epsilon = lambda: 0.0
        state = 'test_state'
        legal_moves = [0]
        agent.q_table[state] = [1.0] * NUM_ACTIONS
        action = agent.choose_action(state, legal_moves)
        assert isinstance(action, int)


class TestGetQValue:

    def test_unknown_state_returns_zero(self):
        agent = QLearningAgent()
        assert agent.get_q_value('unknown_state', 0) == 0.0

    def test_known_state_returns_value(self):
        agent = QLearningAgent()
        state = 'known_state'
        agent.q_table[state] = [1.5, 2.5, 3.5]
        assert agent.get_q_value(state, 0) == 1.5
        assert agent.get_q_value(state, 1) == 2.5
        assert agent.get_q_value(state, 2) == 3.5


class TestUpdate:

    def test_new_state_adds_to_table(self):
        agent = QLearningAgent()
        state = 'new_state'
        next_state = 'new_next_state'
        agent.update(state, 0, 1.0, next_state, done=False)
        assert state in agent.q_table
        assert next_state in agent.q_table
        assert len(agent.q_table[state]) == NUM_ACTIONS
        assert len(agent.q_table[next_state]) == NUM_ACTIONS

    def test_update_done_true(self):
        agent = QLearningAgent()
        state = 's'
        next_state = 's_next'
        action = 1
        reward = 1.0
        agent.update(state, action, reward, next_state, done=True)
        expected_q = LEARNING_RATE * reward
        assert np.isclose(agent.q_table[state][action], expected_q)

    def test_update_done_false(self):
        agent = QLearningAgent()
        state = 's'
        next_state = 's_next'
        action = 0
        reward = 1.0
        agent.update(state, action, reward, next_state, done=False)
        max_next_q = max(agent.q_table[next_state])
        expected_q = LEARNING_RATE * (reward + DISCOUNT_FACTOR * max_next_q)
        assert np.isclose(agent.q_table[state][action], expected_q)


class TestDecayEpsilon:

    def test_decay_reduces_epsilon(self):
        agent = QLearningAgent()
        initial_eps = agent.epsilon()
        agent.decay_epsilon()
        assert agent.epsilon() == pytest.approx(initial_eps * EPSILON_DECAY)

    def test_decay_floors_at_min(self):
        agent = QLearningAgent()
        # Iterate enough times to guarantee the decay reaches the floor
        # even if the decay factor is close to 1 or constants are at extremes
        for _ in range(1000):
            agent.decay_epsilon()
        assert agent.epsilon() == EPSILON_MIN