import pytest
import game
from game import TicTacToeGame, EMPTY, X, O, BOARD_SIZE, NUM_CELLS, WIN_REWARD, LOSS_REWARD, DRAW_REWARD, WINNING_LINES

class TestConstants:

    def test_basic_constants(self):
        assert EMPTY == 0
        assert X == 1
        assert O == 2
        assert BOARD_SIZE == 3
        assert NUM_CELLS == 9

    def test_reward_constants(self):
        assert WIN_REWARD == 1.0
        assert LOSS_REWARD == -1.0
        assert DRAW_REWARD == 0.0

    def test_winning_lines_length_and_values(self):
        assert len(WINNING_LINES) == 8
        assert (0, 1, 2) in WINNING_LINES
        assert (3, 4, 5) in WINNING_LINES
        assert (6, 7, 8) in WINNING_LINES
        assert (0, 3, 6) in WINNING_LINES
        assert (1, 4, 7) in WINNING_LINES
        assert (2, 5, 8) in WINNING_LINES
        assert (0, 4, 8) in WINNING_LINES
        assert (2, 4, 6) in WINNING_LINES

class TestTicTacToeGameInit:

    def test_default_player_symbol_is_x(self):
        g = TicTacToeGame()
        assert g.player_symbol == X

    def test_explicit_player_symbol_x(self):
        g = TicTacToeGame(player_symbol=X)
        assert g.player_symbol == X

    def test_explicit_player_symbol_o(self):
        g = TicTacToeGame(player_symbol=O)
        assert g.player_symbol == O

    def test_invalid_player_symbol_raises_value_error(self):
        with pytest.raises(ValueError):
            TicTacToeGame(player_symbol=3)

    def test_invalid_player_symbol_zero_raises_value_error(self):
        with pytest.raises(ValueError):
            TicTacToeGame(player_symbol=0)

    def test_invalid_player_symbol_negative_raises_value_error(self):
        with pytest.raises(ValueError):
            TicTacToeGame(player_symbol=-1)

class TestTicTacToeGameReset:

    def test_reset_returns_all_empty_board_and_legal_actions(self):
        g = TicTacToeGame()
        state, actions = g.reset()
        assert state == '000000000'
        assert actions == list(range(9))

    def test_reset_clears_previous_moves(self):
        g = TicTacToeGame()
        g.reset()
        g.step(4)
        g.opponent_step(0)
        state, actions = g.reset()
        assert state == '000000000'
        assert actions == list(range(9))
        assert g.get_board() == [0] * 9
        assert not g.is_terminal()

    def test_reset_returns_tuple_of_str_and_list(self):
        g = TicTacToeGame()
        result = g.reset()
        assert isinstance(result, tuple)
        assert len(result) == 2
        state, actions = result
        assert isinstance(state, str)
        assert isinstance(actions, list)

class TestTicTacToeGameGetBoard:

    def test_initial_board_is_all_empty(self):
        g = TicTacToeGame()
        g.reset()
        board = g.get_board()
        assert board == [0] * 9
        assert len(board) == 9

    def test_board_length_is_always_nine(self):
        g = TicTacToeGame()
        g.reset()
        assert len(g.get_board()) == 9

class TestTicTacToeGameEncodeState:

    def test_initial_encode_is_nine_zeros(self):
        g = TicTacToeGame()
        g.reset()
        encoded = g.encode_state()
        assert encoded == '000000000'
        assert len(encoded) == 9

    def test_encode_after_step_reflects_placement(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(4)
        encoded = g.encode_state()
        assert encoded[4] == 'X'
        assert encoded.count('0') == 8

    def test_encode_uses_correct_characters(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(1)
        encoded = g.encode_state()
        assert encoded[0] == 'X'
        assert encoded[1] == 'O'
        assert encoded[2] == '0'

    def test_two_identical_boards_have_identical_encodings(self):
        g1 = TicTacToeGame(player_symbol=X)
        g2 = TicTacToeGame(player_symbol=X)
        g1.reset()
        g2.reset()
        g1.step(4)
        g2.step(4)
        assert g1.encode_state() == g2.encode_state()

    def test_different_boards_have_different_encodings(self):
        g1 = TicTacToeGame(player_symbol=X)
        g2 = TicTacToeGame(player_symbol=X)
        g1.reset()
        g2.reset()
        g1.step(0)
        g2.step(1)
        assert g1.encode_state() != g2.encode_state()

class TestTicTacToeGameLegalActions:

    def test_initial_legal_actions_all_cells(self):
        g = TicTacToeGame()
        g.reset()
        actions = g.legal_actions()
        assert actions == [0, 1, 2, 3, 4, 5, 6, 7, 8]
        assert all((isinstance(a, int) for a in actions))

    def test_legal_actions_shrinks_after_move(self):
        g = TicTacToeGame()
        g.reset()
        g.step(4)
        actions = g.legal_actions()
        assert 4 not in actions
        assert len(actions) == 8

    def test_legal_actions_empty_on_terminal_board(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        g.step(2)
        assert g.is_terminal()
        assert g.legal_actions() == []

    def test_legal_actions_are_sorted(self):
        g = TicTacToeGame()
        g.reset()
        g.step(5)
        g.opponent_step(2)
        actions = g.legal_actions()
        assert actions == sorted(actions)

class TestTicTacToeGameStep:

    def test_step_places_player_symbol(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        state, reward, terminal, actions = g.step(4)
        board = g.get_board()
        assert board[4] == X

    def test_step_returns_correct_types(self):
        g = TicTacToeGame()
        g.reset()
        result = g.step(0)
        assert isinstance(result, tuple)
        assert len(result) == 4
        state, reward, terminal, actions = result
        assert isinstance(state, str)
        assert isinstance(reward, float)
        assert isinstance(terminal, bool)
        assert isinstance(actions, list)

    def test_step_non_terminal_reward_is_zero(self):
        g = TicTacToeGame()
        g.reset()
        _, reward, terminal, _ = g.step(4)
        assert reward == 0.0
        assert terminal is False

    def test_step_win_gives_positive_reward(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        _, reward, terminal, actions = g.step(2)
        assert reward == WIN_REWARD
        assert terminal is True
        assert actions == []

    def test_step_illegal_action_raises_value_error(self):
        g = TicTacToeGame()
        g.reset()
        with pytest.raises(ValueError):
            g.step(9)

    def test_step_negative_action_raises_value_error(self):
        g = TicTacToeGame()
        g.reset()
        with pytest.raises(ValueError):
            g.step(-1)

    def test_step_on_occupied_cell_raises_value_error(self):
        g = TicTacToeGame()
        g.reset()
        g.step(4)
        with pytest.raises(ValueError):
            g.step(4)

    def test_step_on_terminal_game_raises_value_error(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        g.step(2)
        assert g.is_terminal()
        with pytest.raises(ValueError):
            g.step(5)

    def test_step_does_not_place_opponent_move(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(4)
        board = g.get_board()
        assert board[4] == X
        assert board.count(O) == 0

class TestTicTacToeGameOpponentStep:

    def test_opponent_step_places_opponent_symbol(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.opponent_step(4)
        board = g.get_board()
        assert board[4] == O

    def test_opponent_step_returns_correct_types(self):
        g = TicTacToeGame()
        g.reset()
        result = g.opponent_step(0)
        assert isinstance(result, tuple)
        assert len(result) == 4
        state, reward, terminal, actions = result
        assert isinstance(state, str)
        assert isinstance(reward, float)
        assert isinstance(terminal, bool)
        assert isinstance(actions, list)

    def test_opponent_step_non_terminal_reward_is_zero(self):
        g = TicTacToeGame()
        g.reset()
        _, reward, terminal, _ = g.opponent_step(4)
        assert reward == 0.0
        assert terminal is False

    def test_opponent_step_win_gives_negative_reward(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        g.step(6)
        _, reward, terminal, actions = g.opponent_step(5)
        assert reward == LOSS_REWARD
        assert terminal is True
        assert actions == []

    def test_opponent_step_illegal_action_raises_value_error(self):
        g = TicTacToeGame()
        g.reset()
        with pytest.raises(ValueError):
            g.opponent_step(9)

    def test_opponent_step_on_occupied_cell_raises_value_error(self):
        g = TicTacToeGame()
        g.reset()
        g.step(4)
        with pytest.raises(ValueError):
            g.opponent_step(4)

    def test_opponent_step_on_terminal_game_raises_value_error(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        g.step(2)
        assert g.is_terminal()
        with pytest.raises(ValueError):
            g.opponent_step(7)

    def test_opponent_symbol_is_complement_of_player(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.opponent_step(0)
        board = g.get_board()
        assert board[0] == O
        g_as_o = TicTacToeGame(player_symbol=O)
        g_as_o.reset()
        g_as_o.opponent_step(0)
        board_o = g_as_o.get_board()
        assert board_o[0] == X

    def test_opponent_step_on_full_board_no_winner_returns_non_terminal(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(4)
        g.opponent_step(8)
        g.step(0)
        g.opponent_step(6)
        g.step(2)
        g.opponent_step(7)
        g.step(5)
        _, reward, terminal, actions = g.opponent_step(1)
        assert terminal is False
        assert reward == 0.0
        assert actions == [3]
        assert g.is_terminal() is False
        _, reward2, terminal2, actions2 = g.step(3)
        assert terminal2 is True
        assert reward2 == DRAW_REWARD
        assert actions2 == []
        assert g.is_terminal() is True

class TestTicTacToeGameIsTerminal:

    def test_initial_board_is_not_terminal(self):
        g = TicTacToeGame()
        g.reset()
        assert g.is_terminal() is False

    def test_board_full_with_no_winner_is_terminal(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(4)
        g.opponent_step(8)
        g.step(0)
        g.opponent_step(6)
        g.step(2)
        g.opponent_step(7)
        g.step(5)
        g.opponent_step(1)
        assert g.is_terminal() is False
        board = g.get_board()
        assert board[3] == EMPTY
        _, reward, terminal, actions = g.step(3)
        assert terminal is True
        assert reward == DRAW_REWARD
        assert actions == []
        assert g.is_terminal() is True
        board = g.get_board()
        assert all((cell != EMPTY for cell in board))
        assert board[4] == X
        assert board[0] == X
        assert board[2] == X
        assert board[5] == X
        assert board[3] == X
        assert board[8] == O
        assert board[6] == O
        assert board[7] == O
        assert board[1] == O
        for line in WINNING_LINES:
            assert not all((board[c] == X for c in line))
            assert not all((board[c] == O for c in line))

    def test_player_win_is_terminal(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        g.step(2)
        assert g.is_terminal() is True

    def test_opponent_win_is_terminal(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        g.step(6)
        g.opponent_step(5)
        assert g.is_terminal() is True

    def test_not_terminal_mid_game(self):
        g = TicTacToeGame()
        g.reset()
        g.step(4)
        g.opponent_step(0)
        assert g.is_terminal() is False

class TestTicTacToeGameFullGame:

    def test_complete_game_x_wins(self):
        g = TicTacToeGame(player_symbol=X)
        state, actions = g.reset()
        assert state == '000000000'
        assert actions == list(range(9))
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        _, reward, terminal, actions = g.step(2)
        assert terminal is True
        assert reward == WIN_REWARD
        assert actions == []
        assert g.is_terminal() is True
        assert g.encode_state() == 'XXXOO0000'

    def test_complete_game_draw(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(4)
        g.opponent_step(8)
        g.step(0)
        g.opponent_step(6)
        g.step(2)
        g.opponent_step(7)
        g.step(5)
        g.opponent_step(1)
        assert g.is_terminal() is False
        _, reward, terminal, actions = g.step(3)
        assert terminal is True
        assert reward == DRAW_REWARD
        assert g.is_terminal() is True
        assert g.legal_actions() == []
        assert g.encode_state() == 'XXXXOOOOO'

    def test_complete_game_opponent_wins(self):
        g = TicTacToeGame(player_symbol=X)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        g.step(6)
        _, reward, terminal, actions = g.opponent_step(5)
        assert terminal is True
        assert reward == LOSS_REWARD
        assert actions == []
        assert g.is_terminal() is True

    def test_game_as_player_o(self):
        g = TicTacToeGame(player_symbol=O)
        g.reset()
        g.step(0)
        g.opponent_step(3)
        g.step(1)
        g.opponent_step(4)
        _, reward, terminal, actions = g.step(2)
        assert terminal is True
        assert reward == WIN_REWARD
        assert actions == []
        board = g.get_board()
        assert board[0] == O
        assert board[1] == O
        assert board[2] == O
        assert board[3] == X
        assert board[4] == X

class TestTicTacToeGameStepCounter:

    def test_legal_actions_correct_after_multiple_moves(self):
        g = TicTacToeGame()
        g.reset()
        g.step(0)
        g.opponent_step(1)
        g.step(2)
        actions = g.legal_actions()
        assert 0 not in actions
        assert 1 not in actions
        assert 2 not in actions
        assert len(actions) == 6
        assert actions == [3, 4, 5, 6, 7, 8]
