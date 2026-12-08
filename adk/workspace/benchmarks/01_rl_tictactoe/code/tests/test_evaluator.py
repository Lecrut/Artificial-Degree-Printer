import pytest
import numpy as np
from unittest.mock import patch, MagicMock, call
from evaluator import evaluate_agent, evaluate_baseline
from environment import TicTacToeEnv
from agent import QLearningAgent
from baseline import RandomPolicy
from config import EXPLORATION_RATE_MIN, REWARD_WIN, REWARD_LOSE, REWARD_DRAW, REWARD_STEP


def _create_env_mock(winner, terminal_steps=1):
    """
    Create a mock TicTacToeEnv that simulates a game ending with the specified winner.
    The step method is configured to return done=True after terminal_steps calls.
    """
    env = MagicMock(spec=TicTacToeEnv)
    env.board = [[0] * 3 for _ in range(3)]
    env.current_player = 'X'
    env.reset.return_value = None
    call_count = {'count': 0}

    def step_side_effect(action):
        call_count['count'] += 1
        if call_count['count'] < terminal_steps:
            return (env.board, REWARD_STEP, False)
        if winner == 'X':
            return (env.board, REWARD_WIN, True)
        elif winner == 'O':
            return (env.board, REWARD_LOSE, True)
        else:
            return (env.board, REWARD_DRAW, True)
    env.step = MagicMock(side_effect=step_side_effect)
    return env


@patch('evaluator.check_winner')
@patch('evaluator.apply_move')
@patch('evaluator.is_terminal')
@patch('evaluator.get_valid_moves')
@patch('evaluator.RandomPolicy')
@patch('evaluator.QLearningAgent')
@patch('evaluator.TicTacToeEnv')
class TestEvaluateAgent:

    def test_agent_win_rate_positive(self, mock_env, mock_agent, mock_opponent, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that evaluate_agent returns win_rate == 1.0 when the agent wins all games.
        """
        env_instance = mock_env.return_value
        # Simulate a game where X (agent) wins immediately
        env_instance.step = MagicMock(return_value=(None, REWARD_WIN, True))
        mock_agent.return_value.get_action.return_value = 0
        mock_opponent.return_value.get_action.return_value = 1
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = 'X'
        
        result = evaluate_agent(seed=42, num_episodes=5)
        assert result['win_rate'] == pytest.approx(1.0)

    def test_agent_loss_win_rate_zero(self, mock_env, mock_agent, mock_opponent, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that evaluate_agent returns win_rate == 0.0 when the agent loses all games.
        """
        env_instance = mock_env.return_value
        # Simulate a game where X (agent) loses immediately
        env_instance.step = MagicMock(return_value=(None, REWARD_LOSE, True))
        mock_agent.return_value.get_action.return_value = 0
        mock_opponent.return_value.get_action.return_value = 1
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = 'O'
        
        result = evaluate_agent(seed=42, num_episodes=5)
        assert result['win_rate'] == pytest.approx(0.0)

    def test_agent_draw_win_rate_zero(self, mock_env, mock_agent, mock_opponent, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that evaluate_agent returns win_rate == 0.0 when the agent draws all games.
        """
        env_instance = mock_env.return_value
        # Simulate a game where the result is a draw
        env_instance.step = MagicMock(return_value=(None, REWARD_DRAW, True))
        mock_agent.return_value.get_action.return_value = 0
        mock_opponent.return_value.get_action.return_value = 1
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = None
        
        result = evaluate_agent(seed=42, num_episodes=5)
        assert result['win_rate'] == pytest.approx(0.0)

    def test_agent_returns_expected_keys(self, mock_env, mock_agent, mock_opponent, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that evaluate_agent returns a dictionary with the required keys and correct types.
        """
        env_instance = mock_env.return_value
        env_instance.step = MagicMock(return_value=(None, REWARD_WIN, True))
        mock_agent.return_value.get_action.return_value = 0
        mock_opponent.return_value.get_action.return_value = 1
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = 'X'
        
        result = evaluate_agent(seed=42, num_episodes=1)
        assert 'win_rate' in result
        assert 'average_reward' in result
        assert 'convergence_step' in result
        
        assert isinstance(result['win_rate'], float)
        assert isinstance(result['average_reward'], float)
        assert isinstance(result['convergence_step'], float)

    def test_agent_convergence_step_zero_on_no_improvement(self, mock_env, mock_agent, mock_opponent, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that convergence_step is 0.0 when performance is constant (no improvement observed).
        This happens when the agent gets the same result (e.g., draw) in every episode.
        """
        env_instance = mock_env.return_value
        env_instance.step = MagicMock(return_value=(None, REWARD_DRAW, True))
        mock_agent.return_value.get_action.return_value = 0
        mock_opponent.return_value.get_action.return_value = 1
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = None
        
        result = evaluate_agent(seed=42, num_episodes=5)
        assert result['convergence_step'] == pytest.approx(0.0)


@patch('evaluator.check_winner')
@patch('evaluator.apply_move')
@patch('evaluator.is_terminal')
@patch('evaluator.get_valid_moves')
@patch('evaluator.RandomPolicy')
@patch('evaluator.TicTacToeEnv')
class TestEvaluateBaseline:

    def test_baseline_win_rate_positive(self, mock_env, mock_random_policy, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that evaluate_baseline returns win_rate == 1.0 when X (baseline) wins all games.
        """
        env_instance = mock_env.return_value
        env_instance.step = MagicMock(return_value=(None, REWARD_WIN, True))
        mock_random_policy.return_value.get_action.return_value = 0
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = 'X'
        
        result = evaluate_baseline(num_episodes=5)
        assert result['win_rate'] == pytest.approx(1.0)

    def test_baseline_win_rate_zero_on_loss(self, mock_env, mock_random_policy, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that evaluate_baseline returns win_rate == 0.0 when X (baseline) loses all games.
        """
        env_instance = mock_env.return_value
        env_instance.step = MagicMock(return_value=(None, REWARD_LOSE, True))
        mock_random_policy.return_value.get_action.return_value = 0
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = 'O'
        
        result = evaluate_baseline(num_episodes=5)
        assert result['win_rate'] == pytest.approx(0.0)

    def test_baseline_returns_expected_keys(self, mock_env, mock_random_policy, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that evaluate_baseline returns a dictionary with the required keys and correct types.
        """
        env_instance = mock_env.return_value
        env_instance.step = MagicMock(return_value=(None, REWARD_WIN, True))
        mock_random_policy.return_value.get_action.return_value = 0
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = 'X'
        
        result = evaluate_baseline(num_episodes=1)
        assert 'win_rate' in result
        assert 'average_reward' in result
        assert 'convergence_step' in result
        
        assert isinstance(result['win_rate'], float)
        assert isinstance(result['average_reward'], float)
        assert isinstance(result['convergence_step'], float)

    def test_baseline_convergence_step_zero_on_no_improvement(self, mock_env, mock_random_policy, mock_valid_moves, mock_is_terminal, mock_apply_move, mock_check_winner):
        """
        Test that convergence_step is 0.0 when performance is constant (no improvement observed).
        """
        env_instance = mock_env.return_value
        env_instance.step = MagicMock(return_value=(None, REWARD_DRAW, True))
        mock_random_policy.return_value.get_action.return_value = 0
        mock_valid_moves.return_value = [0, 1, 2, 3, 4, 5, 6, 7, 8]
        mock_is_terminal.return_value = True
        mock_check_winner.return_value = None
        
        result = evaluate_baseline(num_episodes=5)
        assert result['convergence_step'] == pytest.approx(0.0)
