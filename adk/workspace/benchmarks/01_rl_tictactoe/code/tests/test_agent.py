import pytest
import numpy as np
import agent
from agent import QLearningAgent
from config import ACTION_SPACE_SIZE, DISCOUNT_GAMMA, LEARNING_RATE, EXPLORATION_RATE_MIN

def _board_to_str(board: list[int]) -> str:
    """Converts a board list to the string representation used as a q_table key."""
    return str(board)

def _get_q(agent_instance, state, action):
    """Helper to get Q-value for a state-action pair, initializing it if necessary."""
    key = _board_to_str(state)
    if key not in agent_instance.q_table:
        agent_instance.q_table[key] = [0.0] * ACTION_SPACE_SIZE
    return agent_instance.q_table[key][action]

def _set_q(agent_instance, state, action, value):
    """Helper to set Q-value for a state-action pair, initializing the state if necessary."""
    key = _board_to_str(state)
    if key not in agent_instance.q_table:
        agent_instance.q_table[key] = [0.0] * ACTION_SPACE_SIZE
    agent_instance.q_table[key][action] = value

def test_initial_q_table_structure():
    """Tests that the q_table contains an entry for a state after an update call."""
    agent_instance = QLearningAgent(epsilon=0.5)
    state = [0, 0, 0, 0, 0, 0, 0, 0, 0]
    agent_instance.update(state, 0, 0.0, state, 0)
    assert len(agent_instance.q_table) >= 1
    keys = list(agent_instance.q_table.keys())
    key = keys[0]
    q_values = agent_instance.q_table[key]
    assert isinstance(q_values, list)
    assert len(q_values) == ACTION_SPACE_SIZE
    for val in q_values:
        assert np.isclose(val, 0.0)

def test_get_action_returns_int_in_range():
    """Tests that get_action returns an integer between 0 and ACTION_SPACE_SIZE - 1."""
    agent_instance = QLearningAgent(epsilon=1.0)
    state = [0, 1, 2, 3, 4, 5, 6, 7, 8]
    for _ in range(20):
        action = agent_instance.get_action(state, epsilon=1.0)
        assert isinstance(action, int)
        assert 0 <= action < ACTION_SPACE_SIZE

def test_get_action_greedy_behavior():
    """Tests that with low epsilon, the agent picks the action with the highest Q-value."""
    agent_instance = QLearningAgent(epsilon=0.01)
    state = [0, 0, 0, 0, 0, 0, 0, 0, 0]
    agent_instance.update(state, 0, 0.0, state, 0)
    key = list(agent_instance.q_table.keys())[0]
    agent_instance.q_table[key][3] = 100.0
    for i in range(ACTION_SPACE_SIZE):
        if i != 3:
            agent_instance.q_table[key][i] = 0.0
    actions = [agent_instance.get_action(state, epsilon=0.01) for _ in range(100)]
    assert actions.count(3) > 50, 'Agent should predominantly pick the action with the highest Q-value'

def test_update_q_value_rule():
    """Tests that the Q-value is updated correctly according to the Q-learning rule."""
    agent_instance = QLearningAgent(epsilon=0.5)
    state = [0, 0, 0, 0, 0, 0, 0, 0, 0]
    next_state = [1, 0, 0, 0, 0, 0, 0, 0, 0]
    action = 0
    reward = 1.0
    done = 0
    agent_instance.update(state, 0, 0.0, state, 0)
    agent_instance.update(next_state, 0, 0.0, next_state, 0)
    keys = list(agent_instance.q_table.keys())
    key_state = keys[0]
    key_next = keys[1] if len(keys) > 1 else keys[0]
    initial_q = agent_instance.q_table[key_state][action]
    max_next_q = max(agent_instance.q_table[key_next])
    agent_instance.update(state, action, reward, next_state, done)
    updated_q = agent_instance.q_table[key_state][action]
    expected_target = reward + DISCOUNT_GAMMA * max_next_q
    expected_q = initial_q + LEARNING_RATE * (expected_target - initial_q)
    assert np.isclose(updated_q, expected_q, rtol=1e-05)

def test_update_with_done():
    """Tests that the update treats future value as 0 when done is True."""
    agent_instance = QLearningAgent(epsilon=0.5)
    state = [0, 0, 0, 0, 0, 0, 0, 0, 0]
    next_state = [1, 0, 0, 0, 0, 0, 0, 0, 0]
    action = 0
    reward = -1.0
    done = 1
    agent_instance.update(state, 0, 0.0, state, 0)
    agent_instance.update(next_state, 0, 0.0, next_state, 0)
    keys = list(agent_instance.q_table.keys())
    key_state = keys[0]
    key_next = keys[1] if len(keys) > 1 else keys[0]
    agent_instance.q_table[key_next] = [5.0] * ACTION_SPACE_SIZE
    initial_q = agent_instance.q_table[key_state][action]
    agent_instance.update(state, action, reward, next_state, done)
    updated_q = agent_instance.q_table[key_state][action]
    expected_q = initial_q + LEARNING_RATE * (reward - initial_q)
    assert np.isclose(updated_q, expected_q, rtol=1e-05)

def test_epsilon_clamping_behavior():
    """Tests that if epsilon is too low, the agent's behavior reflects the clamped value."""
    agent_instance = QLearningAgent(epsilon=0.0)
    state = [0, 0, 0, 0, 0, 0, 0, 0, 0]
    agent_instance.update(state, 0, 0.0, state, 0)
    key = list(agent_instance.q_table.keys())[0]
    agent_instance.q_table[key][0] = 100.0
    for i in range(1, ACTION_SPACE_SIZE):
        agent_instance.q_table[key][i] = 0.0
    actions = [agent_instance.get_action(state, epsilon=0.0) for _ in range(100)]
    assert actions.count(0) > 50, 'Agent should predominantly pick the greedy action even with clamped epsilon'
