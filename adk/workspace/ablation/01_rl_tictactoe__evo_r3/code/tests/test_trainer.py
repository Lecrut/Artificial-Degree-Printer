import pytest
import numpy as np
from trainer import train_agent, evaluate_agent
from agents import QLearningAgent
from game import TicTacToe, PLAYER, REWARD_WIN, REWARD_LOSS, REWARD_DRAW
from parameters import TRAINING_EPISODES, EVALUATION_EPISODES

def test_train_agent_returns_correct_structure():
    metrics, history = train_agent(0.1, 'none', seed=42, training_episodes=2)
    assert isinstance(metrics, dict)
    assert isinstance(history, dict)
    assert 'win_rate' in metrics
    assert 'episodes_to_80pct' in metrics
    assert 'mean_reward' in metrics
    assert 'avg_episode_length' in metrics
    assert 'episode' in history
    assert 'win_rate' in history

def test_train_agent_metrics_types():
    metrics, history = train_agent(0.1, 'linear', seed=42, training_episodes=5)
    assert isinstance(metrics['win_rate'], float)
    assert isinstance(metrics['episodes_to_80pct'], int)
    assert isinstance(metrics['mean_reward'], float)
    assert isinstance(metrics['avg_episode_length'], float)
    assert isinstance(history['episode'], list)
    assert isinstance(history['win_rate'], list)

def test_train_agent_metrics_ranges():
    metrics, history = train_agent(0.3, 'exponential', seed=42, training_episodes=10)
    assert 0.0 <= metrics['win_rate'] <= 1.0
    assert -1.0 <= metrics['mean_reward'] <= 1.0
    assert metrics['avg_episode_length'] >= 1.0
    assert metrics['episodes_to_80pct'] >= -1
    for wr in history['win_rate']:
        assert 0.0 <= wr <= 1.0

def test_train_agent_determinism():
    m1, h1 = train_agent(0.1, 'linear', seed=42, training_episodes=5)
    m2, h2 = train_agent(0.1, 'linear', seed=42, training_episodes=5)
    assert m1 == m2
    assert h1 == h2

def test_train_agent_improves_learning():
    early_metrics, _ = train_agent(0.5, 'linear', seed=42, training_episodes=1)
    late_metrics, _ = train_agent(0.5, 'linear', seed=42, training_episodes=10000)
    assert late_metrics['mean_reward'] > early_metrics['mean_reward']

def test_train_agent_history_episode_starts_at_zero():
    _, history = train_agent(0.1, 'none', seed=42, training_episodes=1000)
    assert len(history['episode']) > 0
    assert history['episode'][0] == 0

def test_train_agent_history_lengths_match():
    _, history = train_agent(0.1, 'none', seed=42, training_episodes=5)
    assert len(history['episode']) == len(history['win_rate'])

def test_evaluate_agent_returns_correct_keys():
    agent = QLearningAgent(epsilon_initial=0.1, decay_schedule='none', seed=42)
    result = evaluate_agent(agent, evaluation_episodes=5, seed=0)
    assert isinstance(result, dict)
    assert 'win_rate' in result
    assert 'mean_reward' in result
    assert 'avg_episode_length' in result

def test_evaluate_agent_value_ranges():
    agent = QLearningAgent(epsilon_initial=0.1, decay_schedule='none', seed=42)
    result = evaluate_agent(agent, evaluation_episodes=10, seed=0)
    assert 0.0 <= result['win_rate'] <= 1.0
    assert -1.0 <= result['mean_reward'] <= 1.0
    assert 1.0 <= result['avg_episode_length'] <= 5.0

def test_evaluate_agent_zero_episodes():
    agent = QLearningAgent(epsilon_initial=0.1, decay_schedule='none', seed=42)
    result = evaluate_agent(agent, evaluation_episodes=0, seed=0)
    assert result['win_rate'] == 0.0
    assert result['mean_reward'] == 0.0
    assert result['avg_episode_length'] == 0.0

def test_evaluate_agent_does_not_modify_qtable():
    agent = QLearningAgent(epsilon_initial=0.1, decay_schedule='none', seed=42)
    qtable_snapshot = dict(agent.q_table)
    evaluate_agent(agent, evaluation_episodes=10, seed=0)
    assert agent.q_table == qtable_snapshot

def test_evaluate_agent_determinism():
    agent = QLearningAgent(epsilon_initial=0.1, decay_schedule='none', seed=42)
    r1 = evaluate_agent(agent, evaluation_episodes=20, seed=0)
    agent2 = QLearningAgent(epsilon_initial=0.1, decay_schedule='none', seed=42)
    r2 = evaluate_agent(agent2, evaluation_episodes=20, seed=0)
    assert r1 == r2

def test_evaluate_agent_on_trained_agent():
    _, _ = train_agent(0.3, 'linear', seed=42, training_episodes=50)
    agent = QLearningAgent(epsilon_initial=0.3, decay_schedule='linear', seed=42)
    game = TicTacToe()
    rng = np.random.RandomState(99)
    for _ in range(50):
        game.reset()
        while not game.is_terminal():
            state_key = game.state_key()
            legal = game.legal_moves()
            if not legal:
                break
            action = agent.select_action(legal, 0.0, state_key)
            game.step(action)
            if game.is_terminal():
                break
            legal = game.legal_moves()
            opp_action = rng.choice(legal)
            game.step(int(opp_action))
            if not game.is_terminal():
                sk = game.state_key()
                nsk = game.state_key()
                agent.update(sk, action, 0, nsk)
    result = evaluate_agent(agent, evaluation_episodes=20, seed=0)
    assert result['win_rate'] >= 0.0
    assert result['avg_episode_length'] >= 1.0
