"""Unit tests for the TicTacToeEnv module (tic_tac_toe.py)."""
import pytest
import numpy as np
from tic_tac_toe import BOARD_SIZE, EMPTY, PLAYER_X, PLAYER_O, REWARD_WIN, REWARD_DRAW, REWARD_STEP, WINNING_LINES, TicTacToeEnv

class TestConstants:
    """Tests for module-level constants."""

    def test_board_size(self):
        assert BOARD_SIZE == 9

    def test_empty_constant(self):
        assert EMPTY == 0

    def test_player_x_constant(self):
        assert PLAYER_X == 1

    def test_player_o_constant(self):
        assert PLAYER_O == 2

    def test_reward_win_positive(self):
        assert REWARD_WIN > 0

    def test_reward_draw_value(self):
        assert REWARD_DRAW == 0.0

    def test_reward_step_value(self):
        assert REWARD_STEP == 0.0

    def test_winning_lines_count(self):
        assert len(WINNING_LINES) == 8

    def test_winning_lines_valid_indices(self):
        for line in WINNING_LINES:
            assert len(line) == 3
            for idx in line:
                assert 0 <= idx < 9

class TestReset:
    """Tests for TicTacToeEnv.reset()."""

    def test_reset_returns_empty_board(self):
        env = TicTacToeEnv()
        obs, player = env.reset()
        assert obs == (EMPTY,) * 9

    def test_reset_returns_player_x(self):
        env = TicTacToeEnv()
        _, player = env.reset()
        assert player == PLAYER_X

    def test_reset_with_seed_does_not_change_state(self):
        env = TicTacToeEnv()
        obs1, player1 = env.reset(seed=42)
        obs2, player2 = env.reset(seed=123)
        assert obs1 == obs2
        assert player1 == player2

    def test_reset_observation_length(self):
        env = TicTacToeEnv()
        obs, _ = env.reset()
        assert len(obs) == 9

    def test_reset_board_attribute_matches_observation(self):
        env = TicTacToeEnv()
        obs, _ = env.reset()
        assert env.board == obs

class TestStep:
    """Tests for TicTacToeEnv.step()."""

    def test_step_places_player_x_mark(self):
        env = TicTacToeEnv()
        env.reset()
        obs, _, _, _, _, _ = env.step(4)
        assert obs[4] == PLAYER_X

    def test_step_alternates_players(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        obs, _, _, _, _, _ = env.step(1)
        assert obs[0] == PLAYER_X
        assert obs[1] == PLAYER_O

    def test_step_returns_five_tuple(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        assert len(result) == 6

    def test_step_returns_truncated_false(self):
        env = TicTacToeEnv()
        env.reset()
        _, _, _, _, truncated, _ = env.step(0)
        assert truncated is False

    def test_step_non_terminal_reward(self):
        env = TicTacToeEnv()
        env.reset()
        _, _, reward, terminated, _, info = env.step(0)
        assert terminated is False
        assert reward == REWARD_STEP

    def test_step_invalid_cell_raises(self):
        env = TicTacToeEnv()
        env.reset()
        with pytest.raises(RuntimeError):
            env.step(9)

    def test_step_negative_action_raises(self):
        env = TicTacToeEnv()
        env.reset()
        with pytest.raises(RuntimeError):
            env.step(-1)

    def test_step_occupied_cell_raises(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        with pytest.raises(RuntimeError):
            env.step(0)

    def test_step_winning_gives_reward_win(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        _, _, reward, terminated, _, info = env.step(2)
        assert reward == REWARD_WIN
        assert terminated is True
        assert info['winner'] == PLAYER_X

    def test_step_draw_gives_reward_draw(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        env.step(0)
        env.step(2)
        env.step(6)
        env.step(8)
        env.step(1)
        env.step(3)
        env.step(5)
        _, _, reward, terminated, _, info = env.step(7)
        assert reward == REWARD_DRAW
        assert terminated is True
        assert info['winner'] == EMPTY

    def test_step_on_done_episode_raises(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(2)
        with pytest.raises(RuntimeError):
            env.step(5)

class TestGetLegalMoves:
    """Tests for TicTacToeEnv.get_legal_moves()."""

    def test_empty_board_all_legal(self):
        env = TicTacToeEnv()
        obs = (EMPTY,) * 9
        legal = env.get_legal_moves(obs)
        assert legal == list(range(9))

    def test_some_cells_occupied(self):
        env = TicTacToeEnv()
        obs = (PLAYER_X, EMPTY, PLAYER_O, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        legal = env.get_legal_moves(obs)
        assert legal == [1, 3, 4, 5, 6, 7, 8]

    def test_full_board_no_legal(self):
        env = TicTacToeEnv()
        obs = (PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X, PLAYER_O, PLAYER_X)
        legal = env.get_legal_moves(obs)
        assert legal == []

    def test_terminal_state_no_legal(self):
        env = TicTacToeEnv()
        obs = (PLAYER_X, PLAYER_X, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        legal = env.get_legal_moves(obs)
        assert legal == []

    def test_legal_moves_sorted(self):
        env = TicTacToeEnv()
        obs = (PLAYER_X, EMPTY, PLAYER_O, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        legal = env.get_legal_moves(obs)
        assert legal == sorted(legal)

    def test_legal_moves_returns_list(self):
        env = TicTacToeEnv()
        obs = (EMPTY,) * 9
        legal = env.get_legal_moves(obs)
        assert isinstance(legal, list)

class TestIsDone:
    """Tests for TicTacToeEnv.is_done()."""

    def test_empty_board_not_done(self):
        env = TicTacToeEnv()
        obs = (EMPTY,) * 9
        assert env.is_done(obs) is False

    def test_x_wins_top_row(self):
        env = TicTacToeEnv()
        obs = (PLAYER_X, PLAYER_X, PLAYER_X, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        assert env.is_done(obs) is True

    def test_o_wins_middle_column(self):
        env = TicTacToeEnv()
        obs = (EMPTY, PLAYER_O, EMPTY, EMPTY, PLAYER_O, EMPTY, EMPTY, PLAYER_O, EMPTY)
        assert env.is_done(obs) is True

    def test_x_wins_diagonal(self):
        env = TicTacToeEnv()
        obs = (PLAYER_X, EMPTY, EMPTY, EMPTY, PLAYER_X, EMPTY, EMPTY, EMPTY, PLAYER_X)
        assert env.is_done(obs) is True

    def test_o_wins_anti_diagonal(self):
        env = TicTacToeEnv()
        obs = (EMPTY, EMPTY, PLAYER_O, EMPTY, PLAYER_O, EMPTY, PLAYER_O, EMPTY, EMPTY)
        assert env.is_done(obs) is True

    def test_full_board_draw(self):
        env = TicTacToeEnv()
        obs = (PLAYER_O, PLAYER_O, PLAYER_X, PLAYER_X, PLAYER_X, PLAYER_O, PLAYER_O, PLAYER_X, PLAYER_X)
        assert env.is_done(obs) is True

    def test_incomplete_game_not_done(self):
        env = TicTacToeEnv()
        obs = (PLAYER_X, PLAYER_O, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY)
        assert env.is_done(obs) is False

    def test_x_wins_bottom_row(self):
        env = TicTacToeEnv()
        obs = (EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, EMPTY, PLAYER_X, PLAYER_X, PLAYER_X)
        assert env.is_done(obs) is True

    def test_all_winning_lines_detected(self):
        """Positive test: each line in WINNING_LINES produces a terminal state."""
        env = TicTacToeEnv()
        for line in WINNING_LINES:
            obs = [EMPTY] * 9
            for idx in line:
                obs[idx] = PLAYER_X
            assert env.is_done(tuple(obs)) is True, f'Line {line} not detected as win'

class TestPositiveBehavior:
    """Positive tests that verify actual game logic, not just shapes."""

    def test_game_x_can_win(self):
        """X plays a winning game and gets REWARD_WIN."""
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        obs, _, reward, terminated, truncated, info = env.step(2)
        assert terminated is True
        assert truncated is False
        assert reward == REWARD_WIN
        assert info['winner'] == PLAYER_X

    def test_game_o_can_win(self):
        """O plays a winning game and gets REWARD_WIN."""
        env = TicTacToeEnv()
        env.reset()
        env.step(6)
        env.step(3)
        env.step(7)
        env.step(4)
        env.step(0)
        _, _, reward, terminated, _, info = env.step(5)
        assert terminated is True
        assert reward == REWARD_WIN
        assert info['winner'] == PLAYER_O

    def test_board_state_changes_after_step(self):
        """Verify the board attribute reflects placed marks."""
        env = TicTacToeEnv()
        env.reset()
        env.step(5)
        assert env.board[5] == PLAYER_X
        env.step(3)
        assert env.board[3] == PLAYER_O

    def test_legal_moves_updates_as_game_progresses(self):
        """Legal moves shrink as cells are filled."""
        env = TicTacToeEnv()
        env.reset()
        obs, _ = env.reset()
        assert len(env.get_legal_moves(obs)) == 9
        env.step(4)
        assert len(env.get_legal_moves(env.board)) == 8

    def test_winning_line_info_key(self):
        """Info dict contains 'winner' key with correct value."""
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        _, _, _, _, _, info = env.step(2)
        assert 'winner' in info
        assert info['winner'] == PLAYER_X

    def test_no_winner_info_empty(self):
        """During non-terminal play, info winner is EMPTY."""
        env = TicTacToeEnv()
        env.reset()
        _, _, _, _, _, info = env.step(0)
        assert info['winner'] == EMPTY
