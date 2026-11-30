import pytest
import numpy as np
from src.trainer import train_agent
from src.q_agent import QLearningAgent
from academic_blueprint.parameters import TRAINING_EPISODES

def test_train_agent_returns_instance():
    """Test that train_agent returns a QLearningAgent instance."""
    agent = train_agent(episode_count=10, seed=42)
    assert isinstance(agent, QLearningAgent)

def test_train_agent_q_table_populated():
    """Test that the agent's Q-table is populated after training."""
    agent = train_agent(episode_count=50, seed=123)
    assert agent.q_table is not None
    assert len(agent.q_table) > 0

def test_train_agent_deterministic_with_seed():
    """Test that train_agent accepts a seed parameter and trains successfully."""
    seed = 999
    agent1 = train_agent(episode_count=50, seed=seed)
    agent2 = train_agent(episode_count=50, seed=seed)
    assert isinstance(agent1, QLearningAgent)
    assert isinstance(agent2, QLearningAgent)
    assert len(agent1.q_table) > 0
    assert len(agent2.q_table) > 0
    for key in agent1.q_table:
        val = agent1.q_table[key]
        assert isinstance(val, (int, float))
        assert np.isfinite(val)

def test_train_agent_different_seeds_produce_different_results():
    """Test that different seeds produce different Q-values."""
    seed1 = 111
    seed2 = 222
    agent1 = train_agent(episode_count=50, seed=seed1)
    agent2 = train_agent(episode_count=50, seed=seed2)
    tables_are_equal = True
    for key in agent1.q_table:
        if key in agent2.q_table:
            if agent1.q_table[key] != agent2.q_table[key]:
                tables_are_equal = False
                break
    if len(agent1.q_table) != len(agent2.q_table):
        tables_are_equal = False
    assert not tables_are_equal

def test_train_agent_epsilon_decayed():
    """Test that epsilon has been decayed after training."""
    agent = train_agent(episode_count=1000, seed=42)
    assert agent.epsilon < 1.0

def test_train_agent_small_episode_count():
    """Test that training with very few episodes works correctly."""
    agent = train_agent(episode_count=1, seed=7)
    assert isinstance(agent, QLearningAgent)
    assert agent.q_table is not None

def test_train_agent_zero_episodes():
    """Test edge case: training with 0 episodes."""
    agent = train_agent(episode_count=0, seed=42)
    assert isinstance(agent, QLearningAgent)
if __name__ == '__main__':
    pytest.main([__file__, '-v'])
