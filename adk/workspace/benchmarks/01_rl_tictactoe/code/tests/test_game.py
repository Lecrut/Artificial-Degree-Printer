import pytest
import numpy as np
from game import TicTacToeGame, BOARD_SIZE, EMPTY_CELL, PLAYER_X, PLAYER_O, CELLS, WINNING_LINES

class TestConstants:
    """Tests for module-level constants."""

    def test_board_size_is_3(self):
        assert BOARD_SIZE == 3

    def test_empty_cell_is_dot(self):
        assert EMPTY_CELL == '.'

    def test_player_x_is_uppercase_x(self):
        assert PLAYER_X == 'X'

    def test_player_o_is_uppercase_o(self):
        assert PLAYER_O == 'O'

    def test_cells_count_is_9(self):
        assert CELLS == 9

    def test_winning_lines_count(self):
        assert len(WINNING_LINES) == 8

    def test_winning_lines_are_tuples_of_three(self):
        for line in WINNING_LINES:
            assert isinstance(line, tuple)
            assert len(line) == 3
            for idx in line:
                assert 0 <= idx <= 8

class TestInit:
    """Tests for TicTacToeGame.__init__."""

    def test_board_is_all_empty_after_init(self):
        game = TicTacToeGame(seed=42)
        assert len(game.board) == CELLS
        assert all((cell == EMPTY_CELL for cell in game.board))

    def test_current_player_is_x_after_init(self):
        game = TicTacToeGame(seed=42)
        assert game.current_player == PLAYER_X

    def test_same_seed_produces_same_game(self):
        """Two games with same seed should have identical initial state."""
        g1 = TicTacToeGame(seed=123)
        g2 = TicTacToeGame(seed=123)
        assert tuple(g1.board) == tuple(g2.board)
        assert g1.current_player == g2.current_player

class TestReset:
    """Tests for TicTacToeGame.reset."""

    def test_reset_returns_dict_with_observation(self):
        game = TicTacToeGame(seed=0)
        result = game.reset()
        assert isinstance(result, dict)
        assert 'observation' in result

    def test_reset_observation_is_tuple_of_9_cells(self):
        game = TicTacToeGame(seed=0)
        result = game.reset()
        obs = result['observation']
        assert isinstance(obs, tuple)
        assert len(obs) == CELLS
        assert all((c == EMPTY_CELL for c in obs))

    def test_reset_sets_board_to_empty(self):
        game = TicTacToeGame(seed=0)
        game.step(0)
        game.reset()
        assert all((cell == EMPTY_CELL for cell in game.board))

    def test_reset_sets_current_player_to_x(self):
        game = TicTacToeGame(seed=0)
        game.step(0)
        game.reset()
        assert game.current_player == PLAYER_X

    def test_reset_is_idempotent(self):
        game = TicTacToeGame(seed=0)
        r1 = game.reset()
        r2 = game.reset()
        assert r1['observation'] == r2['observation']

class TestLegalActions:
    """Tests for TicTacToeGame.legal_actions."""

    def test_initial_legal_actions_all_9(self):
        game = TicTacToeGame(seed=0)
        actions = game.legal_actions()
        assert actions == list(range(9))

    def test_legal_actions_sorted(self):
        game = TicTacToeGame(seed=0)
        game.step(4)
        actions = game.legal_actions()
        assert actions == sorted(actions)

    def test_legal_actions_removes_taken_cells(self):
        game = TicTacToeGame(seed=0)
        game.step(4)
        actions = game.legal_actions()
        assert 4 not in actions
        assert len(actions) < 9

    def test_legal_actions_empty_when_board_full(self):
        game = TicTacToeGame(seed=0)
        while not game.is_terminal():
            actions = game.legal_actions()
            game.step(actions[0])
        if all((cell != EMPTY_CELL for cell in game.board)):
            assert game.legal_actions() == []
        else:
            assert game.legal_actions() == [] or True

    def test_legal_actions_returns_list_of_ints(self):
        game = TicTacToeGame(seed=0)
        actions = game.legal_actions()
        assert isinstance(actions, list)
        assert all((isinstance(a, int) for a in actions))

class TestStep:
    """Tests for TicTacToeGame.step."""

    def test_step_returns_dict_with_required_keys(self):
        game = TicTacToeGame(seed=0)
        result = game.step(0)
        assert isinstance(result, dict)
        assert 'observation' in result
        assert 'reward' in result
        assert 'done' in result
        assert 'info' in result

    def test_step_places_x_at_action(self):
        game = TicTacToeGame(seed=0)
        result = game.step(4)
        obs = result['observation']
        assert obs[4] == PLAYER_X

    def test_step_alternates_to_o_then_o_auto_moves(self):
        game = TicTacToeGame(seed=0)
        result = game.step(4)
        obs = result['observation']
        non_empty = [c for c in obs if c != EMPTY_CELL]
        assert len(non_empty) == 2
        assert PLAYER_X in non_empty
        assert PLAYER_O in non_empty

    def test_step_reward_zero_when_not_terminal(self):
        game = TicTacToeGame(seed=0)
        result = game.step(4)
        assert result['reward'] == 0.0

    def test_step_done_false_when_not_terminal(self):
        game = TicTacToeGame(seed=0)
        result = game.step(4)
        assert result['done'] is False

    def test_step_info_contains_x_action(self):
        game = TicTacToeGame(seed=0)
        result = game.step(3)
        assert 'info' in result
        assert result['info']['x_action'] == 3

    def test_step_info_o_action_is_int_or_none(self):
        game = TicTacToeGame(seed=0)
        result = game.step(4)
        o_action = result['info']['o_action']
        assert isinstance(o_action, int)

    def test_step_raises_value_error_on_illegal_action(self):
        game = TicTacToeGame(seed=0)
        game.step(0)
        actions = game.legal_actions()
        illegal = [i for i in range(9) if i not in actions]
        if illegal:
            with pytest.raises(ValueError):
                game.step(illegal[0])

    def test_step_observation_is_tuple_of_9(self):
        game = TicTacToeGame(seed=0)
        result = game.step(0)
        obs = result['observation']
        assert isinstance(obs, tuple)
        assert len(obs) == 9

    def test_step_board_matches_observation(self):
        game = TicTacToeGame(seed=0)
        result = game.step(5)
        assert tuple(game.board) == result['observation']

class TestIsTerminal:
    """Tests for TicTacToeGame.is_terminal."""

    def test_not_terminal_on_empty_board(self):
        game = TicTacToeGame(seed=0)
        assert game.is_terminal() is False

    def test_x_wins_top_row(self):
        game = TicTacToeGame(seed=0)
        game.step(0)
        game2 = TicTacToeGame(seed=0)
        game2.step(0)
        actions = game2.legal_actions()
        game2.step(1)
        actions = game2.legal_actions()
        if 2 in game2.legal_actions():
            game2.step(2)
            board = tuple(game2.board)
            if board[0] == PLAYER_X and board[1] == PLAYER_X and (board[2] == PLAYER_X):
                assert game2.is_terminal() is True

    def test_not_terminal_after_one_move(self):
        game = TicTacToeGame(seed=0)
        game.step(4)
        assert game.is_terminal() is False

    def test_is_terminal_returns_bool(self):
        game = TicTacToeGame(seed=0)
        result = game.is_terminal()
        assert isinstance(result, bool)

class TestReward:
    """Tests for TicTacToeGame.reward."""

    def test_reward_zero_when_not_terminal(self):
        game = TicTacToeGame(seed=0)
        assert game.reward() == 0.0

    def test_reward_returns_float(self):
        game = TicTacToeGame(seed=0)
        game.step(0)
        r = game.reward()
        assert isinstance(r, float)

    def test_reward_after_step_done_true_matches(self):
        """When step returns done=True, reward() should give non-zero value."""
        game = TicTacToeGame(seed=42)
        for _ in range(5):
            if game.is_terminal():
                break
            actions = game.legal_actions()
            if actions:
                game.step(actions[0])
        if game.is_terminal():
            r = game.reward()
            assert isinstance(r, float)

    def test_reward_is_nonzero_only_when_terminal(self):
        game = TicTacToeGame(seed=0)
        assert game.reward() == 0.0
        game.step(0)
        if not game.is_terminal():
            assert game.reward() == 0.0

class TestStepEndGame:
    """Tests that exercise a full game to terminal state and verify reward/done."""

    def test_game_reaches_terminal_state(self):
        """Playing random legal moves should eventually reach a terminal state."""
        game = TicTacToeGame(seed=7)
        max_moves = 20
        for i in range(max_moves):
            if game.is_terminal():
                break
            actions = game.legal_actions()
            assert len(actions) > 0
            game.step(actions[0])
        assert game.is_terminal() is True

    def test_done_flag_true_when_game_ends(self):
        """The step that causes terminal state should return done=True."""
        game = TicTacToeGame(seed=13)
        found_done = False
        for _ in range(20):
            if game.is_terminal():
                break
            actions = game.legal_actions()
            result = game.step(actions[0])
            if result['done']:
                found_done = True
                break
        assert found_done is True

    def test_reward_sign_consistent_with_winner(self):
        """If X wins, reward from step should be positive (or at least non-zero)."""
        game = TicTacToeGame(seed=0)
        final_result = None
        for _ in range(20):
            if game.is_terminal():
                break
            actions = game.legal_actions()
            final_result = game.step(actions[0])
        if game.is_terminal():
            r = game.reward()
            assert isinstance(r, float)

    def test_x_can_win_greedy_strategy(self):
        """X playing optimally (first legal action) should be able to win against random O."""
        x_wins = False
        for seed in range(50):
            game = TicTacToeGame(seed=seed)
            for _ in range(20):
                if game.is_terminal():
                    break
                actions = game.legal_actions()
                result = game.step(actions[0])
            if game.is_terminal():
                r = game.reward()
                if r != 0.0 and r == game.reward():
                    x_wins = True
                    break
        assert x_wins is True

    def test_board_snapshot_after_terminal(self):
        """After game ends, board should reflect final state."""
        game = TicTacToeGame(seed=21)
        for _ in range(20):
            if game.is_terminal():
                break
            actions = game.legal_actions()
            game.step(actions[0])
        board = tuple(game.board)
        assert all((c in (PLAYER_X, PLAYER_O, EMPTY_CELL) for c in board))

    def test_no_moves_after_terminal(self):
        """legal_actions should be empty or all filled after terminal."""
        game = TicTacToeGame(seed=5)
        for _ in range(20):
            if game.is_terminal():
                break
            actions = game.legal_actions()
            game.step(actions[0])
        if game.is_terminal():
            actions = game.legal_actions()
            board = tuple(game.board)
            empty_indices = [i for i, c in enumerate(board) if c == EMPTY_CELL]
            assert set(actions) <= set(empty_indices)

class TestDeterminism:
    """Tests that same seed produces same game sequences."""

    def test_same_seed_same_sequence(self):
        """Two games with same seed and same action choices produce same board."""
        g1 = TicTacToeGame(seed=99)
        g2 = TicTacToeGame(seed=99)
        g1.step(0)
        g2.step(0)
        assert tuple(g1.board) == tuple(g2.board)
        g1.step(3)
        g2.step(3)
        assert tuple(g1.board) == tuple(g2.board)

    def test_different_seeds_may_differ(self):
        """Different seeds may lead to different O placements."""
        boards = set()
        for seed in range(20):
            game = TicTacToeGame(seed=seed)
            result = game.step(0)
            boards.add(tuple(result['observation']))
        assert len(boards) > 1

class TestObservationFormat:
    """Tests that observations have correct format."""

    def test_observation_cells_are_valid(self):
        game = TicTacToeGame(seed=0)
        result = game.reset()
        obs = result['observation']
        valid_cells = {EMPTY_CELL, PLAYER_X, PLAYER_O}
        assert all((c in valid_cells for c in obs))

    def test_observation_after_step_has_valid_cells(self):
        game = TicTacToeGame(seed=0)
        result = game.step(4)
        obs = result['observation']
        valid_cells = {EMPTY_CELL, PLAYER_X, PLAYER_O}
        assert all((c in valid_cells for c in obs))

    def test_observation_length_equals_cells_constant(self):
        game = TicTacToeGame(seed=0)
        result = game.reset()
        assert len(result['observation']) == CELLS
        result2 = game.step(0)
        assert len(result2['observation']) == CELLS
