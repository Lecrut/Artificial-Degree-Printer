import pytest
from game import TicTacToeGame, BOARD_SIZE, CELL_EMPTY, CELL_PLAYER, CELL_OPPONENT
from parameters import REWARD_WIN, REWARD_LOSS, REWARD_DRAW

class TestConstants:

    def test_board_size(self):
        assert BOARD_SIZE == 3

    def test_cell_empty(self):
        assert CELL_EMPTY == '.'

    def test_cell_player(self):
        assert CELL_PLAYER == 'X'

    def test_cell_opponent(self):
        assert CELL_OPPONENT == 'O'

class TestInitialization:

    def test_initial_attributes(self):
        game = TicTacToeGame(use_symmetry=False)
        assert game.player_symbol == 'X'
        assert game.opponent_symbol == 'O'
        assert game.current_turn == 'X'
        assert game.game_over is False
        assert game.use_symmetry is False

    def test_initial_attributes_symmetry_true(self):
        game = TicTacToeGame(use_symmetry=True)
        assert game.use_symmetry is True
        assert game.player_symbol == 'X'
        assert game.current_turn == 'X'

    def test_board_length(self):
        game = TicTacToeGame(use_symmetry=False)
        assert len(game.board) == 9

    def test_board_all_empty(self):
        game = TicTacToeGame(use_symmetry=False)
        for cell in game.board:
            assert cell == CELL_EMPTY

class TestReset:

    def test_reset_clears_board(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.reset()
        for cell in game.board:
            assert cell == CELL_EMPTY

    def test_reset_clears_game_over(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(1)
        game.step(3)
        game.reset()
        assert game.game_over is False

    def test_reset_sets_current_turn_to_player(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.reset()
        assert game.current_turn == 'X'

    def test_reset_legal_actions_all(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(4)
        game.reset()
        assert game.legal_actions() == list(range(9))

    def test_reset_state_key_all_empty(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(4)
        game.reset()
        key = game.state_key()
        assert key == '.........'
        assert len(key) == 9

class TestLegalActions:

    def test_initial_legal_actions(self):
        game = TicTacToeGame(use_symmetry=False)
        assert game.legal_actions() == [0, 1, 2, 3, 4, 5, 6, 7, 8]

    def test_legal_actions_sorted(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(4)
        game.step(0)
        actions = game.legal_actions()
        assert actions == sorted(actions)

    def test_legal_actions_excludes_taken(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(4)
        game.step(0)
        actions = game.legal_actions()
        assert 4 not in actions
        assert 0 not in actions
        assert len(actions) == 7

    def test_legal_actions_empty_when_terminal(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        assert game.legal_actions() == []

    def test_legal_actions_empty_when_board_full_draw(self):
        game = TicTacToeGame(use_symmetry=False)
        moves = [0, 1, 2, 3, 4, 5, 6, 8, 7]
        for m in moves:
            if not game.is_terminal():
                game.step(m)
        assert game.is_terminal()
        assert game.legal_actions() == []

class TestStep:

    def test_step_places_symbol(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(4)
        assert game.board[4] == CELL_PLAYER

    def test_step_alternates_turns(self):
        game = TicTacToeGame(use_symmetry=False)
        assert game.current_turn == 'X'
        game.step(0)
        assert game.current_turn == 'O'
        game.step(1)
        assert game.current_turn == 'X'

    def test_step_returns_tuple_of_three(self):
        game = TicTacToeGame(use_symmetry=False)
        result = game.step(0)
        assert isinstance(result, tuple)
        assert len(result) == 3

    def test_step_non_terminal_returns_zero_reward(self):
        game = TicTacToeGame(use_symmetry=False)
        terminal, reward, player_won = game.step(0)
        assert terminal is False
        assert reward == 0.0
        assert player_won is False

    def test_step_raises_on_taken_cell(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        with pytest.raises(ValueError):
            game.step(0)

    def test_step_raises_when_game_over(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        with pytest.raises(ValueError):
            game.step(8)

    def test_step_raises_invalid_action(self):
        game = TicTacToeGame(use_symmetry=False)
        with pytest.raises(ValueError):
            game.step(9)

    def test_x_wins_top_row(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        terminal, reward, player_won = game.step(2)
        assert terminal is True
        assert reward == REWARD_WIN
        assert player_won is True

    def test_o_wins_middle_column(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(8)
        terminal, reward, player_won = game.step(5)
        assert terminal is True
        assert reward == REWARD_LOSS
        assert player_won is False

    def test_draw(self):
        game = TicTacToeGame(use_symmetry=False)
        moves = [0, 4, 8, 2, 6, 3, 1, 7, 5]
        for i, m in enumerate(moves):
            if i < len(moves) - 1:
                terminal, _, _ = game.step(m)
                assert terminal is False
            else:
                terminal, reward, player_won = game.step(m)
                assert terminal is True
                assert reward == REWARD_DRAW
                assert player_won is False

    def test_x_wins_diagonal_0_4_8(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(1)
        game.step(4)
        game.step(2)
        terminal, reward, player_won = game.step(8)
        assert terminal is True
        assert reward == REWARD_WIN
        assert player_won is True

    def test_x_wins_anti_diagonal_2_4_6(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(2)
        game.step(0)
        game.step(4)
        game.step(1)
        terminal, reward, player_won = game.step(6)
        assert terminal is True
        assert reward == REWARD_WIN
        assert player_won is True

    def test_o_wins_bottom_row(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(6)
        game.step(4)
        game.step(7)
        terminal, reward, player_won = game.step(2)
        assert terminal is True
        assert reward == REWARD_WIN
        assert player_won is True

    def test_reward_from_x_perspective_when_o_makes_last_move(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        terminal, reward, player_won = game.step(2)
        assert reward == REWARD_WIN
        assert player_won is True

    def test_o_places_correct_symbol(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(4)
        assert game.board[4] == CELL_OPPONENT

class TestIsTerminal:

    def test_not_terminal_initially(self):
        game = TicTacToeGame(use_symmetry=False)
        assert game.is_terminal() is False

    def test_terminal_after_x_wins(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(2)
        assert game.is_terminal() is True

    def test_terminal_after_o_wins(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(6)
        game.step(4)
        game.step(7)
        game.step(2)
        assert game.is_terminal() is True

    def test_terminal_after_draw(self):
        moves = [0, 4, 8, 2, 6, 3, 1, 7, 5]
        game = TicTacToeGame(use_symmetry=False)
        for m in moves:
            game.step(m)
        assert game.is_terminal() is True

    def test_not_terminal_mid_game(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(4)
        assert game.is_terminal() is False

class TestStateKey:

    def test_initial_state_key_no_symmetry(self):
        game = TicTacToeGame(use_symmetry=False)
        key = game.state_key()
        assert isinstance(key, str)
        assert len(key) == 9
        assert key == '.........'

    def test_state_key_after_moves(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(4)
        key = game.state_key()
        assert len(key) == 9
        assert key[0] == CELL_PLAYER
        assert key[4] == CELL_OPPONENT

    def test_state_key_reflects_board(self):
        game = TicTacToeGame(use_symmetry=False)
        game.step(0)
        game.step(1)
        key = game.state_key()
        assert key[0] == 'X'
        assert key[1] == 'O'
        for i in range(2, 9):
            assert key[i] == '.'

    def test_state_key_with_symmetry_all_empty(self):
        game = TicTacToeGame(use_symmetry=True)
        key = game.state_key()
        assert key == '.........'

    def test_symmetry_180_rotation_same_key(self):
        game1 = TicTacToeGame(use_symmetry=True)
        game1.step(0)
        game1.step(8)
        game1.step(6)
        key1 = game1.state_key()
        game2 = TicTacToeGame(use_symmetry=True)
        game2.step(8)
        game2.step(0)
        game2.step(2)
        key2 = game2.state_key()
        assert key1 == key2

    def test_symmetry_reflection_same_key(self):
        game1 = TicTacToeGame(use_symmetry=True)
        game1.step(0)
        game1.step(2)
        game1.step(4)
        key1 = game1.state_key()
        game2 = TicTacToeGame(use_symmetry=True)
        game2.step(2)
        game2.step(8)
        game2.step(4)
        key2 = game2.state_key()
        assert key1 == key2

    def test_no_symmetry_different_boards_different_keys(self):
        game1 = TicTacToeGame(use_symmetry=False)
        game1.step(0)
        game1.step(4)
        key1 = game1.state_key()
        game2 = TicTacToeGame(use_symmetry=False)
        game2.step(8)
        game2.step(4)
        key2 = game2.state_key()
        assert key1 != key2

    def test_symmetry_key_length_is_9(self):
        game = TicTacToeGame(use_symmetry=True)
        game.step(0)
        game.step(4)
        key = game.state_key()
        assert len(key) == 9

    def test_state_key_contains_only_valid_chars(self):
        game = TicTacToeGame(use_symmetry=True)
        game.step(0)
        game.step(1)
        game.step(4)
        key = game.state_key()
        for ch in key:
            assert ch in ('.', 'X', 'O')

    def test_symmetry_90_cw_rotation_same_key(self):
        game1 = TicTacToeGame(use_symmetry=True)
        game1.step(0)
        game1.step(1)
        game1.step(4)
        key1 = game1.state_key()
        game2 = TicTacToeGame(use_symmetry=True)
        game2.step(2)
        game2.step(5)
        game2.step(4)
        key2 = game2.state_key()
        assert key1 == key2

    def test_symmetry_key_is_lexicographically_smallest(self):
        game = TicTacToeGame(use_symmetry=True)
        game.step(0)
        game.step(4)
        game.step(8)
        key = game.state_key()
        raw = [CELL_EMPTY] * 9
        raw[0] = CELL_PLAYER
        raw[4] = CELL_OPPONENT
        raw[8] = CELL_PLAYER
        raw_str = ''.join(raw)
        assert key <= raw_str
