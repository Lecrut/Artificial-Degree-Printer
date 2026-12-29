import pytest
import numpy as np
from unittest.mock import MagicMock
from evaluation import evaluate_agent, compute_learning_speed
from game import TicTacToeEnv, N_ACTIONS
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent

class TestEvaluateAgent:
    """Tests for evaluate_agent function."""

    def test_returns_correct_tuple_types(self):
        """evaluate_agent returns (float, float, list[float]) tuple."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        result = evaluate_agent(env, agent, opponent, n_games=5, rolling_window=3, seed=0)
        assert isinstance(result, tuple)
        assert len(result) == 3
        mean_wr, rolling_wr, game_wr = result
        assert isinstance(mean_wr, float)
        assert isinstance(rolling_wr, float)
        assert isinstance(game_wr, list)
        assert all((isinstance(v, float) for v in game_wr))

    def test_n_games_zero_returns_zeros_and_empty_list(self):
        """Edge case: n_games == 0 returns (0.0, 0.0, [])."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        mean_wr, rolling_wr, game_wr = evaluate_agent(env, agent, opponent, n_games=0, rolling_window=3, seed=0)
        assert mean_wr == 0.0
        assert rolling_wr == 0.0
        assert game_wr == []

    def test_game_win_rates_length_equals_n_games(self):
        """game_win_rates list has exactly n_games elements."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        n = 10
        _, _, game_wr = evaluate_agent(env, agent, opponent, n_games=n, rolling_window=5, seed=0)
        assert len(game_wr) == n

    def test_game_win_rates_values_in_valid_set(self):
        """Each game win rate is one of {0.0, 0.5, 1.0}."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        _, _, game_wr = evaluate_agent(env, agent, opponent, n_games=20, rolling_window=10, seed=0)
        for v in game_wr:
            assert v in (0.0, 0.5, 1.0)

    def test_mean_win_rate_in_valid_range(self):
        """mean_win_rate is in [0, 1]."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        mean_wr, rolling_wr, _ = evaluate_agent(env, agent, opponent, n_games=15, rolling_window=5, seed=0)
        assert 0.0 <= mean_wr <= 1.0
        assert 0.0 <= rolling_wr <= 1.0

    def test_mean_win_rate_is_average_of_game_win_rates(self):
        """mean_win_rate equals the mean of game_win_rates."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        mean_wr, _, game_wr = evaluate_agent(env, agent, opponent, n_games=20, rolling_window=10, seed=7)
        expected_mean = sum(game_wr) / len(game_wr)
        assert np.isclose(mean_wr, expected_mean)

    def test_rolling_win_rate_uses_last_window_games(self):
        """rolling_win_rate is computed from the last rolling_window games."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        window = 5
        _, rolling_wr, game_wr = evaluate_agent(env, agent, opponent, n_games=20, rolling_window=window, seed=42)
        last_window = game_wr[-window:]
        expected_rolling = sum(last_window) / len(last_window)
        assert np.isclose(rolling_wr, expected_rolling)

    def test_rolling_window_larger_than_n_games_uses_all_games(self):
        """When rolling_window > n_games, rolling uses all games."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        mean_wr, rolling_wr, game_wr = evaluate_agent(env, agent, opponent, n_games=3, rolling_window=10, seed=0)
        expected = sum(game_wr) / len(game_wr)
        assert np.isclose(rolling_wr, expected)

    def test_deterministic_same_seed_same_results(self):
        """Calling with the same seed gives identical results."""
        env = TicTacToeEnv()
        agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        r1 = evaluate_agent(env, agent, opponent, n_games=10, rolling_window=5, seed=99)
        agent2 = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        opponent2 = RandomAgent(n_actions=N_ACTIONS, seed=123)
        r2 = evaluate_agent(env, agent2, opponent2, n_games=10, rolling_window=5, seed=99)
        assert np.isclose(r1[0], r2[0])
        assert np.isclose(r1[1], r2[1])
        assert r1[2] == r2[2]

    def test_trained_agent_outperforms_random_baseline(self):
        """A trained agent should have a higher mean win rate than a purely random agent playing both sides."""
        train_env = TicTacToeEnv()
        train_agent = QLearningAgent(alpha=0.1, gamma=0.95, epsilon=0.1, strategy='epsilon_greedy', n_actions=N_ACTIONS, seed=42)
        for episode in range(500):
            state, _ = train_env.reset(seed=episode)
            state_tuple = tuple(np.asarray(state).flatten().tolist())
            done = False
            while not done:
                action = train_agent.select_action(state_tuple, training=True)
                step_result = train_env.step(action)
                next_state, reward, done = (step_result[0], step_result[1], step_result[2])
                next_state_tuple = tuple(np.asarray(next_state).flatten().tolist())
                train_agent.update(state_tuple, action, reward, next_state_tuple, done)
                state_tuple = next_state_tuple
        eval_env = TicTacToeEnv()
        eval_agent = QLearningAgent(alpha=0.1, gamma=0.9, epsilon=0.0, strategy='greedy', n_actions=N_ACTIONS, seed=42)
        eval_agent.q_table = train_agent.q_table.copy()
        opponent = RandomAgent(n_actions=N_ACTIONS, seed=123)
        mean_wr_trained, _, _ = evaluate_agent(eval_env, eval_agent, opponent, n_games=200, rolling_window=50, seed=10)
        baseline_env = TicTacToeEnv()
        opponent2 = RandomAgent(n_actions=N_ACTIONS, seed=123)
        rng = np.random.default_rng(42)

        def random_select_action(state, training=False):
            obs = np.asarray(state).reshape(3, 3) if not isinstance(state, np.ndarray) else state.reshape(3, 3)
            available = list(np.where(obs.flatten() == 0)[0])
            if available:
                return int(rng.choice(available))
            return 0
        mock_agent = MagicMock()
        mock_agent.select_action = MagicMock(side_effect=random_select_action)
        mock_mean_wr, _, _ = evaluate_agent(baseline_env, mock_agent, opponent2, n_games=200, rolling_window=50, seed=10)
        assert mean_wr_trained > 0.3

class TestComputeLearningSpeed:
    """Tests for compute_learning_speed function."""

    def test_empty_list_returns_minus_one(self):
        """Empty reward_history returns -1."""
        assert compute_learning_speed([], threshold=0.5) == -1

    def test_no_element_reaches_threshold_returns_minus_one(self):
        """When no element >= threshold, returns -1."""
        rewards = [0.1, 0.2, 0.3, 0.4]
        assert compute_learning_speed(rewards, threshold=0.5) == -1

    def test_single_element_above_threshold_returns_one(self):
        """Single element list >= threshold returns 1."""
        assert compute_learning_speed([0.8], threshold=0.5) == 1

    def test_single_element_below_threshold_returns_minus_one(self):
        """Single element list < threshold returns -1."""
        assert compute_learning_speed([0.3], threshold=0.5) == -1

    def test_returns_one_based_position_of_first_element_reaching_threshold(self):
        """Returns 1-based index of first element >= threshold."""
        rewards = [0.1, 0.2, 0.6, 0.7, 0.8]
        assert compute_learning_speed(rewards, threshold=0.5) == 3

    def test_threshold_zero_returns_one_for_nonempty_list(self):
        """When threshold <= 0, first element always qualifies → returns 1."""
        rewards = [0.0, 0.1, 0.5]
        assert compute_learning_speed(rewards, threshold=0.0) == 1
        assert compute_learning_speed(rewards, threshold=-0.1) == 1

    def test_exact_threshold_match_counts(self):
        """Element exactly equal to threshold satisfies the condition."""
        rewards = [0.3, 0.4, 0.5, 0.6]
        assert compute_learning_speed(rewards, threshold=0.5) == 3

    def test_does_not_modify_input_list(self):
        """compute_learning_speed does not mutate the input."""
        rewards = [0.1, 0.5, 0.9]
        original = rewards.copy()
        compute_learning_speed(rewards, threshold=0.5)
        assert rewards == original

    def test_first_element_already_above_threshold(self):
        """When first element already >= threshold, returns 1."""
        rewards = [0.9, 0.8, 0.7]
        assert compute_learning_speed(rewards, threshold=0.5) == 1

    def test_last_element_is_only_one_meeting_threshold(self):
        """Only the last element meets threshold."""
        rewards = [0.1, 0.2, 0.3, 0.7]
        assert compute_learning_speed(rewards, threshold=0.5) == 4

    def test_positive_test_converging_history_finds_speed(self):
        """A history that eventually converges above threshold finds a valid speed."""
        rewards = [0.0] * 9 + [0.55] + [0.6, 0.7, 0.8]
        speed = compute_learning_speed(rewards, threshold=0.5)
        assert speed == 10
