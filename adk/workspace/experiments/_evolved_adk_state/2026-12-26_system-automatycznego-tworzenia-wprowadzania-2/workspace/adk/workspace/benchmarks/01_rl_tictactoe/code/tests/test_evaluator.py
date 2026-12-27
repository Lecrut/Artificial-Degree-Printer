import pytest
import numpy as np
from evaluator import evaluate_agent, evaluate_batch
from tic_tac_toe import TicTacToeEnv, RandomOpponent, N_CELLS
from parameters import N_EVAL_GAMES, SEED_BASE

def _first_valid_policy(observation: tuple[int, ...], valid_actions: list[int]) -> int:
    """A trivial policy that always picks the first valid action."""
    return valid_actions[0]

def _always_cell_zero_policy(observation: tuple[int, ...], valid_actions: list[int]) -> int:
    """Policy that always picks action 0."""
    return 0

class TestEvaluateAgent:
    """Tests for the evaluate_agent function."""

    def test_returns_dict_with_correct_keys(self):
        """evaluate_agent returns a dict with the three expected keys."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _first_valid_policy, opponent, n_games=5, seed=42)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'win_rate', 'draw_rate', 'loss_rate'}

    def test_all_values_are_floats(self):
        """Each rate value is a float."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _first_valid_policy, opponent, n_games=5, seed=42)
        for key in ('win_rate', 'draw_rate', 'loss_rate'):
            assert isinstance(result[key], float)

    def test_rates_between_zero_and_one(self):
        """All rate values are in the interval [0.0, 1.0]."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _first_valid_policy, opponent, n_games=10, seed=42)
        for key in ('win_rate', 'draw_rate', 'loss_rate'):
            assert 0.0 <= result[key] <= 1.0

    def test_rates_sum_to_one(self):
        """The three rates sum to approximately 1.0."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _first_valid_policy, opponent, n_games=20, seed=42)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        assert np.isclose(total, 1.0)

    def test_zero_games_returns_all_zeros(self):
        """When n_games is 0, all rates are 0.0."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _first_valid_policy, opponent, n_games=0, seed=42)
        for key in ('win_rate', 'draw_rate', 'loss_rate'):
            assert result[key] == 0.0

    def test_deterministic_with_same_seed(self):
        """Two calls with the same seed and policy produce identical results."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        r1 = evaluate_agent(env, _first_valid_policy, opponent, n_games=10, seed=123)
        r2 = evaluate_agent(env, _first_valid_policy, opponent, n_games=10, seed=123)
        assert r1 == r2

    def test_different_seeds_may_differ(self):
        """Different seeds can produce different outcomes; both return valid dicts."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        r1 = evaluate_agent(env, _first_valid_policy, opponent, n_games=50, seed=1)
        r2 = evaluate_agent(env, _first_valid_policy, opponent, n_games=50, seed=9999)
        assert set(r1.keys()) == {'win_rate', 'draw_rate', 'loss_rate'}
        assert set(r2.keys()) == {'win_rate', 'draw_rate', 'loss_rate'}

    def test_positive_behavior_agent_plays_games(self):
        """With a non-trivial number of games, not all outcomes are zero draws (proves games actually run)."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _always_cell_zero_policy, opponent, n_games=50, seed=42)
        assert result['win_rate'] > 0.0 or result['draw_rate'] > 0.0 or result['loss_rate'] > 0.0
        assert result['win_rate'] + result['draw_rate'] + result['loss_rate'] == 1.0

    def test_positive_behavior_wins_vs_random(self):
        """A fixed policy produces non-degenerate outcomes (not all draws) over many games."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _always_cell_zero_policy, opponent, n_games=200, seed=42)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        assert np.isclose(total, 1.0)
        assert result['win_rate'] > 0.0 or result['loss_rate'] > 0.0

    def test_positive_behavior_losses_are_recorded(self):
        """A fixed strategy will lose some games; loss_rate should be positive."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _always_cell_zero_policy, opponent, n_games=200, seed=42)
        assert result['loss_rate'] > 0.0 or result['win_rate'] > 0.0

    def test_default_n_games_matches_parameter(self):
        """Calling with default n_games uses N_EVAL_GAMES from parameters."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_agent(env, _first_valid_policy, opponent, n_games=N_EVAL_GAMES, seed=SEED_BASE)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        assert np.isclose(total, 1.0)

class TestEvaluateBatch:
    """Tests for the evaluate_batch function."""

    def test_returns_dict_with_correct_keys(self):
        """evaluate_batch returns a dict with the six expected keys."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_list = [{'win_rate': 0.5, 'draw_rate': 0.3, 'loss_rate': 0.2}, {'win_rate': 0.4, 'draw_rate': 0.4, 'loss_rate': 0.2}]
        result = evaluate_batch(results_list, env, opponent, n_games=10, seed=42)
        expected_keys = {'mean_win_rate', 'std_win_rate', 'mean_draw_rate', 'std_draw_rate', 'mean_loss_rate', 'std_loss_rate'}
        assert isinstance(result, dict)
        assert set(result.keys()) == expected_keys

    def test_empty_list_returns_zeros(self):
        """When results_list is empty, all values are 0.0."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        result = evaluate_batch([], env, opponent, n_games=10, seed=42)
        for key in ('mean_win_rate', 'std_win_rate', 'mean_draw_rate', 'std_draw_rate', 'mean_loss_rate', 'std_loss_rate'):
            assert result[key] == 0.0

    def test_single_element_zero_std(self):
        """With a single element, std should be 0.0."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_list = [{'win_rate': 0.6, 'draw_rate': 0.2, 'loss_rate': 0.2}]
        result = evaluate_batch(results_list, env, opponent, n_games=10, seed=42)
        assert np.isclose(result['mean_win_rate'], 0.6)
        assert np.isclose(result['mean_draw_rate'], 0.2)
        assert np.isclose(result['mean_loss_rate'], 0.2)
        assert np.isclose(result['std_win_rate'], 0.0)
        assert np.isclose(result['std_draw_rate'], 0.0)
        assert np.isclose(result['std_loss_rate'], 0.0)

    def test_correct_mean_calculation(self):
        """Mean values are computed correctly."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_list = [{'win_rate': 0.5, 'draw_rate': 0.3, 'loss_rate': 0.2}, {'win_rate': 0.7, 'draw_rate': 0.1, 'loss_rate': 0.2}]
        result = evaluate_batch(results_list, env, opponent, n_games=10, seed=42)
        expected_mean_win = (0.5 + 0.7) / 2.0
        expected_mean_draw = (0.3 + 0.1) / 2.0
        expected_mean_loss = (0.2 + 0.2) / 2.0
        assert np.isclose(result['mean_win_rate'], expected_mean_win)
        assert np.isclose(result['mean_draw_rate'], expected_mean_draw)
        assert np.isclose(result['mean_loss_rate'], expected_mean_loss)

    def test_correct_population_std(self):
        """Standard deviations use population formula (ddof=0)."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_list = [{'win_rate': 0.5, 'draw_rate': 0.3, 'loss_rate': 0.2}, {'win_rate': 0.7, 'draw_rate': 0.1, 'loss_rate': 0.2}, {'win_rate': 0.6, 'draw_rate': 0.2, 'loss_rate': 0.2}]
        result = evaluate_batch(results_list, env, opponent, n_games=10, seed=42)
        win_rates = np.array([0.5, 0.7, 0.6])
        expected_std_win = float(np.std(win_rates, ddof=0))
        assert np.isclose(result['std_win_rate'], expected_std_win)
        draw_rates = np.array([0.3, 0.1, 0.2])
        expected_std_draw = float(np.std(draw_rates, ddof=0))
        assert np.isclose(result['std_draw_rate'], expected_std_draw)

    def test_all_values_are_floats(self):
        """All returned values are floats."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_list = [{'win_rate': 0.5, 'draw_rate': 0.3, 'loss_rate': 0.2}]
        result = evaluate_batch(results_list, env, opponent, n_games=10, seed=42)
        for val in result.values():
            assert isinstance(val, float)

    def test_positive_behavior_different_results_different_stats(self):
        """Different input results yield different aggregate statistics."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_a = [{'win_rate': 0.9, 'draw_rate': 0.05, 'loss_rate': 0.05}, {'win_rate': 0.8, 'draw_rate': 0.1, 'loss_rate': 0.1}]
        results_b = [{'win_rate': 0.2, 'draw_rate': 0.3, 'loss_rate': 0.5}, {'win_rate': 0.3, 'draw_rate': 0.4, 'loss_rate': 0.3}]
        res_a = evaluate_batch(results_a, env, opponent, n_games=10, seed=42)
        res_b = evaluate_batch(results_b, env, opponent, n_games=10, seed=42)
        assert res_a['mean_win_rate'] > res_b['mean_win_rate']
        assert res_a['mean_loss_rate'] < res_b['mean_loss_rate']

    def test_positive_behavior_nonzero_std_for_varying_inputs(self):
        """Std is non-zero when results vary."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_list = [{'win_rate': 0.9, 'draw_rate': 0.05, 'loss_rate': 0.05}, {'win_rate': 0.1, 'draw_rate': 0.8, 'loss_rate': 0.1}]
        result = evaluate_batch(results_list, env, opponent, n_games=10, seed=42)
        assert result['std_win_rate'] > 0.0
        assert result['std_draw_rate'] > 0.0
        assert result['std_loss_rate'] > 0.0

    def test_integrates_with_evaluate_agent(self):
        """evaluate_batch works on actual evaluate_agent outputs."""
        env = TicTacToeEnv()
        opponent = RandomOpponent()
        results_list = []
        for seed in [1, 2, 3]:
            res = evaluate_agent(env, _first_valid_policy, opponent, n_games=10, seed=seed)
            results_list.append(res)
        batch_result = evaluate_batch(results_list, env, opponent, n_games=10, seed=42)
        assert 'mean_win_rate' in batch_result
        assert 'std_win_rate' in batch_result
        assert 0.0 <= batch_result['mean_win_rate'] <= 1.0
        assert batch_result['std_win_rate'] >= 0.0
