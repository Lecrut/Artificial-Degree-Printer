import pytest
import numpy as np
from game import TicTacToe, BOARD_SIZE, NUM_CELLS, EMPTY, PLAYER, OPPONENT, REWARD_WIN, REWARD_LOSS, REWARD_DRAW

class TestConstants:
    """Tests for module-level constants."""

    def test_board_size(self):
        assert BOARD_SIZE == 3

    def test_num_cells(self):
        assert NUM_CELLS == 9

    def test_empty(self):
        assert EMPTY == 0

    def test_player(self):
        assert PLAYER == 1

    def test_opponent(self):
        assert OPPONENT == -1

    def test_reward_win(self):
        assert REWARD_WIN == 1

    def test_reward_loss(self):
        assert REWARD_LOSS == -1

    def test_reward_draw(self):
        assert REWARD_DRAW == 0

class TestTicTacToeInit:
    """Tests for TicTacToe.__init__."""

    def test_board_is_list_of_nine_empties(self):
        game = TicTacToe()
        assert isinstance(game.board, list)
        assert len(game.board) == NUM_CELLS
        assert all((cell == EMPTY for cell in game.board))

    def test_current_player_is_player(self):
        game = TicTacToe()
        assert game.current_player == PLAYER

    def test_not_terminal(self):
        game = TicTacToe()
        assert game.terminal is False

    def test_last_reward_is_zero(self):
        game = TicTacToe()
        assert game.last_reward == 0

    def test_independent_instances(self):
        """Two instances must not interfere with each other."""
        g1 = TicTacToe()
        g2 = TicTacToe()
        g1.step(0)
        assert g2.board == [EMPTY] * NUM_CELLS

class TestTicTacToeReset:
    """Tests for TicTacToe.reset."""

    def test_reset_returns_player(self):
        game = TicTacToe()
        result = game.reset()
        assert result == PLAYER

    def test_reset_clears_board(self):
        game = TicTacToe()
        game.step(0)
        game.reset()
        assert all((cell == EMPTY for cell in game.board))
        assert len(game.board) == NUM_CELLS

    def test_reset_clears_terminal(self):
        game = TicTacToe()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        game.reset()
        assert game.terminal is False

    def test_reset_sets_last_reward_to_zero(self):
        game = TicTacToe()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        game.reset()
        assert game.last_reward == 0

    def test_reset_sets_current_player(self):
        game = TicTacToe()
        game.step(0)
        game.reset()
        assert game.current_player == PLAYER

class TestTicTacToeLegalMoves:
    """Tests for TicTacToe.legal_moves."""

    def test_all_moves_available_at_start(self):
        game = TicTacToe()
        moves = game.legal_moves()
        assert moves == list(range(9))

    def test_moves_sorted(self):
        game = TicTacToe()
        game.step(4)
        moves = game.legal_moves()
        assert moves == sorted(moves)

    def test_taken_cells_excluded(self):
        game = TicTacToe()
        game.step(4)
        moves = game.legal_moves()
        assert 4 not in moves
        assert len(moves) == 8

    def test_empty_when_terminal_by_win(self):
        game = TicTacToe()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        assert game.is_terminal() is True
        moves = game.legal_moves()
        assert moves == []

    def test_returns_list_of_ints(self):
        game = TicTacToe()
        moves = game.legal_moves()
        assert isinstance(moves, list)
        assert all((isinstance(m, int) for m in moves))

class TestTicTacToeStep:
    """Tests for TicTacToe.step."""

    def test_step_places_mark(self):
        game = TicTacToe()
        game.step(0)
        assert game.board[0] == PLAYER

    def test_step_alternates_player(self):
        game = TicTacToe()
        game.step(0)
        assert game.current_player == OPPONENT
        game.step(1)
        assert game.current_player == PLAYER

    def test_step_returns_four_tuple(self):
        game = TicTacToe()
        result = game.step(0)
        assert isinstance(result, tuple)
        assert len(result) == 4

    def test_step_returns_state_key_string(self):
        game = TicTacToe()
        state_key, reward, terminal, info = game.step(0)
        assert isinstance(state_key, str)
        assert len(state_key) == 9

    def test_step_non_terminal_reward_zero(self):
        game = TicTacToe()
        _, reward, terminal, info = game.step(0)
        assert reward == 0
        assert terminal is False
        assert info is None

    def test_step_invalid_action_raises_value_error(self):
        game = TicTacToe()
        game.step(0)
        with pytest.raises(ValueError):
            game.step(0)

    def test_step_on_terminal_raises_value_error(self):
        game = TicTacToe()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        with pytest.raises(ValueError):
            game.step(5)

    def test_step_out_of_range_raises_value_error(self):
        game = TicTacToe()
        with pytest.raises(ValueError):
            game.step(9)
        with pytest.raises(ValueError):
            game.step(-1)

class TestTicTacToeIsTerminal:
    """Tests for TicTacToe.is_terminal."""

    def test_not_terminal_at_start(self):
        game = TicTacToe()
        assert game.is_terminal() is False

    def test_not_terminal_mid_game(self):
        game = TicTacToe()
        game.step(0)
        game.step(1)
        assert game.is_terminal() is False

    def test_player_row_win(self):
        game = TicTacToe()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        assert game.is_terminal() is True
        assert game.terminal is True

    def test_player_column_win(self):
        game = TicTacToe()
        game.step(0)
        game.step(1)
        game.step(3)
        game.step(2)
        game.step(6)
        assert game.is_terminal() is True

    def test_opponent_row_win(self):
        game = TicTacToe()
        game.step(4)
        game.step(0)
        game.step(5)
        game.step(1)
        game.step(8)
        game.step(2)
        assert game.is_terminal() is True

    def test_draw_terminal(self):
        game = TicTacToe()
        game.step(0)
        game.step(4)
        game.step(1)
        game.step(2)
        game.step(6)
        game.step(3)
        game.step(5)
        game.step(7)
        game.step(8)
        assert game.is_terminal() is True

    def test_diagonal_win_player(self):
        game = TicTacToe()
        game.step(0)
        game.step(3)
        game.step(4)
        game.step(5)
        game.step(8)
        assert game.is_terminal() is True

class TestTicTacToeReward:
    """Tests for TicTacToe.reward."""

    def _play_player_win(self):
        game = TicTacToe()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        return game

    def _play_opponent_win(self):
        game = TicTacToe()
        game.step(4)
        game.step(0)
        game.step(5)
        game.step(1)
        game.step(8)
        game.step(2)
        return game

    def _play_draw(self):
        game = TicTacToe()
        game.step(0)
        game.step(4)
        game.step(1)
        game.step(2)
        game.step(6)
        game.step(3)
        game.step(5)
        game.step(7)
        game.step(8)
        return game

    def test_reward_not_terminal_raises_runtime_error(self):
        game = TicTacToe()
        with pytest.raises(RuntimeError):
            game.reward(PLAYER)

    def test_player_win_reward_for_player(self):
        game = self._play_player_win()
        assert game.reward(PLAYER) == REWARD_WIN

    def test_player_win_reward_for_opponent(self):
        game = self._play_player_win()
        assert game.reward(OPPONENT) == REWARD_LOSS

    def test_opponent_win_reward_for_player(self):
        game = self._play_opponent_win()
        assert game.reward(PLAYER) == REWARD_LOSS

    def test_opponent_win_reward_for_opponent(self):
        game = self._play_opponent_win()
        assert game.reward(OPPONENT) == REWARD_WIN

    def test_draw_reward_for_player(self):
        game = self._play_draw()
        assert game.reward(PLAYER) == REWARD_DRAW

    def test_draw_reward_for_opponent(self):
        game = self._play_draw()
        assert game.reward(OPPONENT) == REWARD_DRAW

    def test_invalid_player_raises_value_error(self):
        game = self._play_player_win()
        with pytest.raises(ValueError):
            game.reward(0)

class TestTicTacToeStateKey:
    """Tests for TicTacToe.state_key."""

    def test_initial_state_key(self):
        game = TicTacToe()
        key = game.state_key()
        assert isinstance(key, str)
        assert len(key) == 9
        assert key == '000000000'

    def test_after_player_move(self):
        game = TicTacToe()
        game.step(0)
        key = game.state_key()
        assert key[0] == 'X'
        assert key[1:] == '00000000'

    def test_after_opponent_move(self):
        game = TicTacToe()
        game.step(0)
        game.step(1)
        key = game.state_key()
        assert key[0] == 'X'
        assert key[1] == 'O'

    def test_same_board_same_key(self):
        """Same board configuration always produces the same string."""
        game = TicTacToe()
        game.step(0)
        game.step(4)
        key1 = game.state_key()
        game.reset()
        game.step(4)
        game.reset()
        game.step(0)
        game.step(4)
        key2 = game.state_key()
        assert key1 == key2

    def test_state_key_uses_correct_symbols(self):
        game = TicTacToe()
        game.step(0)
        game.step(1)
        game.step(2)
        key = game.state_key()
        assert key == 'XOX000000'

    def test_state_key_reflects_all_cells(self):
        game = TicTacToe()
        game.reset()
        game.step(0)
        game.step(1)
        game.step(4)
        game.step(2)
        key = game.state_key()
        assert len(key) == 9
        assert key[0] == 'X'
        assert key[1] == 'O'
        assert key[2] == 'O'
        assert key[4] == 'X'
        assert key[3] == '0'

class TestTicTacToeFullGame:
    """Integration tests playing full games."""

    def test_player_wins_top_row(self):
        game = TicTacToe()
        state_key, reward, terminal, info = (None, 0, False, None)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        state_key, reward, terminal, info = game.step(2)
        assert terminal is True
        assert reward == REWARD_WIN
        assert game.terminal is True
        assert game.last_reward == REWARD_WIN

    def test_opponent_wins_bottom_row(self):
        game = TicTacToe()
        game.step(0)
        game.step(6)
        game.step(1)
        game.step(7)
        game.step(3)
        state_key, reward, terminal, info = game.step(8)
        assert terminal is True
        assert reward == REWARD_LOSS
        assert game.last_reward == REWARD_LOSS

    def test_draw_game_reward(self):
        game = TicTacToe()
        game.step(0)
        game.step(2)
        game.step(1)
        game.step(3)
        game.step(5)
        game.step(4)
        game.step(6)
        game.step(7)
        state_key, reward, terminal, info = game.step(8)
        assert terminal is True
        assert reward == REWARD_DRAW
        assert game.last_reward == REWARD_DRAW

    def test_last_reward_updated_on_terminal_step(self):
        game = TicTacToe()
        game.step(0)
        assert game.last_reward == 0
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        assert game.last_reward == REWARD_WIN

    def test_legal_moves_decreases_as_game_progresses(self):
        game = TicTacToe()
        assert len(game.legal_moves()) == 9
        game.step(0)
        assert len(game.legal_moves()) == 8
        game.step(1)
        assert len(game.legal_moves()) == 7
