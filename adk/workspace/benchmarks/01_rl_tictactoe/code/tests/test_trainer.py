import numpy as np
from trainer import train_agent
from config import NUM_TRAINING_EPISODES

def test_train_agent_returns_correct_structure():
    """Test that train_agent returns a dict with expected keys and types."""
    seed = 42
    result = train_agent(seed)
    assert isinstance(result, dict)
    assert 'training_rewards' in result
    assert 'win_counts' in result
    assert 'convergence_step' in result
    assert isinstance(result['training_rewards'], list)
    assert isinstance(result['win_counts'], list)
    assert isinstance(result['convergence_step'], int)
    for reward in result['training_rewards']:
        assert isinstance(reward, float)
    for count in result['win_counts']:
        assert isinstance(count, int)
    assert len(result['training_rewards']) == NUM_TRAINING_EPISODES
    assert len(result['win_counts']) == NUM_TRAINING_EPISODES

def test_train_agent_improves():
    """Test that the agent improves over time (positive test for training behavior)."""
    seed = 42
    result = train_agent(seed)
    n = len(result['win_counts'])
    q = n // 4
    first_quarter_wins = sum(result['win_counts'][:q]) / q if q > 0 else 0
    last_quarter_wins = sum(result['win_counts'][-q:]) / q if q > 0 else 0
    assert last_quarter_wins > first_quarter_wins

def test_train_agent_convergence_step_valid():
    """Test that convergence step is a valid index."""
    seed = 42
    result = train_agent(seed)
    convergence = result['convergence_step']
    assert 0 <= convergence < NUM_TRAINING_EPISODES

def test_train_agent_rewards_in_range():
    """Test that rewards are in reasonable range."""
    seed = 42
    result = train_agent(seed)
    for reward in result['training_rewards']:
        assert -1.0 <= reward <= 1.0
