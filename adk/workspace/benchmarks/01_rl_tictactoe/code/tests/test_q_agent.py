import pytest
import numpy as np
from src.q_agent import QLearningAgent

class TestQLearningAgent:
    def test_initialization_constants(self):
        """Test that the agent initializes with default parameters and correct initial state."""
        agent = QLearningAgent(seed=42)
        assert agent.q_table == {}
        # epsilon should be initialized to epsilon_start (default 1.0 based on standard RL conventions if not overridden)
        assert agent.epsilon == pytest.approx(1.0)

    def test_initialization_custom_params(self):
        """Test that the agent accepts custom parameters."""
        agent = QLearningAgent(
            learning_rate=0.1,
            discount_factor=0.9,
            epsilon_start=0.5,
            epsilon_min=0.05,
            epsilon_decay=0.95,
            seed=42
        )
        assert agent.epsilon == pytest.approx(0.5)
        assert agent.q_table == {}

    def test_get_q_value_unseen(self):
        """Test that get_q_value returns 0.0 for unseen state-action pairs."""
        agent = QLearningAgent(seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        assert agent.get_q_value(state, 0) == 0.0
        assert agent.get_q_value(state, 1) == 0.0

    def test_choose_action_unseen_state(self):
        """Test that choose_action returns a valid action from the available list."""
        agent = QLearningAgent(seed=42)
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        available_actions = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        action = agent.choose_action(state, available_actions)
        assert action in available_actions
        assert isinstance(action, int)

    def test_update_q_table_terminal(self):
        """Test that the update method modifies the q_table correctly for a terminal state."""
        agent = QLearningAgent(learning_rate=0.5, discount_factor=0.9, seed=42)
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = 1.0
        next_state = (1, 1, 0, 0, 0, 0, 0, 0, 0)
        terminal = True
        
        initial_q = agent.get_q_value(state, action)
        assert initial_q == 0.0
        
        agent.update(state, action, reward, next_state, terminal)
        # Q(s,a) = Q(s,a) + lr * (r + gamma * 0 - Q(s,a))
        # 0 + 0.5 * (1.0 + 0 - 0) = 0.5
        expected_q = 0.5
        assert agent.get_q_value(state, action) == pytest.approx(expected_q)

    def test_update_non_terminal_q_table(self):
        """Test that the update method correctly calculates max Q-value for non-terminal states."""
        agent = QLearningAgent(learning_rate=1.0, discount_factor=1.0, seed=42)
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        action = 0
        reward = 1.0
        next_state = (1, 1, 0, 0, 0, 0, 0, 0, 0)
        terminal = False
        
        # Populate next_state with Q values
        agent.update(next_state, 0, 5.0, (0,0,0,0,0,0,0,0,0), True) # Q(next, 0) = 5.0
        agent.update(next_state, 1, 2.0, (0,0,0,0,0,0,0,0,0), True) # Q(next, 1) = 2.0
        
        agent.update(state, action, reward, next_state, terminal)
        # Max Q(next) is 5.0
        # Q(s,a) = 0 + 1.0 * (1.0 + 1.0 * 5.0 - 0) = 6.0
        expected_q = 6.0
        assert agent.get_q_value(state, action) == pytest.approx(expected_q)

    def test_decay_epsilon(self):
        """Test that decay_epsilon reduces epsilon by the decay factor but not below min."""
        agent = QLearningAgent(
            epsilon_start=1.0,
            epsilon_min=0.1,
            epsilon_decay=0.5,
            seed=42
        )
        initial_epsilon = agent.epsilon
        assert initial_epsilon == pytest.approx(1.0)
        
        agent.decay_epsilon()
        assert agent.epsilon == pytest.approx(0.5)
        
        agent.decay_epsilon()
        assert agent.epsilon == pytest.approx(0.25)
        
        agent.decay_epsilon()
        assert agent.epsilon == pytest.approx(0.125)
        
        agent.decay_epsilon()
        # 0.125 * 0.5 = 0.0625, which is < 0.1, so it should be clamped to 0.1
        assert agent.epsilon == pytest.approx(0.1)
        
        agent.decay_epsilon()
        assert agent.epsilon == pytest.approx(0.1)

    def test_reset_q_table(self):
        """Test that reset_q_table clears the q_table."""
        agent = QLearningAgent(seed=42)
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        agent.update(state, 0, 1.0, (0,0,0,0,0,0,0,0,0), True)
        assert len(agent.q_table) > 0
        
        agent.reset_q_table()
        assert agent.q_table == {}
        assert agent.get_q_value(state, 0) == 0.0

    def test_deterministic_action_with_high_exploitation(self):
        """Test that when epsilon is very low, the agent exploits the best action."""
        agent = QLearningAgent(
            learning_rate=1.0,
            discount_factor=1.0,
            epsilon_start=1.0,
            epsilon_min=0.01,
            seed=42
        )
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        actions = [0, 1]
        
        # Make action 0 much better than action 1
        agent.update(state, 0, 10.0, (0,0,0,0,0,0,0,0,0), True)
        agent.update(state, 1, 1.0, (0,0,0,0,0,0,0,0,0), True)
        
        # Set epsilon to a very low value to force exploitation
        agent.epsilon = 0.01
        
        actions_chosen = [agent.choose_action(state, actions) for _ in range(100)]
        
        # With epsilon 0.01, most actions should be the best one (0).
        # We expect the majority to be 0. It is extremely unlikely to get 0 if the policy was random or exploiting 1.
        count_zero = actions_chosen.count(0)
        assert count_zero > 80 # Should be approx 99

    def test_reproducibility(self):
        """Test that two agents with the same seed produce the same sequence of random choices."""
        agent1 = QLearningAgent(seed=123)
        agent2 = QLearningAgent(seed=123)
        
        state = (0, 0, 0, 0, 0, 0, 0, 0, 0)
        available_actions = [0, 1, 2]
        
        actions_1 = [agent1.choose_action(state, available_actions) for _ in range(10)]
        actions_2 = [agent2.choose_action(state, available_actions) for _ in range(10)]
        
        assert actions_1 == actions_2
