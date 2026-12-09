import numpy as np
import pytest
from src.agents import QLearningAgent, RandomAgent, DEFAULT_EPSILON


def test_default_epsilon_is_positive_float():
    assert isinstance(DEFAULT_EPSILON, float)
    assert DEFAULT_EPSILON > 0.0


def test_ql_agent_init_attributes():
    agent = QLearningAgent(state_size=10, action_size=5, alpha=0.1, gamma=0.9, seed=42)
    assert agent.alpha == 0.1
    assert agent.gamma == 0.9
    assert isinstance(agent.rng, np.random.RandomState)
    assert agent.q_table.shape == (10, 5)
    assert np.all(agent.q_table == 0.0)


def test_ql_agent_deterministic_rng():
    agent1 = QLearningAgent(state_size=10, action_size=5, alpha=0.1, gamma=0.9, seed=123)
    agent2 = QLearningAgent(state_size=10, action_size=5, alpha=0.1, gamma=0.9, seed=123)
    # Check that the RNGs are in the same state by generating a random number
    assert agent1.rng.rand() == agent2.rng.rand()


def test_ql_agent_greedy_when_zero_epsilon():
    agent = QLearningAgent(state_size=2, action_size=3, alpha=0.1, gamma=0.9, seed=42)
    # Set specific Q-values to test greedy choice
    agent.q_table[0, 0] = 1.0
    agent.q_table[0, 1] = 2.0
    agent.q_table[0, 2] = 3.0
    # With epsilon=0, it should always pick the argmax (action 2)
    action = agent.choose_action(state=0, epsilon=0.0)
    assert action == 2


def test_ql_agent_random_when_high_epsilon():
    agent = QLearningAgent(state_size=2, action_size=3, alpha=0.1, gamma=0.9, seed=42)
    # With epsilon=1.0, it should pick randomly. 
    # We can't guarantee it won't pick the greedy action in one try, but over many tries it should explore.
    # Here we just check it returns a valid int.
    action = agent.choose_action(state=0, epsilon=1.0)
    assert 0 <= action < 3


def test_ql_agent_tie_breaking_randomness():
    agent = QLearningAgent(state_size=1, action_size=2, alpha=0.1, gamma=0.9, seed=0)
    # Tie between action 0 and 1 (both 0)
    # We call it multiple times to see if it explores both, since ties are broken randomly.
    actions = [agent.choose_action(state=0, epsilon=0.0) for _ in range(100)]
    # It must explore both actions at least once to satisfy "ties broken randomly"
    assert 0 in actions
    assert 1 in actions


def test_ql_agent_learn_update():
    agent = QLearningAgent(state_size=2, action_size=3, alpha=0.5, gamma=0.5, seed=42)
    
    state = 0
    action = 1
    reward = 1.0
    next_state = 1
    done = False
    
    # Initial Q-values are 0. 
    # max Q in next_state (state 1) is 0. 
    # target = reward + gamma * max_q_next = 1.0 + 0.5 * 0 = 1.0
    # old_q = 0.0
    # new_q = 0.0 + 0.5 * (1.0 - 0.0) = 0.5
    
    agent.learn(state, action, reward, next_state, done)
    assert agent.q_table[0, 1] == pytest.approx(0.5)

    # Now test done=True
    # max_q_next = 0
    # target = reward + 0 = 1.0
    # old_q = 0.5
    # new_q = 0.5 + 0.5 * (1.0 - 0.5) = 0.75
    
    done = True
    agent.learn(state, action, reward, next_state, done)
    assert agent.q_table[0, 1] == pytest.approx(0.75)


def test_ql_agent_learn_with_nonzero_next_state():
    agent = QLearningAgent(state_size=2, action_size=3, alpha=1.0, gamma=1.0, seed=42)
    # Set up next state Q-values
    agent.q_table[1, 0] = 2.0
    agent.q_table[1, 1] = 3.0
    agent.q_table[1, 2] = 1.0
    # max_q_next = 3.0
    
    state = 0
    action = 0
    reward = 1.0
    next_state = 1
    done = False
    
    # target = 1.0 + 1.0 * 3.0 = 4.0
    # old_q = 0.0
    # new_q = 0.0 + 1.0 * (4.0 - 0.0) = 4.0
    
    agent.learn(state, action, reward, next_state, done)
    assert agent.q_table[0, 0] == pytest.approx(4.0)


def test_random_agent_init_and_attributes():
    agent = RandomAgent(action_size=5, seed=42)
    assert isinstance(agent.rng, np.random.RandomState)


def test_random_agent_deterministic_rng():
    agent1 = RandomAgent(action_size=5, seed=123)
    agent2 = RandomAgent(action_size=5, seed=123)
    assert agent1.rng.rand() == agent2.rng.rand()


def test_random_agent_choose_action_range():
    agent = RandomAgent(action_size=10, seed=42)
    for _ in range(20):
        action = agent.choose_action(state=0, epsilon=0.5)
        assert 0 <= action < 10


def test_random_agent_ignores_state_and_epsilon():
    agent = RandomAgent(action_size=10, seed=42)
    # The behavior is determined by the RNG stream, not state or epsilon.
    # We can verify this by checking that different states/epsilons consume the RNG in the same order
    # and produce the same sequence if we reset the RNG, but simply checking the range is safer for unit tests
    # unless we mock the RNG. However, the docstring says "do not affect the random selection".
    # A strong test would be to check that calling with different states yields the same sequence 
    # if we control the RNG, but let's stick to basic validity and determinism.
    
    # Let's verify that the sequence of actions is the same for different states if we recreate the agent
    agent1 = RandomAgent(action_size=10, seed=99)
    actions1 = [agent1.choose_action(state=0, epsilon=0.0) for _ in range(5)]
    
    agent2 = RandomAgent(action_size=10, seed=99)
    actions2 = [agent2.choose_action(state=1, epsilon=1.0) for _ in range(5)]
    
    # Since the RNG is consumed in the same order, and state/epsilon don't change the random draw,
    # the actions should be identical.
    assert actions1 == actions2
