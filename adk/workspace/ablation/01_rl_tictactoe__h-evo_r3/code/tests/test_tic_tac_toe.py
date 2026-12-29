import pytest
import random
from tic_tac_toe import Game, EMPTY, PLAYER_X, PLAYER_O, N_CELLS, WIN_REWARD, DRAW_REWARD, LOSS_REWARD, WINNING_LINES, INITIAL_BOARD

class TestConstants:

    def test_constants_have_expected_types_and_values(self):
        assert isinstance(EMPTY, int)
        assert isinstance(PLAYER_X, int)
        assert isinstance(PLAYER_O, int)
        assert isinstance(N_CELLS, int)
        assert isinstance(WIN_REWARD, float)
        assert isinstance(DRAW_REWARD, float)
        assert isinstance(LOSS_REWARD, float)
        assert EMPTY == 0
        assert PLAYER_X == 1
        assert PLAYER_O == 2
        assert N_CELLS == 9

    def test_winning_lines_count_and_types(self):
        assert isinstance(WINNING_LINES, list)
        assert len(WINNING_LINES) == 8
        for line in WINNING_LINES:
            assert isinstance(line, tuple)
            assert len(line) == 3
            for idx in line:
                assert isinstance(idx, int)
                assert 0 <= idx <= 8

    def test_initial_board_is_all_empty(self):
        assert isinstance(INITIAL_BOARD, tuple)
        assert len(INITIAL_BOARD) == N_CELLS
        assert all((cell == EMPTY for cell in INITIAL_BOARD))

class TestGameInit:

    def test_new_game_has_empty_board(self):
        game = Game()
        board = game.board()
        assert isinstance(board, tuple)
        assert len(board) == N_CELLS
        assert all((cell == EMPTY for cell in board))

    def test_new_game_current_player_is_x(self):
        game = Game()
        assert game.current_player() == PLAYER_X

    def test_new_game_is_not_terminal(self):
        game = Game()
        assert game.is_terminal() is False

    def test_new_game_reward_is_zero(self):
        game = Game()
        assert game.reward() == 0.0

    def test_new_game_legal_moves_are_all_cells(self):
        game = Game()
        moves = game.legal_moves()
        assert isinstance(moves, list)
        assert moves == list(range(N_CELLS))

class TestGameReset:

    def test_reset_clears_board(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.reset()
        board = game.board()
        assert all((cell == EMPTY for cell in board))

    def test_reset_sets_player_to_x(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 1)
        game.reset()
        assert game.current_player() == PLAYER_X

    def test_reset_clears_terminal_state(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        assert game.is_terminal() is True
        game.reset()
        assert game.is_terminal() is False
        assert game.reward() == 0.0

    def test_reset_legal_moves_are_all_cells(self):
        game = Game()
        game.apply_move(PLAYER_X, 5)
        game.reset()
        assert game.legal_moves() == list(range(N_CELLS))

class TestGameStep:

    def test_step_places_symbol_and_returns_tuple(self):
        game = Game()
        result = game.step(4)
        assert isinstance(result, tuple)
        assert len(result) == 4
        board, reward, done, info = result
        assert isinstance(board, tuple)
        assert board[4] == PLAYER_X
        assert isinstance(reward, float)
        assert isinstance(done, bool)
        assert isinstance(info, dict)

    def test_step_alternates_player(self):
        game = Game()
        assert game.current_player() == PLAYER_X
        game.step(0)
        assert game.current_player() == PLAYER_O
        game.step(3)
        assert game.current_player() == PLAYER_X

    def test_step_raises_on_terminal_game(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        with pytest.raises(ValueError):
            game.step(5)

    def test_step_raises_on_invalid_action_out_of_range(self):
        game = Game()
        with pytest.raises(ValueError):
            game.step(9)

    def test_step_raises_on_occupied_cell(self):
        game = Game()
        game.step(0)
        with pytest.raises(ValueError):
            game.step(0)

    def test_step_returns_zero_reward_on_non_terminal(self):
        game = Game()
        _, reward, done, _ = game.step(0)
        assert reward == 0.0
        assert done is False

    def test_step_x_wins_returns_correct_reward(self):
        game = Game()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        _, reward, done, _ = game.step(2)
        assert reward == WIN_REWARD
        assert done is True

    def test_step_o_wins_returns_zero_reward(self):
        game = Game()
        game.step(0)
        game.step(3)
        game.step(1)
        game.step(4)
        game.step(6)
        _, reward, done, _ = game.step(5)
        assert reward == LOSS_REWARD
        assert done is True

class TestGameApplyMove:

    def test_apply_move_places_symbol(self):
        game = Game()
        game.apply_move(PLAYER_X, 5)
        assert game.board()[5] == PLAYER_X

    def test_apply_move_switches_player(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        assert game.current_player() == PLAYER_O
        game.apply_move(PLAYER_O, 1)
        assert game.current_player() == PLAYER_X

    def test_apply_move_raises_on_terminal(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        with pytest.raises(ValueError):
            game.apply_move(PLAYER_X, 5)

    def test_apply_move_raises_on_wrong_player_turn(self):
        game = Game()
        with pytest.raises(ValueError):
            game.apply_move(PLAYER_O, 0)

    def test_apply_move_raises_on_invalid_action(self):
        game = Game()
        with pytest.raises(ValueError):
            game.apply_move(PLAYER_X, 10)

    def test_apply_move_detects_x_win(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        assert game.is_terminal() is True
        assert game.reward() == WIN_REWARD

    def test_apply_move_detects_o_win(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 6)
        game.apply_move(PLAYER_O, 5)
        assert game.is_terminal() is True
        assert game.reward() == LOSS_REWARD

    def test_apply_move_detects_draw(self) -> None:
        game = Game()
        draw_moves = [(PLAYER_X, 4), (PLAYER_O, 0), (PLAYER_X, 8), (PLAYER_O, 2), (PLAYER_X, 6), (PLAYER_O, 3), (PLAYER_X, 5), (PLAYER_O, 7), (PLAYER_X, 1)]
        for player, action in draw_moves:
            game.apply_move(player, action)
        assert game.is_terminal() is True
        assert game.reward() == DRAW_REWARD

class TestGameLegalMoves:

    def test_legal_moves_returns_sorted_list(self):
        game = Game()
        moves = game.legal_moves()
        assert isinstance(moves, list)
        assert moves == sorted(moves)
        assert moves == [0, 1, 2, 3, 4, 5, 6, 7, 8]

    def test_legal_moves_excludes_occupied_cells(self):
        game = Game()
        game.apply_move(PLAYER_X, 4)
        moves = game.legal_moves()
        assert 4 not in moves
        assert len(moves) == 8

    def test_legal_moves_empty_on_terminal(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        assert game.legal_moves() == []

    def test_legal_moves_returns_new_list_each_call(self):
        game = Game()
        moves1 = game.legal_moves()
        moves2 = game.legal_moves()
        moves1.append(999)
        assert 999 not in game.legal_moves()

class TestGameIsTerminal:

    def test_is_terminal_false_on_new_game(self):
        game = Game()
        assert game.is_terminal() is False

    def test_is_terminal_true_on_x_win(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        assert game.is_terminal() is True

    def test_is_terminal_true_on_draw(self) -> None:
        game = Game()
        draw_moves = [(PLAYER_X, 4), (PLAYER_O, 0), (PLAYER_X, 8), (PLAYER_O, 2), (PLAYER_X, 6), (PLAYER_O, 3), (PLAYER_X, 5), (PLAYER_O, 7), (PLAYER_X, 1)]
        for player, action in draw_moves:
            game.apply_move(player, action)
        assert game.is_terminal() is True

    def test_is_terminal_false_mid_game(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 4)
        assert game.is_terminal() is False

class TestGameReward:

    def test_reward_zero_on_non_terminal(self):
        game = Game()
        assert game.reward() == 0.0
        game.apply_move(PLAYER_X, 0)
        assert game.reward() == 0.0

    def test_reward_win_reward_when_x_wins(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        assert game.reward() == WIN_REWARD

    def test_reward_loss_reward_when_o_wins(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 6)
        game.apply_move(PLAYER_O, 5)
        assert game.reward() == LOSS_REWARD

    def test_reward_draw_reward_on_draw(self) -> None:
        game = Game()
        draw_moves = [(PLAYER_X, 4), (PLAYER_O, 0), (PLAYER_X, 8), (PLAYER_O, 2), (PLAYER_X, 6), (PLAYER_O, 3), (PLAYER_X, 5), (PLAYER_O, 7), (PLAYER_X, 1)]
        for player, action in draw_moves:
            game.apply_move(player, action)
        assert game.reward() == DRAW_REWARD

class TestGameBoard:

    def test_board_is_immutable_tuple(self) -> None:
        game = Game()
        board = game.board()
        assert isinstance(board, tuple)
        assert not hasattr(board, '__setitem__')

    def test_board_reflects_moves(self):
        game = Game()
        game.apply_move(PLAYER_X, 4)
        board = game.board()
        assert board[4] == PLAYER_X
        assert board[0] == EMPTY

    def test_board_on_new_game_all_empty(self):
        game = Game()
        board = game.board()
        assert all((cell == EMPTY for cell in board))

class TestGameCurrentPlayer:

    def test_current_player_x_on_new_game(self):
        game = Game()
        assert game.current_player() == PLAYER_X

    def test_current_player_alternates(self):
        game = Game()
        assert game.current_player() == PLAYER_X
        game.apply_move(PLAYER_X, 0)
        assert game.current_player() == PLAYER_O
        game.apply_move(PLAYER_O, 1)
        assert game.current_player() == PLAYER_X

class TestGameSelectRandomAction:

    def test_select_random_action_returns_valid_move(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        rng = random.Random(42)
        legal_before = game.legal_moves()
        action = game.select_random_action(rng)
        assert isinstance(action, int)
        assert action in legal_before

    def test_select_random_action_returns_minus_one_on_x_turn(self):
        game = Game()
        rng = random.Random(42)
        action = game.select_random_action(rng)
        assert action == -1

    def test_select_random_action_returns_minus_one_on_terminal(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        rng = random.Random(42)
        action = game.select_random_action(rng)
        assert action == -1

    def test_select_random_action_applies_move_for_o(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        rng = random.Random(123)
        action = game.select_random_action(rng)
        assert game.board()[action] == PLAYER_O
        assert action in range(9)

    def test_select_random_action_deterministic_with_seed(self):
        game1 = Game()
        game1.apply_move(PLAYER_X, 0)
        rng1 = random.Random(999)
        action1 = game1.select_random_action(rng1)
        game2 = Game()
        game2.apply_move(PLAYER_X, 0)
        rng2 = random.Random(999)
        action2 = game2.select_random_action(rng2)
        assert action1 == action2

    def test_select_random_action_does_not_change_state_on_terminal(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        board_before = game.board()
        player_before = game.current_player()
        rng = random.Random(42)
        game.select_random_action(rng)
        assert game.board() == board_before
        assert game.current_player() == player_before

class TestGameIntegration:

    def test_full_game_until_x_wins(self):
        game = Game()
        game.apply_move(PLAYER_X, 0)
        game.apply_move(PLAYER_O, 3)
        game.apply_move(PLAYER_X, 1)
        game.apply_move(PLAYER_O, 4)
        game.apply_move(PLAYER_X, 2)
        assert game.is_terminal()
        assert game.reward() == WIN_REWARD
        board = game.board()
        assert board[0] == PLAYER_X
        assert board[1] == PLAYER_X
        assert board[2] == PLAYER_X

    def test_full_game_with_random_opponent(self):
        game = Game()
        rng = random.Random(42)
        max_moves = 20
        moves_played = 0
        while not game.is_terminal() and moves_played < max_moves:
            if game.current_player() == PLAYER_X:
                moves = game.legal_moves()
                action = moves[0]
                game.apply_move(PLAYER_X, action)
            else:
                game.select_random_action(rng)
            moves_played += 1
        assert game.is_terminal()

    def test_board_immutability_through_returned_tuple(self):
        game = Game()
        board = game.board()
        game.apply_move(PLAYER_X, 0)
        assert board[0] == EMPTY
        assert game.board()[0] == PLAYER_X
