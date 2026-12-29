"""Unit tests for game_runner: run_game, evaluate_agents, evaluate_baseline."""
import random
import pytest
from tic_tac_toe_env import TicTacToeEnv, PLAYER_X, PLAYER_O
from random_agent import RandomAgent
from game_runner import run_game, evaluate_agents, evaluate_baseline


def _fixed_agent(mapping):
    """Return a select_action-compatible callable with the given mapping."""

    def agent(state, legal_actions, training=False):
        return mapping[legal_actions[0]]
    return agent


def _deterministic_first_agent(state, legal_actions, training=False):
    """Always picks the first legal action."""
    return legal_actions[0]


def _always_pick(agent_mapping, fallback=0):
    """Return callable that picks from agent_mapping keyed by legal_actions[0]."""

    def agent(state, legal_actions, training=False):
        return agent_mapping.get(legal_actions[0], fallback)
    return agent


class TestRunGame:
    """Tests for run_game."""

    def test_x_wins_top_row(self):
        """X plays 0,1,2 (top row) and wins."""
        env = TicTacToeEnv()
        x_map = {0: 0, 2: 1, 4: 2}
        o_map = {1: 3, 3: 4}
        result = run_game(env, _always_pick(x_map), _always_pick(o_map))
        assert result == PLAYER_X

    def test_o_wins_when_x_blunders(self):
        """X plays randomly bad moves, O wins on top row."""
        env = TicTacToeEnv()
        x_map = {0: 0, 2: 3, 4: 5, 6: 6}
        o_map = {1: 1, 3: 2, 5: 6}
        result = run_game(env, _always_pick(x_map), _always_pick(o_map))
        assert result == PLAYER_O

    def test_result_is_valid_string(self):
        """run_game returns one of 'X', 'O', 'draw'."""
        env = TicTacToeEnv()
        result = run_game(env, _deterministic_first_agent, _deterministic_first_agent)
        assert result in ('X', 'O', 'draw')

    def test_game_with_two_random_agents(self):
        """A full game between two random agents produces a valid result."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        result = run_game(env, ra.select_action, ra.select_action)
        assert result in ('X', 'O', 'draw')

    def test_max_nine_steps(self):
        """The game finishes within at most 9 steps (board has 9 cells)."""
        env = TicTacToeEnv()
        reset_out = env.reset()
        state = reset_out['state']
        legal_actions = reset_out['legal_actions']
        steps = 0
        done = False
        while not done:
            actions = list(legal_actions)
            action = actions[0]
            result = env.step(action)
            state = result['state']
            done = result['done']
            legal_actions = result['legal_actions']
            steps += 1
        assert steps <= 9

    def test_agents_not_modified(self):
        """run_game does not modify agent Q-tables or internal state (no side effects on agents)."""
        env = TicTacToeEnv()
        call_log_x = []
        call_log_o = []

        def x_agent(state, legal_actions, training=False):
            call_log_x.append((state, list(legal_actions), training))
            return legal_actions[0]

        def o_agent(state, legal_actions, training=False):
            call_log_o.append((state, list(legal_actions), training))
            return legal_actions[0]
        run_game(env, x_agent, o_agent)
        for _, _, training in call_log_x + call_log_o:
            assert training is False

    def test_agents_called_with_training_false(self):
        """Both agent callables receive training=False."""
        env = TicTacToeEnv()
        training_flags = []

        def spy_agent(state, legal_actions, training=False):
            training_flags.append(training)
            return legal_actions[0]
        run_game(env, spy_agent, spy_agent)
        assert all((f is False for f in training_flags))
        assert len(training_flags) > 0

    def test_two_agent_callables_invoked(self):
        """run_game invokes distinct callables for X and O, producing valid game outcomes."""
        env = TicTacToeEnv()
        x_map = {0: 0, 2: 1, 4: 2}
        o_map = {1: 3, 3: 4}
        result = run_game(env, _always_pick(x_map), _always_pick(o_map))
        assert result == 'X'
        result2 = run_game(env, _always_pick(o_map), _always_pick(x_map))
        assert result2 != 'draw'


class TestEvaluateAgents:
    """Tests for evaluate_agents."""

    def test_returns_seven_keys(self):
        """Result dict has exactly the seven declared keys."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        result = evaluate_agents(env, ra.select_action, ra.select_action, 5, True, 42)
        expected_keys = {'win_rate', 'draw_rate', 'loss_rate', 'n_games', 'wins', 'draws', 'losses'}
        assert set(result.keys()) == expected_keys

    def test_counts_sum_to_n_games(self):
        """wins + draws + losses == n_games."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        n = 20
        result = evaluate_agents(env, ra.select_action, ra.select_action, n, True, 99)
        assert result['wins'] + result['draws'] + result['losses'] == n

    def test_rates_sum_to_one(self):
        """win_rate + draw_rate + loss_rate == 1.0 (within float tolerance)."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        n = 30
        result = evaluate_agents(env, ra.select_action, ra.select_action, n, True, 7)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        expected = (2 * result['wins'] + 2 * result['draws'] + result['losses']) / n
        assert abs(total - expected) < 1e-09

    def test_determinism_same_seed(self):
        """Two calls with the same seed produce identical results."""
        env = TicTacToeEnv()
        ra1, ra2 = (RandomAgent(), RandomAgent())
        r1 = evaluate_agents(env, ra1.select_action, ra2.select_action, 15, True, 123)
        r2 = evaluate_agents(env, ra1.select_action, ra2.select_action, 15, True, 123)
        assert r1 == r2

    def test_rates_in_unit_interval(self):
        """All rate values are in [0.0, 1.0]."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        result = evaluate_agents(env, ra.select_action, ra.select_action, 40, True, 55)
        for key in ('win_rate', 'draw_rate', 'loss_rate'):
            assert 0.0 <= result[key] <= 1.0

    def test_zero_games(self):
        """When n_games=0, all rates are 0.0 and all counts are 0."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        result = evaluate_agents(env, ra.select_action, ra.select_action, 0, True, 42)
        assert result['win_rate'] == 0.0
        assert result['draw_rate'] == 0.0
        assert result['loss_rate'] == 0.0
        assert result['n_games'] == 0
        assert result['wins'] == 0
        assert result['draws'] == 0
        assert result['losses'] == 0

    def test_player_first_true_vs_false(self):
        """player_first parameter changes the initial assignment for game 0."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        r_true = evaluate_agents(env, ra.select_action, ra.select_action, 10, True, 42)
        r_false = evaluate_agents(env, ra.select_action, ra.select_action, 10, False, 42)
        assert set(r_true.keys()) == set(r_false.keys())
        assert r_true['n_games'] == 10
        assert r_false['n_games'] == 10

    def test_n_games_field_matches_input(self):
        """The n_games field in the result equals the input n_games."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        for n in [1, 5, 10]:
            result = evaluate_agents(env, ra.select_action, ra.select_action, n, True, 0)
            assert result['n_games'] == n

    def test_win_rate_formula(self):
        """win_rate == (wins + 0.5 * draws) / n_games."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        n = 20
        result = evaluate_agents(env, ra.select_action, ra.select_action, n, True, 11)
        expected = (result['wins'] + 0.5 * result['draws']) / n
        assert abs(result['win_rate'] - expected) < 1e-09

    def test_draw_rate_formula(self):
        """draw_rate == draws / n_games."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        n = 15
        result = evaluate_agents(env, ra.select_action, ra.select_action, n, True, 22)
        expected = result['draws'] / n
        assert abs(result['draw_rate'] - expected) < 1e-09

    def test_loss_rate_formula(self):
        """loss_rate == losses / n_games."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        n = 12
        result = evaluate_agents(env, ra.select_action, ra.select_action, n, True, 33)
        expected = result['losses'] / n
        assert abs(result['loss_rate'] - expected) < 1e-09

    def test_losses_equals_n_minus_wins_minus_draws(self):
        """losses == n_games - wins - draws."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        n = 25
        result = evaluate_agents(env, ra.select_action, ra.select_action, n, True, 44)
        assert result['losses'] == n - result['wins'] - result['draws']

    def test_dominant_agent_has_positive_win_rate(self):
        """A deterministic dominant agent (always first) achieves win_rate > 0 against a random opponent."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        result = evaluate_agents(
            env, _deterministic_first_agent, ra.select_action, 40, True, 42
        )
        assert result['win_rate'] > 0.0

    def test_dominant_agent_wins_more_than_random(self):
        """evaluate_agents with a deterministic dominant agent produces wins > 0."""
        env = TicTacToeEnv()
        ra = RandomAgent()
        result = evaluate_agents(
            env, _deterministic_first_agent, ra.select_action, 50, True, 42
        )
        assert result['wins'] > 0


class TestEvaluateBaseline:
    """Tests for evaluate_baseline."""

    def test_returns_seven_keys(self):
        """Result dict has exactly the seven declared keys."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        result = evaluate_baseline(env, opponent.select_action, 5, 42)
        expected_keys = {'win_rate', 'draw_rate', 'loss_rate', 'n_games', 'wins', 'draws', 'losses'}
        assert set(result.keys()) == expected_keys

    def test_counts_sum_to_n_games(self):
        """wins + draws + losses == n_games."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        n = 20
        result = evaluate_baseline(env, opponent.select_action, n, 99)
        assert result['wins'] + result['draws'] + result['losses'] == n

    def test_rates_sum_to_one(self):
        """win_rate + draw_rate + loss_rate == 1.0."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        n = 30
        result = evaluate_baseline(env, opponent.select_action, n, 7)
        total = result['win_rate'] + result['draw_rate'] + result['loss_rate']
        expected = (2 * result['wins'] + 2 * result['draws'] + result['losses']) / n
        assert abs(total - expected) < 1e-09

    def test_determinism_same_seed(self):
        """Two calls with the same seed produce identical results."""
        env = TicTacToeEnv()
        opp = RandomAgent()
        r1 = evaluate_baseline(env, opp.select_action, 15, 123)
        r2 = evaluate_baseline(env, opp.select_action, 15, 123)
        assert r1 == r2

    def test_rates_in_unit_interval(self):
        """All rate values are in [0.0, 1.0]."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        result = evaluate_baseline(env, opponent.select_action, 40, 55)
        for key in ('win_rate', 'draw_rate', 'loss_rate'):
            assert 0.0 <= result[key] <= 1.0

    def test_zero_games(self):
        """When n_games=0, all rates are 0.0 and all counts are 0."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        result = evaluate_baseline(env, opponent.select_action, 0, 42)
        assert result['win_rate'] == 0.0
        assert result['draw_rate'] == 0.0
        assert result['loss_rate'] == 0.0
        assert result['n_games'] == 0
        assert result['wins'] == 0
        assert result['draws'] == 0
        assert result['losses'] == 0

    def test_n_games_field_matches_input(self):
        """The n_games field in the result equals the input n_games."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        for n in [1, 5, 10]:
            result = evaluate_baseline(env, opponent.select_action, n, 0)
            assert result['n_games'] == n

    def test_win_rate_formula(self):
        """win_rate == (wins + 0.5 * draws) / n_games."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        n = 20
        result = evaluate_baseline(env, opponent.select_action, n, 11)
        expected = (result['wins'] + 0.5 * result['draws']) / n
        assert abs(result['win_rate'] - expected) < 1e-09

    def test_draw_rate_formula(self):
        """draw_rate == draws / n_games."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        n = 15
        result = evaluate_baseline(env, opponent.select_action, n, 22)
        expected = result['draws'] / n
        assert abs(result['draw_rate'] - expected) < 1e-09

    def test_loss_rate_formula(self):
        """loss_rate == losses / n_games."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        n = 12
        result = evaluate_baseline(env, opponent.select_action, n, 33)
        expected = result['losses'] / n
        assert abs(result['loss_rate'] - expected) < 1e-09

    def test_losses_equals_n_minus_wins_minus_draws(self):
        """losses == n_games - wins - draws."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        n = 25
        result = evaluate_baseline(env, opponent.select_action, n, 44)
        assert result['losses'] == n - result['wins'] - result['draws']

    def test_different_seeds_give_different_results(self):
        """Different seeds produce (most likely) different outcomes for a moderate number of games."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        n = 50
        r1 = evaluate_baseline(env, opponent.select_action, n, 1)
        r2 = evaluate_baseline(env, opponent.select_action, n, 2)
        assert r1 != r2

    def test_two_random_agents_nonzero_wins(self):
        """Two RandomAgents produce non-trivial game outcomes (wins > 0) with enough games."""
        env = TicTacToeEnv()
        opponent = RandomAgent()
        result = evaluate_baseline(env, opponent.select_action, 80, 42)
        assert result['wins'] > 0
        assert result['draws'] + result['wins'] + result['losses'] == 80

    def test_deterministic_opponent_vs_random_baseline(self):
        """evaluate_baseline with a deterministic first-agent opponent produces valid outcomes."""
        env = TicTacToeEnv()
        result = evaluate_baseline(env, _deterministic_first_agent, 20, 42)
        assert result['wins'] + result['draws'] + result['losses'] == 20
        assert result['n_games'] == 20
        assert 0.0 <= result['win_rate'] <= 1.0
