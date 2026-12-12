import pytest
import numpy as np
import json
import os
import tempfile
from q_learning_agent import QLearningAgent, DEFAULT_ALPHA, DEFAULT_GAMMA, DEFAULT_EPSILON, DEFAULT_SEED
import parameters

def test_default_constants_match_parameters():
    """DEFAULT constants should be set from the parameters module."""
    assert DEFAULT_ALPHA == parameters.ALPHA
    assert DEFAULT_GAMMA == parameters.GAMMA
    assert DEFAULT_EPSILON == parameters.EPSILON
    assert DEFAULT_SEED == parameters.RANDOM_SEEDS[0]

def test_init_stores_hyperparameters():
    """Agent stores the provided alpha, gamma, epsilon values."""
    agent = QLearningAgent(alpha=0.3, gamma=0.85, epsilon=0.5, seed=42)
    assert agent.alpha == 0.3
    assert agent.gamma == 0.85
    assert agent.epsilon == 0.5

def test_init_creates_empty_q_table():
    """Agent starts with an empty Q-table."""
    agent = QLearningAgent()
    assert isinstance(agent.q_table, dict)
    assert len(agent.q_table) == 0

def test_init_default_hyperparameters():
    """Agent with no arguments uses the default values."""
    agent = QLearningAgent()
    assert agent.alpha == DEFAULT_ALPHA
    assert agent.gamma == DEFAULT_GAMMA
    assert agent.epsilon == DEFAULT_EPSILON

def test_select_action_returns_valid_int():
    """select_action returns an integer in [0, 9)."""
    agent = QLearningAgent(epsilon=1.0, seed=123)
    for obs in [0, 3, 7, 42]:
        action = agent.select_action(obs)
        assert isinstance(action, int)
        assert 0 <= action < 9

def test_select_action_is_deterministic_with_seed():
    """Two agents with same seed produce same action sequences."""
    agent1 = QLearningAgent(epsilon=1.0, seed=99)
    agent2 = QLearningAgent(epsilon=1.0, seed=99)
    for obs in [0, 1, 2, 3, 4, 5, 6, 7, 8]:
        assert agent1.select_action(obs) == agent2.select_action(obs)

def test_select_action_deterministic_after_reset():
    """After reset with same seed, actions reproduce."""
    agent = QLearningAgent(epsilon=1.0, seed=55)
    actions_before = [agent.select_action(obs) for obs in range(5)]
    agent.reset(seed=55)
    actions_after = [agent.select_action(obs) for obs in range(5)]
    assert actions_before == actions_after

def test_select_action_greedy_when_epsilon_zero():
    """With epsilon=0, agent always picks the best-known action (explores greedily)."""
    agent = QLearningAgent(epsilon=0.0, seed=7)
    state = 5
    agent.q_table[state] = {0: 1.0, 1: 5.0, 2: 2.0, 3: 0.5, 4: 0.1, 5: 3.0, 6: 0.2, 7: 0.3, 8: 0.4}
    action = agent.select_action(state)
    assert action == 1

def test_select_action_greedy_unknown_state():
    """With epsilon=0 and unknown state, agent picks action 0 (first by default among unknown)."""
    agent = QLearningAgent(epsilon=0.0, seed=7)
    action = agent.select_action(999)
    assert isinstance(action, int)
    assert 0 <= action < 9

def test_select_action_explores_when_epsilon_one():
    """With epsilon=1.0, agent explores randomly (not always picking same action)."""
    agent = QLearningAgent(epsilon=1.0, seed=10)
    state = 0
    agent.q_table[state] = {i: 1.0 for i in range(9)}
    actions = [agent.select_action(state) for _ in range(100)]
    assert len(set(actions)) > 1

def test_update_creates_q_entry():
    """After update, Q-table contains the state-action pair."""
    agent = QLearningAgent(alpha=0.1, gamma=0.9, seed=1)
    state = 3
    action = 5
    agent.update(state, action, reward=1.0, next_state=7, done=True)
    assert state in agent.q_table
    assert action in agent.q_table[state]

def test_update_q_value_increases_with_positive_reward():
    """A positive reward should increase the Q-value above zero."""
    agent = QLearningAgent(alpha=0.5, gamma=0.9, seed=1)
    state = 0
    action = 2
    agent.update(state, action, reward=1.0, next_state=1, done=True)
    assert agent.q_table[state][action] == pytest.approx(0.5)

def test_update_q_value_with_terminal_negative_reward():
    """Negative terminal reward decreases Q-value."""
    agent = QLearningAgent(alpha=0.5, gamma=0.9, seed=1)
    state = 4
    action = 3
    agent.update(state, action, reward=-1.0, next_state=8, done=True)
    assert agent.q_table[state][action] == pytest.approx(-0.5)

def test_update_q_value_with_non_terminal_positive_reward():
    """Non-terminal update uses max Q of next state."""
    agent = QLearningAgent(alpha=0.5, gamma=0.9, seed=1)
    state = 1
    action = 2
    next_state = 3
    agent.q_table[next_state] = {0: 10.0}
    agent.update(state, action, reward=1.0, next_state=next_state, done=False)
    assert agent.q_table[state][action] == pytest.approx(5.0)

def test_update_multiple_times_accumulates():
    """Multiple updates accumulate Q-value changes correctly."""
    agent = QLearningAgent(alpha=0.1, gamma=0.0, seed=1)
    state = 2
    action = 4
    agent.update(state, action, reward=1.0, next_state=0, done=True)
    first_val = agent.q_table[state][action]
    agent.update(state, action, reward=1.0, next_state=0, done=True)
    second_val = agent.q_table[state][action]
    assert second_val > first_val

def test_decay_epsilon_reduces_value():
    """decay_epsilon multiplies epsilon by EPSILON_DECAY."""
    agent = QLearningAgent(epsilon=0.5, seed=1)
    agent.decay_epsilon()
    expected = max(0.0, 0.5 * parameters.EPSILON_DECAY)
    assert agent.epsilon == pytest.approx(expected)

def test_decay_epsilon_never_below_zero():
    """Epsilon should not go below 0.0."""
    agent = QLearningAgent(epsilon=0.001, seed=1)
    for _ in range(1000):
        agent.decay_epsilon()
    assert agent.epsilon >= 0.0

def test_decay_epsilon_at_zero_stays_zero():
    """If epsilon is already 0, it stays 0."""
    agent = QLearningAgent(epsilon=0.0, seed=1)
    agent.decay_epsilon()
    assert agent.epsilon == 0.0

def test_reset_preserves_q_table():
    """Reset does not clear the Q-table."""
    agent = QLearningAgent(alpha=0.1, gamma=0.9, seed=1)
    agent.update(0, 1, reward=1.0, next_state=2, done=True)
    q_before = agent.q_table.copy()
    agent.reset(seed=42)
    assert agent.q_table == q_before

def test_reset_restores_reproducibility():
    """After reset, same seed produces same actions."""
    agent = QLearningAgent(epsilon=1.0, seed=77)
    first_run = [agent.select_action(obs) for obs in range(10)]
    agent.reset(seed=77)
    second_run = [agent.select_action(obs) for obs in range(10)]
    assert first_run == second_run

def test_save_q_table_creates_json_file():
    """save_q_table writes a valid JSON file."""
    agent = QLearningAgent(alpha=0.1, gamma=0.9, seed=1)
    agent.update(0, 1, reward=1.0, next_state=2, done=True)
    agent.update(3, 5, reward=-0.5, next_state=4, done=False)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        path = f.name
    try:
        agent.save_q_table(path)
        with open(path, 'r') as f:
            data = json.load(f)
        assert isinstance(data, dict)
        assert len(data) > 0
    finally:
        os.unlink(path)

def test_load_q_table_restores_table():
    """load_q_table reads back the Q-table correctly."""
    agent = QLearningAgent(alpha=0.1, gamma=0.9, seed=1)
    agent.update(2, 3, reward=1.0, next_state=5, done=True)
    original_q = agent.q_table[2][3]
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        path = f.name
    try:
        agent.save_q_table(path)
        agent2 = QLearningAgent(seed=1)
        assert len(agent2.q_table) == 0
        agent2.load_q_table(path)
        assert 2 in agent2.q_table
        assert 3 in agent2.q_table[2]
        assert agent2.q_table[2][3] == pytest.approx(original_q)
        assert isinstance(list(agent2.q_table.keys())[0], int)
        assert isinstance(list(agent2.q_table[2].keys())[0], int)
    finally:
        os.unlink(path)

def test_load_q_table_raises_on_missing_file():
    """load_q_table raises FileNotFoundError for nonexistent path."""
    agent = QLearningAgent(seed=1)
    with pytest.raises(FileNotFoundError):
        agent.load_q_table('/nonexistent/path/q_table.json')

def test_save_load_roundtrip_empty_table():
    """Round-trip with empty Q-table preserves empty state."""
    agent = QLearningAgent(seed=1)
    with tempfile.NamedTemporaryFile(mode='w', suffix='.json', delete=False) as f:
        path = f.name
    try:
        agent.save_q_table(path)
        agent2 = QLearningAgent(seed=1)
        agent2.load_q_table(path)
        assert agent2.q_table == {}
    finally:
        os.unlink(path)

def test_q_learning_agent_improves_q_values():
    """Positive behaviour test: repeated updates with positive reward increase Q-values toward optimal."""
    agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.1, seed=42)
    state = 0
    action = 3
    for _ in range(20):
        agent.update(state, action, reward=1.0, next_state=1, done=True)
    assert agent.q_table[state][action] > 0.9

def test_q_learning_learns_best_action():
    """Positive behaviour: agent learns to prefer high-reward actions."""
    agent = QLearningAgent(alpha=0.5, gamma=0.9, epsilon=0.0, seed=42)
    state = 7
    for _ in range(30):
        agent.update(state, 0, reward=1.0, next_state=8, done=True)
        agent.update(state, 1, reward=-1.0, next_state=8, done=True)
    chosen = agent.select_action(state)
    assert chosen == 0

def test_update_with_different_states_separate():
    """Updates to different states don't interfere."""
    agent = QLearningAgent(alpha=0.3, gamma=0.9, seed=1)
    agent.update(0, 1, reward=1.0, next_state=2, done=True)
    agent.update(5, 3, reward=-1.0, next_state=6, done=True)
    assert agent.q_table[0][1] == pytest.approx(0.3)
    assert agent.q_table[5][3] == pytest.approx(-0.3)

def test_select_action_with_known_q_table_uses_epsilon_greedy():
    """With partial exploration, agent uses Q-table for most picks."""
    agent = QLearningAgent(epsilon=0.01, seed=100)
    state = 4
    agent.q_table[state] = {0: 0.0, 1: 100.0, 2: 0.0, 3: 0.0, 4: 0.0, 5: 0.0, 6: 0.0, 7: 0.0, 8: 0.0}
    actions = [agent.select_action(state) for _ in range(200)]
    best_count = actions.count(1)
    assert best_count > 190
