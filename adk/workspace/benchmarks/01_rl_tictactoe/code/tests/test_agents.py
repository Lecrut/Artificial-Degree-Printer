import pytest
import numpy as np
from src.agents import QLearningAgent, RandomAgent
from src.parameters import ALPHA, GAMMA, EPS_START, EPS_END, EPS_DECAY

class TestQLearningAgent:
    def test_initialization(self):
        """Tests that the agent is initialized with correct parameters and empty data structures."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        assert agent.alpha == ALPHA
        assert agent.gamma == GAMMA
        assert agent.epsilon == EPS_START
        assert agent.q_table == {}
        assert agent.epsilon_history == []

    def test_choose_action_empty_valid_actions_raises_error(self):
        """Tests that choosing an action with an empty list of valid actions raises a ValueError."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        with pytest.raises(ValueError):
            agent.choose_action(state=0, valid_actions=[], greedy=False)

    def test_choose_action_returns_valid_action_greedy(self):
        """Tests that greedy action selection returns an action from the valid list."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        valid_actions = [1, 2, 3]
        action = agent.choose_action(state=0, valid_actions=valid_actions, greedy=True)
        assert action in valid_actions
        assert isinstance(action, int)

    def test_choose_action_greedy_picks_max_q_value(self):
        """Tests that greedy selection picks the action with the maximum Q-value."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        # Manually set Q-values to determine the max
        agent.q_table = {0: {1: 1.0, 2: 5.0, 3: -1.0}}
        
        valid_actions = [1, 2, 3]
        action = agent.choose_action(state=0, valid_actions=valid_actions, greedy=True)
        assert action == 2

    def test_update_initialization_and_value(self):
        """Tests that the Q-table is initialized for unseen states and updated correctly.
        
        Scenario:
        state = 0, action = 1, reward = 1.0, next_state = 1, done = False.
        next_state Q-values are initially 0 (unseen). Max Q is 0.
        Target = 1.0 + GAMMA * 0 = 1.0.
        Q[0][1] = 0 + ALPHA * (1.0 - 0) = ALPHA.
        """
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        agent.update(state=0, action=1, reward=1.0, next_state=1, done=False)
        
        assert 0 in agent.q_table
        assert 1 in agent.q_table[0]
        assert np.isclose(agent.q_table[0][1], ALPHA)

    def test_update_with_next_state_values(self):
        """Tests Q-update when the next state has existing Q-values."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        # Pre-populate next state
        agent.q_table = {1: {0: 2.0, 1: 5.0, 2: -1.0}}
        
        agent.update(state=0, action=1, reward=1.0, next_state=1, done=False)
        
        # Max Q in next state (1) is 5.0
        # Target = 1.0 + GAMMA * 5.0
        # Q[0][1] = 0 + ALPHA * (1.0 + 5.0 * GAMMA)
        expected_q = ALPHA * (1.0 + 5.0 * GAMMA)
        assert np.isclose(agent.q_table[0][1], expected_q)

    def test_update_done_episode(self):
        """Tests Q-update when the episode is done (no future reward)."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        agent.update(state=0, action=1, reward=2.0, next_state=1, done=True)
        
        # Target = 2.0
        # Q[0][1] = ALPHA * 2.0
        expected_q = ALPHA * 2.0
        assert np.isclose(agent.q_table[0][1], expected_q)

    def test_epsilon_decay(self):
        """Tests that epsilon decays exponentially when above EPS_END."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        
        # Initial epsilon
        eps_0 = agent.epsilon
        
        # Call choose_action
        agent.choose_action(state=0, valid_actions=[1], greedy=True)
        
        # Expected epsilon after decay: EPS_START * (1 - EPS_DECAY)
        # Since EPS_START is usually significantly larger than EPS_END, decay should occur.
        expected_eps = EPS_START * (1 - EPS_DECAY)
        
        # Floor check
        if expected_eps < EPS_END:
            expected_eps = EPS_END

        assert np.isclose(agent.epsilon, expected_eps)

    def test_epsilon_floor(self):
        """Tests that epsilon does not decay below EPS_END."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_END)
        
        agent.choose_action(state=0, valid_actions=[1], greedy=True)
        
        assert agent.epsilon == EPS_END

    def test_reset_epsilon(self):
        """Tests that epsilon and history are reset to initial values."""
        agent = QLearningAgent(ALPHA, GAMMA, EPS_START)
        
        # Perform some updates to change state
        agent.update(0, 1, 1.0, 1, False)
        agent.choose_action(0, [1], True)
        
        # Reset
        agent.reset_epsilon()
        
        assert agent.epsilon == EPS_START
        assert agent.epsilon_history == []

class TestRandomAgent:
    def test_choose_action_empty_valid_actions_raises_error(self):
        """Tests that choosing an action with an empty list of valid actions raises a ValueError."""
        agent = RandomAgent()
        with pytest.raises(ValueError):
            agent.choose_action(state=0, valid_actions=[], greedy=False)

    def test_choose_action_returns_valid_action(self):
        """Tests that the random agent returns an action from the valid list."""
        agent = RandomAgent()
        valid_actions = [1, 2, 3]
        
        # Run multiple times to ensure it doesn't crash and always picks from the list
        for _ in range(10):
            action = agent.choose_action(state=0, valid_actions=valid_actions, greedy=False)
            assert action in valid_actions
            assert isinstance(action, int)
