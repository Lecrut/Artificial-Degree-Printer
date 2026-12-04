import pytest
from unittest.mock import patch, MagicMock
from src.evaluator import evaluate_agents
from src.q_learning_agent import QLearningAgent

def test_evaluate_agents_determinism():
    """Zwraca identyczne wyniki dla tego samego ziarna losowości."""
    q_agent = MagicMock(spec=['choose_action'])
    q_agent.choose_action.return_value = 0
    with patch('src.evaluator.TicTacToeEnv') as MockEnv:
        mock_env = MockEnv.return_value
        mock_env.reset.return_value = None
        mock_env.step.return_value = (0.0, 1.0)
        result1 = evaluate_agents(q_agent, test_episodes=10, seed=123)
        result2 = evaluate_agents(q_agent, test_episodes=10, seed=123)
    assert result1.keys() == result2.keys()
    for key in result1:
        assert result1[key] == result2[key]

def test_evaluate_agents_structure():
    """Sprawdza strukturę zwracanego słownika."""
    q_agent = MagicMock(spec=['choose_action'])
    q_agent.choose_action.return_value = 0
    with patch('src.evaluator.TicTacToeEnv') as MockEnv:
        mock_env = MockEnv.return_value
        mock_env.reset.return_value = None
        mock_env.step.return_value = (0.0, 1.0)
        result = evaluate_agents(q_agent, test_episodes=10, seed=123)
    assert isinstance(result, dict)
    assert 'q_learner_vs_random' in result
    assert 'random_vs_random' in result
    for key in ['q_learner_vs_random', 'random_vs_random']:
        assert isinstance(result[key], dict)
        assert 'win_rate' in result[key]
        assert 'loss_rate' in result[key]
        assert 'draw_rate' in result[key]
        assert isinstance(result[key]['win_rate'], float)
        assert isinstance(result[key]['loss_rate'], float)
        assert isinstance(result[key]['draw_rate'], float)

def test_evaluate_agents_metric_constraints():
    """Sprawdza, że metryki leżą w zakresie [0, 1] i suma wynosi 1.0."""
    q_agent = MagicMock(spec=['choose_action'])
    q_agent.choose_action.return_value = 0
    with patch('src.evaluator.TicTacToeEnv') as MockEnv:
        mock_env = MockEnv.return_value
        mock_env.reset.return_value = None
        mock_env.step.return_value = (0.0, 1.0)
        result = evaluate_agents(q_agent, test_episodes=10, seed=123)
    for key in ['q_learner_vs_random', 'random_vs_random']:
        metrics = result[key]
        assert 0.0 <= metrics['win_rate'] <= 1.0
        assert 0.0 <= metrics['loss_rate'] <= 1.0
        assert 0.0 <= metrics['draw_rate'] <= 1.0
        total = metrics['win_rate'] + metrics['loss_rate'] + metrics['draw_rate']
        assert abs(total - 1.0) < 1e-09

def test_evaluate_agents_all_wins():
    """Sprawdza, że wygrywa 100% epizodów, jeśli agent X zawsze wygrywa."""
    q_agent = MagicMock(spec=['choose_action'])
    q_agent.choose_action.return_value = 0
    with patch('src.evaluator.TicTacToeEnv') as MockEnv:
        mock_env = MockEnv.return_value
        mock_env.reset.return_value = None
        # step zwraca tuple: (next_state, reward, done, info)
        mock_env.step.return_value = (None, 1.0, True, {})
        result = evaluate_agents(q_agent, test_episodes=10, seed=123)
    assert result['q_learner_vs_random']['win_rate'] == 1.0
    assert result['q_learner_vs_random']['loss_rate'] == 0.0
    assert result['q_learner_vs_random']['draw_rate'] == 0.0

def test_evaluate_agents_all_losses():
    """Sprawdza, że przegrywa 100% epizodów, jeśli agent X zawsze przegrywa."""
    q_agent = MagicMock(spec=['choose_action'])
    q_agent.choose_action.return_value = 0
    with patch('src.evaluator.TicTacToeEnv') as MockEnv:
        mock_env = MockEnv.return_value
        mock_env.reset.return_value = None
        # step zwraca tuple: (next_state, reward, done, info)
        mock_env.step.return_value = (None, -1.0, True, {})
        result = evaluate_agents(q_agent, test_episodes=10, seed=123)
    assert result['q_learner_vs_random']['loss_rate'] == 1.0
    assert result['q_learner_vs_random']['win_rate'] == 0.0
    assert result['q_learner_vs_random']['draw_rate'] == 0.0

def test_evaluate_agents_all_draws():
    """Sprawdza, że remisuje 100% epizodów, jeśli agent X zawsze remisuje."""
    q_agent = MagicMock(spec=['choose_action'])
    q_agent.choose_action.return_value = 0
    with patch('src.evaluator.TicTacToeEnv') as MockEnv:
        mock_env = MockEnv.return_value
        mock_env.reset.return_value = None
        # step zwraca tuple: (next_state, reward, done, info)
        mock_env.step.return_value = (None, 0.0, True, {})
        result = evaluate_agents(q_agent, test_episodes=10, seed=123)
    assert result['q_learner_vs_random']['draw_rate'] == 1.0
    assert result['q_learner_vs_random']['win_rate'] == 0.0
    assert result['q_learner_vs_random']['loss_rate'] == 0.0
