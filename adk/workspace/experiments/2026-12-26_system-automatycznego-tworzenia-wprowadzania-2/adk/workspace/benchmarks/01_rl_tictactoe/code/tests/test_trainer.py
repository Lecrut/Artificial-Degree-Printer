import pytest
import numpy as np
from tic_tac_toe import TicTacToeEnv
from q_learning_agent import QLearningAgent, INITIAL_Q_VALUE
from trainer import train_agent, train_single_config


def test_train_agent_returns_correct_types_and_shape():
    env = TicTacToeEnv()
    agent = QLearningAgent(learning_rate=0.1, epsilon=0.2, gamma=0.95, seed=42)
    result = train_agent(env, agent, n_episodes=5, seed=42)
    assert isinstance(result, tuple)
    assert len(result) == 2
    reward_history, returned_agent = result
    assert isinstance(reward_history, list)
    assert len(reward_history) == 5
    for reward in reward_history:
        assert isinstance(reward, (int, float))
        assert not np.isnan(reward)
    assert returned_agent is agent


def test_train_agent_zero_episodes_returns_empty_list():
    env = TicTacToeEnv()
    agent = QLearningAgent(learning_rate=0.1, epsilon=0.2, gamma=0.95, seed=42)
    reward_history, returned_agent = train_agent(env, agent, n_episodes=0, seed=42)
    assert reward_history == []
    assert returned_agent is agent


def test_train_agent_updates_q_table_with_training():
    env = TicTacToeEnv()
    agent = QLearningAgent(learning_rate=0.5, epsilon=0.3, gamma=0.95, seed=123)
    _, returned_agent = train_agent(env, agent, n_episodes=150, seed=123)
    assert len(returned_agent.q_table) > 0
    non_initial_count = sum(
        1 for val in returned_agent.q_table.values()
        if abs(val - INITIAL_Q_VALUE) > 1e-9
    )
    assert non_initial_count > 0


def test_train_agent_is_deterministic_with_same_seed():
    env1 = TicTacToeEnv()
    agent1 = QLearningAgent(learning_rate=0.1, epsilon=0.2, gamma=0.95, seed=7)
    history1, _ = train_agent(env1, agent1, n_episodes=20, seed=7)

    env2 = TicTacToeEnv()
    agent2 = QLearningAgent(learning_rate=0.1, epsilon=0.2, gamma=0.95, seed=7)
    history2, _ = train_agent(env2, agent2, n_episodes=20, seed=7)

    assert len(history1) == len(history2)
    for r1, r2 in zip(history1, history2):
        assert r1 == r2


def test_train_single_config_returns_correct_types_and_shape():
    reward_history, agent = train_single_config(
        learning_rate=0.1, epsilon=0.2, gamma=0.95, n_episodes=10, seed=42
    )
    assert isinstance(reward_history, list)
    assert len(reward_history) == 10
    for reward in reward_history:
        assert isinstance(reward, (int, float))
        assert not np.isnan(reward)
    assert isinstance(agent, QLearningAgent)


def test_train_single_config_sets_hyperparameters_on_agent():
    lr, eps, g = 0.25, 0.15, 0.99
    _, agent = train_single_config(
        learning_rate=lr, epsilon=eps, gamma=g, n_episodes=3, seed=42
    )
    assert agent.learning_rate == lr
    assert agent.epsilon == eps
    assert agent.gamma == g


def test_train_single_config_zero_episodes_returns_empty_history_and_empty_q_table():
    reward_history, agent = train_single_config(
        learning_rate=0.1, epsilon=0.2, gamma=0.95, n_episodes=0, seed=42
    )
    assert reward_history == []
    assert len(agent.q_table) == 0


def test_train_single_config_is_deterministic():
    history1, agent1 = train_single_config(
        learning_rate=0.1, epsilon=0.2, gamma=0.95, n_episodes=20, seed=42
    )
    history2, agent2 = train_single_config(
        learning_rate=0.1, epsilon=0.2, gamma=0.95, n_episodes=20, seed=42
    )
    assert len(history1) == len(history2)
    for r1, r2 in zip(history1, history2):
        assert r1 == r2
    assert set(agent1.q_table.keys()) == set(agent2.q_table.keys())
    for key in agent1.q_table:
        assert agent1.q_table[key] == agent2.q_table[key]


def test_train_single_config_learns_positive_rewards_with_training():
    """After sufficient training the agent should accumulate some positive rewards,
    proving the Q-learning update loop actually improves behavior."""
    reward_history, _ = train_single_config(
        learning_rate=0.5, epsilon=0.2, gamma=0.95, n_episodes=500, seed=99
    )
    assert len(reward_history) == 500
    late_rewards = reward_history[-50:]
    assert any(r > 0 for r in late_rewards), (
        "No positive reward in last 50 episodes - agent did not learn"
    )
