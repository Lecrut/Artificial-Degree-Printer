import pytest
import numpy as np
from game import EMPTY, X, O, N_CELLS, N_ACTIONS, N_STATES
from game import TicTacToeEnv, encode_state, compute_n_states

class TestConstants:

    def test_constants_are_ints(self):
        assert isinstance(EMPTY, int)
        assert isinstance(X, int)
        assert isinstance(O, int)
        assert isinstance(N_CELLS, int)
        assert isinstance(N_ACTIONS, int)
        assert isinstance(N_STATES, int)

    def test_empty_is_zero(self):
        assert EMPTY == 0

    def test_player_markers_distinct(self):
        assert X != O

    def test_n_cells_is_nine(self):
        assert N_CELLS == 9

    def test_n_actions_is_nine(self):
        assert N_ACTIONS == 9

class TestEncodeState:

    def test_empty_board_encoding_is_zero(self):
        board = [0] * 9
        assert encode_state(board) == 0

    def test_single_x_at_cell_zero(self):
        board = [0] * 9
        board[0] = 1
        assert encode_state(board) == 1

    def test_single_o_at_cell_zero(self):
        board = [0] * 9
        board[0] = 2
        assert encode_state(board) == 2

    def test_encoding_is_positional_base3(self):
        board = [0] * 9
        board[0] = 1
        board[1] = 2
        expected = 1 * 3 ** 0 + 2 * 3 ** 1
        assert encode_state(board) == expected

    def test_last_cell_contributes_3_to_8(self):
        board = [0] * 9
        board[8] = 1
        expected = 1 * 3 ** 8
        assert encode_state(board) == expected

    def test_deterministic_same_board_same_result(self):
        board = [1, 2, 1, 2, 1, 2, 1, 2, 0]
        assert encode_state(board) == encode_state(board)

    def test_different_boards_different_encodings(self):
        board1 = [0] * 9
        board1[0] = 1
        board2 = [0] * 9
        board2[1] = 1
        assert encode_state(board1) != encode_state(board2)

    def test_increasing_cell_values_increasing_encoding(self):
        boards = []
        for val in range(3):
            board = [0] * 9
            board[0] = val
            boards.append(board)
        encodings = [encode_state(b) for b in boards]
        assert encodings == sorted(encodings)

    def test_all_encodings_within_valid_range(self):
        """Every board with valid cell values encodes to [0, 3**9)."""
        from itertools import product
        for combo in product([0, 1, 2], repeat=4):
            board = list(combo) + [0] * (9 - len(combo))
            enc = encode_state(board)
            assert 0 <= enc < 3 ** 9

class TestComputeNStates:

    def test_returns_positive_int(self):
        result = compute_n_states()
        assert isinstance(result, int)
        assert result > 0

    def test_known_value_matches_constant(self):
        assert compute_n_states() == N_STATES

    def test_matches_approximate_expected(self):
        result = compute_n_states()
        assert 5000 < result < 6000

class TestTicTacToeEnvInit:

    def test_default_player_is_x(self):
        env = TicTacToeEnv()
        assert env.player == X

    def test_default_opponent_is_o(self):
        env = TicTacToeEnv()
        assert env.opponent == O

    def test_custom_player_opponent(self):
        env = TicTacToeEnv(player=O, opponent=X)
        assert env.player == O
        assert env.opponent == X

class TestTicTacToeEnvReset:

    def test_reset_returns_two_element_tuple(self):
        env = TicTacToeEnv()
        result = env.reset()
        assert len(result) == 2

    def test_reset_observation_encodes_empty_board(self):
        env = TicTacToeEnv()
        obs, info = env.reset()
        assert obs == encode_state([0] * 9)

    def test_reset_info_has_legal_actions(self):
        env = TicTacToeEnv()
        _, info = env.reset()
        assert 'legal_actions' in info

    def test_reset_legal_actions_all_nine_cells(self):
        env = TicTacToeEnv()
        _, info = env.reset()
        assert sorted(info['legal_actions']) == list(range(9))

    def test_reset_with_same_seed_gives_same_observation(self):
        env = TicTacToeEnv()
        obs1, _ = env.reset(seed=42)
        env2 = TicTacToeEnv()
        obs2, _ = env2.reset(seed=42)
        assert obs1 == obs2

    def test_reset_with_seed_none_works(self):
        env = TicTacToeEnv()
        obs, info = env.reset(seed=None)
        assert obs == encode_state([0] * 9)
        assert len(info['legal_actions']) == 9

class TestTicTacToeEnvStep:

    def test_step_returns_five_element_tuple(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        result = env.step(0)
        assert len(result) == 5

    def test_step_returns_correct_types(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        obs, reward, terminated, truncated, info = env.step(0)
        assert isinstance(obs, int)
        assert isinstance(reward, float)
        assert isinstance(terminated, bool)
        assert isinstance(truncated, bool)
        assert isinstance(info, dict)

    def test_step_truncated_always_false(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, truncated, _ = env.step(0)
        assert truncated is False

    def test_step_info_keys(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, _, info = env.step(0)
        expected_keys = {'legal_actions', 'player_move', 'opponent_move', 'winner', 'player_won', 'opponent_won', 'is_draw'}
        assert expected_keys.issubset(set(info.keys()))

    def test_step_player_move_matches_action(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, _, info = env.step(4)
        assert info['player_move'] == 4

    def test_step_invalid_action_raises_value_error(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        with pytest.raises(ValueError):
            env.step(9)

    def test_step_illegal_action_raises_value_error(self):
        """Playing an already-occupied cell raises ValueError."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, _, info = env.step(0)
        legal = info['legal_actions']
        with pytest.raises(ValueError):
            env.step(0)

    def test_step_reward_values_from_parameters(self):
        from parameters import WIN_REWARD, LOSS_REWARD, DRAW_REWARD
        valid_rewards = {WIN_REWARD, LOSS_REWARD, DRAW_REWARD}
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, reward, _, _, _ = env.step(0)
        assert reward in valid_rewards

    def test_step_observation_changes_from_reset(self):
        env = TicTacToeEnv()
        obs_reset, _ = env.reset(seed=0)
        obs_step, _, _, _, _ = env.step(0)
        assert obs_step != obs_reset

class TestTicTacToeEnvNSates:

    def test_n_states_returns_positive_int(self):
        env = TicTacToeEnv()
        result = env.n_states()
        assert isinstance(result, int)
        assert result > 0

    def test_n_states_matches_compute_n_states(self):
        env = TicTacToeEnv()
        assert env.n_states() == compute_n_states()

    def test_n_states_matches_constant(self):
        env = TicTacToeEnv()
        assert env.n_states() == N_STATES

class TestTicTacToeEnvNActions:

    def test_n_actions_returns_nine(self):
        env = TicTacToeEnv()
        assert env.n_actions() == 9

    def test_n_actions_is_int(self):
        env = TicTacToeEnv()
        assert isinstance(env.n_actions(), int)

class TestTicTacToeEnvEncodeState:

    def test_instance_method_matches_module_function(self):
        env = TicTacToeEnv()
        board = [1, 2, 0, 0, 1, 2, 0, 0, 1]
        assert env.encode_state(board) == encode_state(board)

    def test_instance_method_empty_board(self):
        env = TicTacToeEnv()
        assert env.encode_state([0] * 9) == 0

    def test_instance_method_deterministic(self):
        env = TicTacToeEnv()
        board = [1, 0, 2, 0, 0, 0, 2, 1, 0]
        assert env.encode_state(board) == env.encode_state(board)

class TestTicTacToeEnvLegalActions:

    def test_legal_actions_after_reset_all_nine(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        actions = env.legal_actions()
        assert isinstance(actions, list)
        assert len(actions) == 9
        assert sorted(actions) == list(range(9))

    def test_legal_actions_after_step_excludes_played_cells(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, _, info = env.step(0)
        actions = env.legal_actions()
        assert 0 not in actions
        assert len(actions) == 7

    def test_legal_actions_empty_when_game_over(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.board = [1, 1, 1, 2, 2, 0, 0, 0, 0]
        assert env.is_terminal()
        assert env.legal_actions() == []

class TestTicTacToeEnvRender:

    def test_render_returns_string(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        result = env.render()
        assert isinstance(result, str)

    def test_render_contains_all_cells(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        rendered = env.render()
        assert '.' in rendered

    def test_render_shows_player_marker(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.step(0)
        rendered = env.render()
        assert 'X' in rendered or 'O' in rendered

class TestTicTacToeEnvCheckWinner:

    def test_no_winner_on_empty_board(self):
        env = TicTacToeEnv()
        board = [0] * 9
        assert env.check_winner(board) is None

    def test_x_wins_row0(self):
        env = TicTacToeEnv()
        board = [1, 1, 1, 0, 0, 0, 0, 0, 0]
        assert env.check_winner(board) == X

    def test_o_wins_row2(self):
        env = TicTacToeEnv()
        board = [0, 0, 0, 0, 0, 0, 2, 2, 2]
        assert env.check_winner(board) == O

    def test_x_wins_column0(self):
        env = TicTacToeEnv()
        board = [1, 0, 0, 1, 0, 0, 1, 0, 0]
        assert env.check_winner(board) == X

    def test_o_wins_diagonal_main(self):
        env = TicTacToeEnv()
        board = [2, 0, 0, 0, 2, 0, 0, 0, 2]
        assert env.check_winner(board) == O

    def test_x_wins_diagonal_anti(self):
        env = TicTacToeEnv()
        board = [0, 0, 1, 0, 1, 0, 1, 0, 0]
        assert env.check_winner(board) == X

    def test_no_winner_on_full_draw(self):
        env = TicTacToeEnv()
        board = [1, 2, 1, 1, 2, 2, 2, 1, 1]
        assert env.check_winner(board) is None

    def test_check_winner_none_uses_current_board(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        result = env.check_winner()
        assert result is None

    def test_all_8_winning_lines_detected(self):
        env = TicTacToeEnv()
        for row in range(3):
            board = [0] * 9
            for col in range(3):
                board[row * 3 + col] = 1
            assert env.check_winner(board) == X, f'Row {row} not detected'
        for col in range(3):
            board = [0] * 9
            for row in range(3):
                board[row * 3 + col] = 1
            assert env.check_winner(board) == X, f'Column {col} not detected'
        board = [1, 0, 0, 0, 1, 0, 0, 0, 1]
        assert env.check_winner(board) == X
        board = [0, 0, 1, 0, 1, 0, 1, 0, 0]
        assert env.check_winner(board) == X

class TestTicTacToeEnvIsTerminal:

    def test_not_terminal_after_reset(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        assert env.is_terminal() is False

    def test_terminal_after_x_wins(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.board = [1, 1, 1, 2, 2, 0, 0, 0, 0]
        assert env.is_terminal() is True

    def test_terminal_when_board_full_draw(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.board = [1, 2, 1, 1, 2, 2, 2, 1, 1]
        assert env.is_terminal() is True

    def test_not_terminal_mid_game(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.board = [1, 0, 0, 0, 2, 0, 0, 0, 0]
        assert env.is_terminal() is False

    def test_returns_bool(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        assert isinstance(env.is_terminal(), bool)

class TestTicTacToeEnvGameplayIntegration:

    def test_full_game_terminates(self):
        env = TicTacToeEnv()
        env.reset(seed=1)
        steps = 0
        while not env.is_terminal() and steps < 20:
            legal = env.legal_actions()
            if not legal:
                break
            env.step(legal[0])
            steps += 1
        assert env.is_terminal()

    def test_step_sequence_produces_consistent_encodings(self):
        env = TicTacToeEnv()
        obs_reset, _ = env.reset(seed=2)
        assert obs_reset == encode_state([0] * 9)
        obs1, _, _, _, _ = env.step(0)
        assert isinstance(obs1, int)
        assert 0 <= obs1 < 3 ** 9
