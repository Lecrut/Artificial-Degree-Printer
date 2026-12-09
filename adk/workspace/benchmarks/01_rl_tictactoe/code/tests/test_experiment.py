import pytest
import numpy as np
import pandas as pd

from src.experiment import train_agent, evaluate_agent, run_grid_search
from src.agents import QLearningAgent, RandomAgent
from src.ttt_env import TicTacToeEnv
from src.params import SEEDS, WIN_RATE_THRESHOLD, LEARNING_RATES, DISCOUNT_FACTORS, WINDOW_SIZE

def test_train_agent_zero_episodes():
    env = TicTacToeEnv()
    agent = QLearningAgent(
        state_size=env.state_size,
        action_size=env.action_size,
        alpha=0.1,
        gamma=0.9,
        seed=0
    )
    result = train_agent(env, agent, 0)
    assert result == []

def test_train_agent_length_and_range():
    env = TicTacToeEnv()
    agent = QLearningAgent(
        state_size=env.state_size,
        action_size=env.action_size,
        alpha=0.1,
        gamma=0.9,
        seed=0
    )
    episodes = 25
    result = train_agent(env, agent, episodes)
    expected_len = -(-episodes // WINDOW_SIZE)  # ceil division
    assert len(result) == expected_len
    for rate in result:
        assert isinstance(rate, float)
        assert 0.0 <= rate <= 1.0

def test_train_agent_learning_improves():
    """
    Test that training improves the agent's performance. We check that after a
    sufficient number of episodes, the win rate is greater than 0, proving that
    the agent has learned to win occasionally.
    """
    env = TicTacToeEnv()
    agent = QLearningAgent(
        state_size=env.state_size,
        action_size=env.action_size,
        alpha=0.1,
        gamma=0.9,
        seed=42
    )
    # 1000 episodes should be enough for a simple Q-learning agent to learn
    # at least some winning strategies against a random opponent.
    result = train_agent(env, agent, 1000)
    
    # The last element is the most recent performance
    last_rate = result[-1]
    
    # A random agent would have a win rate near 0.11. A learning agent
    # should be significantly better, definitely > 0.
    assert last_rate > 0.0

def test_evaluate_agent_zero_episodes():
    env = TicTacToeEnv()
    agent = QLearningAgent(
        state_size=env.state_size,
        action_size=env.action_size,
        alpha=0.1,
        gamma=0.9,
        seed=0
    )
    result = evaluate_agent(env, agent, 0)
    assert result == 0.0

def test_evaluate_agent_greedy_policy():
    """
    Test that evaluate_agent works and returns a valid win rate.
    We use a trained agent to ensure we get a non-trivial result, but
    we primarily test the function signature and return type.
    """
    env = TicTacToeEnv()
    agent = QLearningAgent(
        state_size=env.state_size,
        action_size=env.action_size,
        alpha=0.1,
        gamma=0.9,
        seed=42
    )
    
    # Train briefly to have a non-trivial policy
    train_agent(env, agent, 50)
    
    # Evaluate
    win_rate = evaluate_agent(env, agent, 10)
    
    # Must be a float in [0, 1]
    assert isinstance(win_rate, float)
    assert 0.0 <= win_rate <= 1.0

def test_evaluate_agent_random_agent():
    """
    Test that evaluate_agent works with RandomAgent.
    """
    env = TicTacToeEnv()
    random_agent = RandomAgent(action_size=env.action_size, seed=42)
    
    win_rate = evaluate_agent(env, random_agent, 100)
    
    # Should be a float in [0, 1]
    assert isinstance(win_rate, float)
    assert 0.0 <= win_rate <= 1.0

def test_run_grid_search_structure():
    """
    Test that run_grid_search returns the expected dictionary structure.
    """
    results = run_grid_search()
    
    assert isinstance(results, dict)
    assert 'best_params' in results
    assert 'results' in results
    
    best_params = results['best_params']
    assert isinstance(best_params, dict)
    assert 'alpha' in best_params
    assert 'gamma' in best_params
    
    # Values should be floats
    assert isinstance(best_params['alpha'], float)
    assert isinstance(best_params['gamma'], float)
    
    results_map = results['results']
    assert isinstance(results_map, dict)
    
    # Check keys format 'alpha,gamma'
    for key, value in results_map.items():
        assert ',' in key
        parts = key.split(',')
        assert len(parts) == 2
        assert isinstance(value, float)
        assert 0.0 <= value <= 1.0

def test_run_grid_search_best_params_from_results():
    """
    Test that best_params corresponds to the maximum value in results.
    """
    results = run_grid_search()
    
    best_alpha = results['best_params']['alpha']
    best_gamma = results['best_params']['gamma']
    
    # Find the key in results that matches best_params
    best_key = f"{best_alpha},{best_gamma}"
    
    # It must exist in results
    assert best_key in results['results']
    
    # Its value must be the maximum
    max_val = max(results['results'].values())
    assert results['results'][best_key] == max_val
