import numpy as np
import pytest
from q_learning_agent import QLearningAgent


def test_initialization():
    """Test that the agent is initialized with correct parameters and an empty Q-table."""
    agent = QLearningAgent(n_states=3, n_actions=2, alpha=0.1, gamma=0.9, epsilon=0.5)
    
    assert agent.n_states == 3
    assert agent.n_actions == 2
    assert agent.alpha == 0.1
    assert agent.gamma == 0.9
    assert agent.epsilon == 0.5
    
    assert isinstance(agent.q_table, np.ndarray)
    assert agent.q_table.shape == (3, 2)
    assert np.all(agent.q_table == 0)


def test_learn_terminal_state():
    """Test Q-value update for a terminal state (bootstrap term is 0)."""
    agent = QLearningAgent(n_states=2, n_actions=2, alpha=0.5, gamma=0.9, epsilon=0.0)
    
    state, action, reward, next_state, terminal = 0, 0, 1.0, 1, True
    
    agent.learn(state, action, reward, next_state, terminal)
    
    # Q(0, 0) = 0 + 0.5 * [1.0 + 0.9 * 0 - 0] = 0.5
    assert agent.q_table[0, 0] == 0.5
    # Other values remain 0
    assert agent.q_table[0, 1] == 0.0
    assert agent.q_table[1, 0] == 0.0
    assert agent.q_table[1, 1] == 0.0


def test_learn_non_terminal_state():
    """Test Q-value update for a non-terminal state (bootstrap term included)."""
    agent = QLearningAgent(n_states=2, n_actions=2, alpha=0.5, gamma=0.5, epsilon=0.0)
    
    # Manually set Q(1, 0) and Q(1, 1) to create a non-zero max Q for next_state=1
    agent.q_table[1, 0] = 2.0
    agent.q_table[1, 1] = 1.0
    max_next_q = 2.0
    
    state, action, reward, next_state, terminal = 0, 1, 0.5, 1, False
    
    agent.learn(state, action, reward, next_state, terminal)
    
    # Q(0, 1) = 0 + 0.5 * [0.5 + 0.5 * 2.0 - 0] = 0.5 * [1.5] = 0.75
    assert agent.q_table[0, 1] == 0.75


def test_learn_multiple_updates():
    """Test that repeated updates accumulate correctly."""
    agent = QLearningAgent(n_states=1, n_actions=1, alpha=0.5, gamma=0.0, epsilon=0.0)
    
    # First update: Q(0, 0) = 0.5 * [1.0 + 0 - 0] = 0.5
    agent.learn(0, 0, 1.0, 0, True)
    assert agent.q_table[0, 0] == 0.5
    
    # Second update: Q(0, 0) = 0.5 + 0.5 * [1.0 + 0 - 0.5] = 0.5 + 0.25 = 0.75
    agent.learn(0, 0, 1.0, 0, True)
    assert agent.q_table[0, 0] == 0.75


def test_select_action_exploit():
    """Test that the agent exploits the best action when epsilon=0."""
    agent = QLearningAgent(n_states=1, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.0)
    
    agent.q_table[0, 0] = 0.0
    agent.q_table[0, 1] = 1.0
    agent.q_table[0, 2] = 0.5
    
    # With epsilon=0, should always select action 1 (highest Q-value)
    for _ in range(20):
        action = agent.select_action(state=0, epsilon=0.0)
        assert action == 1


def test_select_action_exploit_tie():
    """Test that the agent selects the first action in index order on ties."""
    agent = QLearningAgent(n_states=1, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.0)
    
    agent.q_table[0, 0] = 1.0
    agent.q_table[0, 1] = 1.0
    agent.q_table[0, 2] = 0.0
    
    # With epsilon=0 and a tie, should select action 0 (first in index order)
    for _ in range(20):
        action = agent.select_action(state=0, epsilon=0.0)
        assert action == 0


def test_select_action_exploit_initial_state():
    """Test that the agent selects a random action when all Q-values are zero."""
    agent = QLearningAgent(n_states=1, n_actions=3, alpha=0.1, gamma=0.9, epsilon=0.0)
    
    # All Q-values are 0.0 initially
    # Docstring says: "If the Q-values for the state are all zero (initial state), a random action is selected."
    # We can't assert exact value, but we can check that it's a valid action and that it's consistent with randomness
    # (though with seed we could predict, let's just check validity and type)
    action = agent.select_action(state=0, epsilon=0.0)
    assert isinstance(action, int)
    assert 0 <= action < 3


def test_select_action_explore():
    """Test that the agent explores (random action) with epsilon=1."""
    agent = QLearningAgent(n_states=1, n_actions=3, alpha=0.1, gamma=0.9, epsilon=1.0)
    
    agent.q_table[0, 0] = 100.0
    agent.q_table[0, 1] = 0.0
    agent.q_table[0, 2] = 0.0
    
    # With epsilon=1, should always select a random action, ignoring Q-values.
    # Run multiple times to ensure it doesn't always pick the same one (though unlikely to fail)
    actions = set()
    for _ in range(50):
        action = agent.select_action(state=0, epsilon=1.0)
        assert 0 <= action < 3
        actions.add(action)
    
    # With 50 trials and 3 actions, it is extremely likely (p ~ 0) that all 3 are seen
    assert len(actions) == 3
