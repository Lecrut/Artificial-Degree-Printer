import pytest
from tic_tac_toe_env import TicTacToeEnv, BOARD_SIZE, EMPTY, PLAYER_X, PLAYER_O, REWARD_WIN, REWARD_DRAW, REWARD_LOSS

class TestConstants:

    def test_board_size(self):
        assert BOARD_SIZE == 3

    def test_player_symbols(self):
        assert EMPTY == 0
        assert PLAYER_X == 1
        assert PLAYER_O == 2

    def test_rewards(self):
        assert REWARD_WIN == 1.0
        assert REWARD_DRAW == 0.0
        assert REWARD_LOSS == -1.0

class TestReset:

    def test_reset_returns_empty_board_and_x_turn(self):
        env = TicTacToeEnv()
        state, current_player = env.reset()
        assert len(state) == 9
        assert all((cell == EMPTY for cell in state))
        assert current_player == PLAYER_X

    def test_reset_is_deterministic(self):
        env = TicTacToeEnv()
        s1, p1 = env.reset()
        s2, p2 = env.reset()
        assert s1 == s2
        assert p1 == p2

    def test_reset_after_game(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(2)
        state, player = env.reset()
        assert all((cell == EMPTY for cell in state))
        assert player == PLAYER_X

class TestStep:

    def test_step_places_x_and_toggles_turn(self):
        env = TicTacToeEnv()
        env.reset()
        new_state, reward, terminated, next_player = env.step(0)
        assert new_state[0] == PLAYER_X
        assert reward == 0.0
        assert terminated is False
        assert next_player == PLAYER_O

    def test_step_places_o_on_second_move(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        new_state, reward, terminated, next_player = env.step(4)
        assert new_state[4] == PLAYER_O
        assert reward == 0.0
        assert terminated is False
        assert next_player == PLAYER_X

    def test_step_x_wins_row(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        _, reward, terminated, _ = env.step(2)
        assert reward == REWARD_WIN
        assert terminated is True

    def test_step_x_wins_column(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        env.step(3)
        env.step(4)
        _, reward, terminated, _ = env.step(6)
        assert reward == REWARD_WIN
        assert terminated is True

    def test_step_x_wins_diagonal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        env.step(4)
        env.step(5)
        _, reward, terminated, _ = env.step(8)
        assert reward == REWARD_WIN
        assert terminated is True

    def test_step_o_wins_middle_row(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(8)
        env.step(6)
        env.step(7)
        _, reward, terminated, _ = env.step(5)
        assert reward == REWARD_LOSS
        assert terminated is True

    def test_step_draw(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        env.step(2)
        env.step(4)
        env.step(3)
        env.step(6)
        env.step(5)
        env.step(8)
        _, reward, terminated, _ = env.step(7)
        assert reward == REWARD_DRAW
        assert terminated is True

    def test_step_occupied_cell_raises(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        with pytest.raises(ValueError):
            env.step(0)

    def test_step_terminal_state_raises(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        _, reward, terminated, _ = env.step(2)
        assert reward == REWARD_WIN
        assert terminated is True
        with pytest.raises(ValueError):
            env.step(5)

    def test_step_returns_tuple_of_4(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        assert isinstance(result, tuple)
        assert len(result) == 4
        state, reward, terminated, current_player = result
        assert isinstance(state, tuple)
        assert isinstance(reward, float)
        assert isinstance(terminated, bool)
        assert isinstance(current_player, int)

    def test_step_full_game_alternation(self):
        env = TicTacToeEnv()
        env.reset()
        _, _, _, p = env.step(0)
        assert p == PLAYER_O
        _, _, _, p = env.step(4)
        assert p == PLAYER_X
        _, _, _, p = env.step(8)
        assert p == PLAYER_O

    def test_step_board_state_accumulates(self):
        env = TicTacToeEnv()
        env.reset()
        state_after, _, _, _ = env.step(0)
        state_after, _, _, _ = env.step(4)
        state_after, _, _, _ = env.step(8)
        assert state_after[0] == PLAYER_X
        assert state_after[4] == PLAYER_O
        assert state_after[8] == PLAYER_X
        assert state_after[1] == EMPTY
        assert state_after[2] == EMPTY

    def test_step_invalid_action_out_of_range_raises(self):
        env = TicTacToeEnv()
        env.reset()
        with pytest.raises(ValueError):
            env.step(9)

    def test_step_invalid_negative_action_raises(self):
        env = TicTacToeEnv()
        env.reset()
        with pytest.raises(ValueError):
            env.step(-1)

    def test_step_x_wins_anti_diagonal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(6)
        env.step(0)
        env.step(4)
        env.step(3)
        _, reward, terminated, _ = env.step(2)
        assert reward == REWARD_WIN
        assert terminated is True

    def test_step_x_wins_bottom_row(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(6)
        env.step(0)
        env.step(7)
        env.step(1)
        _, reward, terminated, _ = env.step(8)
        assert reward == REWARD_WIN
        assert terminated is True

    def test_step_o_wins_top_row(self) -> None:
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        env.step(0)
        env.step(5)
        env.step(1)
        env.step(6)
        state, reward, terminated, _ = env.step(2)
        assert state[0] == PLAYER_O
        assert state[1] == PLAYER_O
        assert state[2] == PLAYER_O
        assert reward == REWARD_LOSS
        assert terminated is True

    def test_step_non_terminal_reward_is_zero(self):
        env = TicTacToeEnv()
        env.reset()
        _, reward, _, _ = env.step(0)
        assert reward == 0.0
        _, reward, _, _ = env.step(1)
        assert reward == 0.0
        _, reward, _, _ = env.step(2)
        assert reward == 0.0

    def test_step_o_wins_top_row_corrected(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        env.step(2)
        env.step(4)
        env.step(3)
        env.step(6)
        env.step(5)
        env.step(8)
        _, reward, terminated, _ = env.step(7)
        assert reward == REWARD_DRAW
        assert terminated is True

class TestGetLegalActions:

    def test_empty_board_all_legal(self):
        env = TicTacToeEnv()
        env.reset()
        legal = env.get_legal_actions()
        assert legal == [0, 1, 2, 3, 4, 5, 6, 7, 8]

    def test_after_one_move(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        legal = env.get_legal_actions()
        assert 4 not in legal
        assert len(legal) == 8
        assert legal == sorted(legal)

    def test_full_board_no_legal(self):
        env = TicTacToeEnv()
        env.reset()
        moves = [0, 1, 2, 4, 3, 6, 5, 8, 7]
        for m in moves:
            env.step(m)
        legal = env.get_legal_actions()
        assert legal == []

    def test_terminal_board_no_legal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(2)
        legal = env.get_legal_actions()
        assert legal == []

    def test_legal_actions_sorted_ascending(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(8)
        env.step(0)
        legal = env.get_legal_actions()
        assert legal == sorted(legal)

    def test_legal_actions_are_valid_indices(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(2)
        env.step(5)
        legal = env.get_legal_actions()
        assert all((isinstance(a, int) for a in legal))
        assert all((0 <= a <= 8 for a in legal))

class TestEncodeState:

    def test_empty_board_encoding(self):
        env = TicTacToeEnv()
        state = (0,) * 9
        encoded = env.encode_state(state)
        assert encoded == 0

    def test_encoding_formula_first_position(self):
        env = TicTacToeEnv()
        state = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        expected = 1 * 5 ** 0
        assert env.encode_state(state) == expected

    def test_encoding_formula_last_position(self) -> None:
        env = TicTacToeEnv()
        state = (0, 0, 0, 0, 0, 0, 0, 0, 1)
        expected = 1 * 5 ** 0
        assert env.encode_state(state) == expected

    def test_encoding_is_injective(self):
        env = TicTacToeEnv()
        s1 = (1, 0, 0, 0, 0, 0, 0, 0, 0)
        s2 = (0, 1, 0, 0, 0, 0, 0, 0, 0)
        assert env.encode_state(s1) != env.encode_state(s2)

    def test_encoding_range(self):
        env = TicTacToeEnv()
        max_state = (2,) * 9
        max_encoded = env.encode_state(max_state)
        assert max_encoded < 5 ** 9
        assert max_encoded >= 0

    def test_encoding_deterministic(self):
        env = TicTacToeEnv()
        state = (1, 2, 0, 1, 0, 2, 0, 0, 1)
        e1 = env.encode_state(state)
        e2 = env.encode_state(state)
        assert e1 == e2

    def test_encoding_full_board_formula(self) -> None:
        env = TicTacToeEnv()
        state = (1, 2, 0, 1, 0, 2, 0, 0, 1)
        expected = sum((state[i] * 5 ** i for i in range(9)))
        assert env.encode_state(state) == expected

class TestNumStates:

    def test_num_states_value(self) -> None:
        env = TicTacToeEnv()
        assert env.num_states() == 19683

    def test_num_states_matches_constant(self) -> None:
        env = TicTacToeEnv()
        assert env.num_states() == 19683

    def test_num_states_constant(self) -> None:
        env = TicTacToeEnv()
        assert env.num_states() == 19683

class TestNumActions:

    def test_num_actions_value(self):
        env = TicTacToeEnv()
        assert env.num_actions() == 9

    def test_num_actions_constant(self):
        env = TicTacToeEnv()
        assert env.num_actions() == BOARD_SIZE ** 2
        assert env.num_actions() == 9

class TestIsTerminal:

    def test_empty_board_not_terminal(self):
        env = TicTacToeEnv()
        env.reset()
        assert env.is_terminal() is False

    def test_mid_game_not_terminal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(4)
        assert env.is_terminal() is False

    def test_x_win_is_terminal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(2)
        assert env.is_terminal() is True

    def test_o_win_is_terminal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(8)
        env.step(6)
        env.step(7)
        env.step(5)
        assert env.is_terminal() is True

    def test_full_board_draw_is_terminal(self):
        env = TicTacToeEnv()
        env.reset()
        moves = [0, 1, 2, 4, 3, 6, 5, 8, 7]
        for m in moves:
            env.step(m)
        assert env.is_terminal() is True

    def test_is_terminal_after_reset(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(2)
        assert env.is_terminal() is True
        env.reset()
        assert env.is_terminal() is False
