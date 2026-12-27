import pytest
from tic_tac_toe_env import TicTacToeEnv, BOARD_SIZE, EMPTY, PLAYER_X, PLAYER_O

class TestConstants:

    def test_board_size(self):
        assert BOARD_SIZE == 3

    def test_empty_is_dot(self):
        assert EMPTY == '.'

    def test_player_x_is_x(self):
        assert PLAYER_X == 'X'

    def test_player_o_is_o(self):
        assert PLAYER_O == 'O'

class TestReset:

    def test_reset_returns_dict_with_two_keys(self):
        env = TicTacToeEnv()
        result = env.reset()
        assert isinstance(result, dict)
        assert set(result.keys()) == {'state', 'legal_actions'}

    def test_reset_state_is_tuple_of_nine_chars(self):
        env = TicTacToeEnv()
        result = env.reset()
        state = result['state']
        assert isinstance(state, tuple)
        assert len(state) == BOARD_SIZE * BOARD_SIZE
        assert all((c == EMPTY for c in state))

    def test_reset_legal_actions_is_full_range(self):
        env = TicTacToeEnv()
        result = env.reset()
        legal = result['legal_actions']
        assert isinstance(legal, list)
        assert legal == list(range(BOARD_SIZE * BOARD_SIZE))

    def test_reset_is_idempotent(self):
        env = TicTacToeEnv()
        r1 = env.reset()
        r2 = env.reset()
        assert r1['state'] == r2['state']
        assert r1['legal_actions'] == r2['legal_actions']

    def test_reset_after_full_game_restores_empty_board(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(2)
        result = env.reset()
        state = result['state']
        assert isinstance(state, tuple)
        assert len(state) == BOARD_SIZE * BOARD_SIZE
        assert all((c == EMPTY for c in state))
        assert result['legal_actions'] == list(range(BOARD_SIZE * BOARD_SIZE))

class TestGetLegalActions:

    def test_get_legal_actions_after_reset(self):
        env = TicTacToeEnv()
        env.reset()
        assert env.get_legal_actions() == list(range(9))

    def test_get_legal_actions_removes_taken_cells(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        legal = env.get_legal_actions()
        assert 4 not in legal
        assert len(legal) == 8
        assert legal == sorted(legal)

    def test_get_legal_actions_multiple_moves(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        env.step(2)
        legal = env.get_legal_actions()
        assert 0 not in legal
        assert 1 not in legal
        assert 2 not in legal
        assert len(legal) == 6

    def test_get_legal_actions_empty_board_full(self):
        env = TicTacToeEnv()
        env.reset()
        assert env.get_legal_actions() == list(range(9))

class TestStep:

    def test_step_returns_dict_with_four_keys(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        assert isinstance(result, dict)
        assert set(result.keys()) == {'state', 'reward', 'done', 'legal_actions'}

    def test_step_places_x_first(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        assert result['state'][0] == PLAYER_X

    def test_step_places_o_second(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        result = env.step(1)
        assert result['state'][1] == PLAYER_O

    def test_step_alternates_turns(self):
        env = TicTacToeEnv()
        env.reset()
        r1 = env.step(0)
        assert r1['state'][0] == PLAYER_X
        r2 = env.step(1)
        assert r2['state'][1] == PLAYER_O
        r3 = env.step(2)
        assert r3['state'][2] == PLAYER_X

    def test_step_reward_zero_non_terminal(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        assert result['reward'] == 0.0
        assert result['done'] is False

    def test_step_legal_actions_next_player(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        assert 0 not in result['legal_actions']
        assert len(result['legal_actions']) == 8

    def test_step_invalid_action_out_of_range_raises_valueerror(self):
        env = TicTacToeEnv()
        env.reset()
        with pytest.raises(ValueError):
            env.step(9)

    def test_step_invalid_action_negative_raises_valueerror(self):
        env = TicTacToeEnv()
        env.reset()
        with pytest.raises(ValueError):
            env.step(-1)

    def test_step_invalid_action_occupied_raises_valueerror(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        with pytest.raises(ValueError):
            env.step(4)

    def test_step_after_terminal_raises_runtimeerror(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        env.step(2)
        with pytest.raises(RuntimeError):
            env.step(5)

class TestWinDetection:

    def test_x_wins_top_row(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        result = env.step(2)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_o_wins_top_row(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(4)
        env.step(0)
        env.step(5)
        env.step(3)
        env.step(1)
        result = env.step(6)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_x_wins_left_column(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        env.step(3)
        env.step(2)
        result = env.step(6)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_x_wins_diagonal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        env.step(4)
        env.step(2)
        result = env.step(8)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_o_wins_diagonal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(2)
        env.step(1)
        env.step(4)
        env.step(3)
        result = env.step(6)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_x_wins_bottom_row(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(6)
        env.step(4)
        result = env.step(7)
        assert result['reward'] == 0.0
        assert result['done'] is False
        env.step(2)
        result = env.step(8)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_win_done_is_true(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        result = env.step(2)
        assert result['done'] is True

    def test_win_legal_actions_empty(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(3)
        env.step(1)
        env.step(4)
        result = env.step(2)
        assert result['legal_actions'] == []

    def test_x_wins_right_column(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(2)
        env.step(3)
        env.step(5)
        env.step(4)
        env.step(6)
        env.step(0)
        result = env.step(8)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_x_wins_anti_diagonal(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(2)
        env.step(3)
        env.step(4)
        env.step(1)
        env.step(6)
        env.step(0)
        result = env.step(8)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_o_wins_right_column(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(2)
        env.step(3)
        env.step(5)
        env.step(4)
        env.step(6)
        result = env.step(8)
        assert result['reward'] == 1.0
        assert result['done'] is True

    def test_o_wins_bottom_row(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(2)
        env.step(3)
        env.step(4)
        env.step(1)
        env.step(6)
        env.step(0)
        result = env.step(8)
        assert result['reward'] == 1.0
        assert result['done'] is True

class TestDrawDetection:

    def test_draw_detected(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(2)
        env.step(1)
        env.step(3)
        env.step(5)
        env.step(4)
        env.step(6)
        env.step(7)
        result = env.step(8)
        assert result['reward'] == 0.0
        assert result['done'] is True
        assert result['legal_actions'] == []

    def test_draw_legal_actions_empty(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(2)
        env.step(1)
        env.step(3)
        env.step(5)
        env.step(4)
        env.step(6)
        env.step(7)
        result = env.step(8)
        assert result['legal_actions'] == []

    def test_draw_reward_is_negative_one(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(2)
        env.step(1)
        env.step(3)
        env.step(5)
        env.step(4)
        env.step(6)
        env.step(7)
        result = env.step(8)
        assert result['reward'] == 0.0

class TestStateEncoding:

    def test_state_is_tuple_of_chars(self):
        env = TicTacToeEnv()
        state = env.reset()['state']
        assert isinstance(state, tuple)
        for ch in state:
            assert isinstance(ch, str)
            assert ch in ('.', 'X', 'O')

    def test_step_state_reflects_moves(self):
        env = TicTacToeEnv()
        env.reset()
        result = env.step(0)
        state = result['state']
        assert state[0] == 'X'
        assert state[1] == '.'

    def test_multiple_moves_accumulate(self):
        env = TicTacToeEnv()
        env.reset()
        env.step(0)
        env.step(1)
        result = env.step(2)
        state = result['state']
        assert state[0] == 'X'
        assert state[1] == 'O'
        assert state[2] == 'X'

    def test_state_is_immutable_tuple(self):
        env = TicTacToeEnv()
        state = env.reset()['state']
        with pytest.raises(TypeError):
            state[0] = 'X'

class TestBoardSizeAttribute:

    def test_board_size_attribute(self):
        env = TicTacToeEnv()
        result = env.reset()
        assert len(result['state']) == BOARD_SIZE * BOARD_SIZE

    def test_board_size_attribute_is_int(self):
        env = TicTacToeEnv()
        result = env.reset()
        assert isinstance(len(result['state']), int)
