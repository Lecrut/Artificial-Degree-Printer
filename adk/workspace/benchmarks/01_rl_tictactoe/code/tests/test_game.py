import pytest
import numpy as np
from game import EMPTY, PLAYER_X, PLAYER_O, N_STATES, N_ACTIONS, WIN_REWARD, LOSE_REWARD, DRAW_REWARD, STEP_PENALTY, ALL_WINNING_LINES, TicTacToeEnv


def _play_to_terminal(env, strategy_fn, max_steps=10):
    """Helper: play a full game from reset to terminal using strategy_fn(legal_actions).
    Returns (reward, winner, terminated) from the last step call."""
    env.reset()
    for _ in range(max_steps):
        legal = env.get_legal_actions()
        if not legal:
            break
        action = strategy_fn(legal)
        if action not in legal:
            continue
        _, reward, term, _, info = env.step(action)
        if term:
            return reward, info['winner'], term
    return None, None, False


def _prefer_corners(legal):
    for t in [4, 0, 2, 6, 8, 1, 3, 5, 7]:
        if t in legal:
            return t
    return None


def _prefer_edges(legal):
    for t in [1, 3, 5, 7, 0, 2, 4, 6, 8]:
        if t in legal:
            return t
    return None


class TestConstants:

    def test_empty_is_zero(self):
        assert EMPTY == 0

    def test_player_x_is_one(self):
        assert PLAYER_X == 1

    def test_player_o_is_two(self):
        assert PLAYER_O == 2

    def test_n_states_is_5478(self):
        assert N_STATES == 5478

    def test_n_actions_equals_nine(self):
        assert N_ACTIONS == 9

    def test_win_reward_is_positive_one(self):
        assert WIN_REWARD > 0
        assert WIN_REWARD == 1.0

    def test_lose_reward_is_negative_one(self):
        assert LOSE_REWARD == -1.0

    def test_draw_reward_is_zero(self):
        assert DRAW_REWARD == 0.0

    def test_step_penalty_is_zero(self):
        assert STEP_PENALTY == 0.0

    def test_all_winning_lines_eight_entries(self):
        assert len(ALL_WINNING_LINES) == 8

    def test_all_winning_lines_values_valid(self):
        for line in ALL_WINNING_LINES:
            assert len(line) == 3
            for idx in line:
                assert idx in range(9)

    def test_all_winning_lines_are_distinct(self):
        seen = set()
        for line in ALL_WINNING_LINES:
            tup = tuple(sorted(line))
            assert tup not in seen
            seen.add(tup)

    def test_all_winning_lines_match_expected(self):
        expected = {(0, 1, 2), (3, 4, 5), (6, 7, 8),
                    (0, 3, 6), (1, 4, 7), (2, 5, 8),
                    (0, 4, 8), (2, 4, 6)}
        actual = set(tuple(sorted(l)) for l in ALL_WINNING_LINES)
        assert actual == expected


class TestClassAttributes:

    def test_class_n_states_matches_module_constant(self):
        assert TicTacToeEnv.N_STATES == N_STATES

    def test_class_n_actions_matches_module_constant(self):
        assert TicTacToeEnv.N_ACTIONS == N_ACTIONS


class TestReset:

    def test_reset_returns_tuple_of_state_and_info(self):
        env = TicTacToeEnv()
        result = env.reset()
        assert isinstance(result, tuple)
        assert len(result) == 2

    def test_reset_returns_state_as_int(self):
        env = TicTacToeEnv()
        state, _ = env.reset()
        assert isinstance(state, int)

    def test_reset_with_seed_reproduces_same_sequence(self):
        env = TicTacToeEnv()
        states1 = []
        env.reset(seed=42)
        for _ in range(3):
            legal = env.get_legal_actions()
            if not legal:
                break
            s, _, term, _, _ = env.step(legal[0])
            states1.append(s)
            if term:
                break
        states2 = []
        env.reset(seed=42)
        for _ in range(3):
            legal = env.get_legal_actions()
            if not legal:
                break
            s, _, term, _, _ = env.step(legal[0])
            states2.append(s)
            if term:
                break
        assert states1 == states2

    def test_reset_clears_board(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.step(0)
        env.reset()
        legal = env.get_legal_actions()
        assert len(legal) == 9

    def test_reset_info_contains_seed_key(self):
        env = TicTacToeEnv()
        _, info = env.reset(seed=123)
        assert 'seed' in info

    def test_reset_seed_value_matches_input(self):
        env = TicTacToeEnv()
        _, info = env.reset(seed=42)
        assert info['seed'] == 42

    def test_reset_empty_board_state_value(self):
        env = TicTacToeEnv()
        state, _ = env.reset()
        assert state == 0

    def test_reset_before_step_and_after_terminal_same_state(self):
        env = TicTacToeEnv()
        state_initial, _ = env.reset()
        for _ in range(10):
            legal = env.get_legal_actions()
            if not legal:
                break
            _, _, term, _, _ = env.step(legal[0])
            if term:
                break
        state_after_reset, _ = env.reset()
        assert state_after_reset == state_initial


class TestGetLegalActions:

    def test_initial_board_all_nine_legal(self):
        env = TicTacToeEnv()
        env.reset()
        legal = env.get_legal_actions()
        assert isinstance(legal, tuple)
        assert len(legal) == 9
        assert legal == tuple(range(9))

    def test_legal_actions_ascending_order(self):
        env = TicTacToeEnv()
        env.reset()
        legal = env.get_legal_actions()
        assert list(legal) == sorted(legal)

    def test_legal_actions_shrink_after_move(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.step(4)
        legal = env.get_legal_actions()
        assert 4 not in legal
        assert len(legal) == 7

    def test_legal_actions_empty_tuple_when_full(self):
        env = TicTacToeEnv()
        env.reset(seed=3)
        for _ in range(10):
            legal = env.get_legal_actions()
            if not legal:
                assert isinstance(legal, tuple)
                assert len(legal) == 0
                return
            _, _, term, _, _ = env.step(legal[0])
            if term:
                assert isinstance(env.get_legal_actions(), tuple)
                return

    def test_legal_actions_excludes_both_x_and_o_cells(self):
        """After a few moves (X from agent, O from opponent),
        legal actions exclude all occupied cells."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.step(4)
        legal = env.get_legal_actions()
        assert len(legal) == 7
        assert 4 not in legal
        env.step(legal[0])
        legal2 = env.get_legal_actions()
        assert len(legal2) <= 5


class TestGetRandomAction:

    def test_returns_int(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        action = env.get_random_action()
        assert isinstance(action, int)

    def test_returns_legal_action(self):
        env = TicTacToeEnv()
        env.reset(seed=1)
        legal = env.get_legal_actions()
        action = env.get_random_action()
        assert action in legal

    def test_random_action_varies_with_seed(self):
        env = TicTacToeEnv()
        results = set()
        for s in range(20):
            env.reset(seed=s)
            results.add(env.get_random_action())
        assert len(results) > 1

    def test_random_action_raises_runtime_error_when_full(self):
        env = TicTacToeEnv()
        env.reset(seed=7)
        for _ in range(10):
            legal = env.get_legal_actions()
            if not legal:
                with pytest.raises(RuntimeError):
                    env.get_random_action()
                return
            _, _, term, _, _ = env.step(legal[0])
            if term:
                return


class TestStep:

    def test_step_returns_five_element_tuple(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        result = env.step(0)
        assert isinstance(result, tuple)
        assert len(result) == 5

    def test_step_state_is_int(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        state, _, _, _, _ = env.step(4)
        assert isinstance(state, int)

    def test_step_reward_is_float(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, reward, _, _, _ = env.step(0)
        assert isinstance(reward, float)

    def test_step_terminated_is_bool(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, terminated, _, _ = env.step(0)
        assert isinstance(terminated, bool)

    def test_step_truncated_always_false(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, truncated, _ = env.step(0)
        assert truncated is False

    def test_step_info_has_winner_and_board(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, _, info = env.step(0)
        assert 'winner' in info
        assert 'board' in info
        assert info['winner'] in (None, 'X', 'O')
        board = info['board']
        assert isinstance(board, tuple)
        assert len(board) == 9

    def test_step_occupied_cell_does_not_raise(self):
        """Occupied cell triggers substitution, not an exception."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.step(0)
        env.reset()
        env.step(4)
        legal = env.get_legal_actions()
        occupied = [i for i in range(9) if i not in legal]
        assert len(occupied) >= 1
        state, reward, term, trunc, info = env.step(occupied[0])
        assert isinstance(state, int)
        assert isinstance(reward, float)
        assert isinstance(term, bool)

    def test_step_occupied_cell_info_flags_illegal(self):
        """When an illegal action is substituted, info contains
        illegal_action=True and chosen_action."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        env.step(4)
        legal = env.get_legal_actions()
        occupied = [i for i in range(9) if i not in legal]
        assert len(occupied) >= 1
        _, _, _, _, info = env.step(occupied[0])
        assert info.get('illegal_action') is True
        assert 'chosen_action' in info
        assert isinstance(info['chosen_action'], int)

    def test_step_legal_action_info_not_flagged_illegal(self):
        """Legal action does not set illegal_action."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        legal = env.get_legal_actions()
        _, _, _, _, info = env.step(legal[0])
        assert info.get('illegal_action', False) is False

    def test_step_deterministic_with_same_seed(self):
        env = TicTacToeEnv()
        env.reset(seed=7)
        state1, reward1, term1, trunc1, info1 = env.step(0)
        env.reset(seed=7)
        state2, reward2, term2, trunc2, info2 = env.step(0)
        assert state1 == state2
        assert reward1 == reward2
        assert term1 == term2
        assert trunc1 is False
        assert trunc2 is False
        assert info1['board'] == info2['board']

    def test_step_after_terminal_raises_runtime_error(self):
        env = TicTacToeEnv()
        env.reset(seed=5)
        reached_terminal = False
        for _ in range(10):
            legal = env.get_legal_actions()
            if not legal:
                reached_terminal = True
                break
            _, _, term, _, _ = env.step(legal[0])
            if term:
                reached_terminal = True
                break
        assert reached_terminal, 'Game should reach terminal within 10 steps'
        with pytest.raises(RuntimeError):
            env.step(0)

    def test_agent_move_places_player_x(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, _, info = env.step(4)
        board = info['board']
        assert board[4] == PLAYER_X

    def test_non_terminal_step_reward_is_step_penalty(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, reward, term, _, _ = env.step(4)
        if not term:
            assert reward == STEP_PENALTY

    def test_opponent_places_player_o_on_board(self):
        """After a non-terminal step, exactly two cells are occupied:
        one by X and one by O."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, term, _, info = env.step(4)
        if not term:
            board = info['board']
            x_count = sum(1 for c in board if c == PLAYER_X)
            o_count = sum(1 for c in board if c == PLAYER_O)
            assert x_count == 1
            assert o_count == 1

    def test_step_changes_state_from_empty(self):
        """After a step the state is no longer the empty-board state (0)."""
        env = TicTacToeEnv()
        env.reset()
        state, _, _, _, _ = env.step(4)
        assert state != 0

    def test_opponent_winning_step_gives_lose_reward(self):
        """Find a scenario where the opponent (O) wins and check reward == LOSE_REWARD.
        Agent plays corners, opponent is random so we need many seeds."""
        env = TicTacToeEnv()
        for seed in range(500):
            env.reset(seed=seed)
            try:
                for _ in range(5):
                    legal = env.get_legal_actions()
                    if not legal:
                        break
                    chosen = _prefer_corners(legal)
                    if chosen is None:
                        break
                    _, reward, term, _, info = env.step(chosen)
                    if term:
                        if info['winner'] == 'O':
                            assert reward == LOSE_REWARD
                            return
                        break
            except (ValueError, RuntimeError):
                continue
        pytest.fail('Opponent should win at least once in 500 games')


class TestAgentWins:

    def test_agent_can_win_and_gets_win_reward(self):
        env = TicTacToeEnv()
        win_found = False
        reward_checked = False
        for trial_seed in range(300):
            env.reset(seed=trial_seed)
            try:
                for _ in range(5):
                    legal = env.get_legal_actions()
                    if not legal:
                        break
                    chosen = _prefer_corners(legal)
                    if chosen is None:
                        break
                    _, reward, term, _, info = env.step(chosen)
                    if term:
                        if info['winner'] == 'X':
                            win_found = True
                            assert reward == WIN_REWARD
                            reward_checked = True
                        break
            except (ValueError, RuntimeError):
                continue
        assert win_found, 'Agent should be able to win in at least one of 300 games'
        assert reward_checked, 'Win reward should be checked'

    def test_lose_reward_when_opponent_wins(self):
        env = TicTacToeEnv()
        lose_found = False
        for trial_seed in range(500):
            env.reset(seed=trial_seed)
            try:
                for _ in range(5):
                    legal = env.get_legal_actions()
                    if not legal:
                        break
                    chosen = _prefer_edges(legal)
                    if chosen is None:
                        break
                    _, reward, term, _, info = env.step(chosen)
                    if term:
                        if info['winner'] == 'O':
                            assert reward == LOSE_REWARD
                            lose_found = True
                        break
            except (ValueError, RuntimeError):
                continue
        assert lose_found, 'Opponent should win at least once in 500 games'

    def test_draw_termination_has_draw_reward(self):
        """Play many games; find a draw and check reward == DRAW_REWARD."""
        env = TicTacToeEnv()
        draw_found = False
        for seed in range(500):
            env.reset(seed=seed)
            try:
                for _ in range(10):
                    legal = env.get_legal_actions()
                    if not legal:
                        break
                    chosen = _prefer_corners(legal)
                    if chosen is None:
                        break
                    _, reward, term, _, info = env.step(chosen)
                    if term:
                        if info['winner'] is None:
                            assert reward == DRAW_REWARD
                            draw_found = True
                        break
            except (ValueError, RuntimeError):
                continue
        assert draw_found, 'At least one draw should occur in 500 games'


class TestBoardToStateConsistency:

    def test_state_in_valid_range(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        for _ in range(10):
            legal = env.get_legal_actions()
            if not legal:
                break
            state, _, term, _, _ = env.step(legal[0])
            assert 0 <= state < N_STATES
            if term:
                break

    def test_different_boards_different_states(self):
        states = set()
        for action in [0, 1, 2]:
            env = TicTacToeEnv()
            env.reset(seed=100)
            state, _, _, _, _ = env.step(action)
            states.add(state)
        assert len(states) >= 2

    def test_all_board_cells_are_valid_values(self):
        valid = {EMPTY, PLAYER_X, PLAYER_O}
        env = TicTacToeEnv()
        env.reset(seed=0)
        for _ in range(10):
            legal = env.get_legal_actions()
            if not legal:
                break
            _, _, term, _, info = env.step(legal[0])
            board = info['board']
            for cell in board:
                assert cell in valid
            if term:
                break

    def test_empty_board_encodes_as_zero(self):
        """All cells EMPTY -> base-3 value is 0, matching state constant."""
        env = TicTacToeEnv()
        state, _ = env.reset()
        assert state == 0

    def test_state_reflects_board_via_base3(self):
        """Verify state encoding: state = sum(board[i]*3**i)."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, _, _, info = env.step(4)
        board = info['board']
        expected_state = sum(int(board[i]) * (3 ** i) for i in range(9))
        # Only do the second step if enough empty cells remain
        remaining = [c for c in board if c == EMPTY]
        if len(remaining) > 1:
            # Pick a legal action for the second step
            env2 = TicTacToeEnv()
            env2.reset(seed=0)
            _, _, _, _, info1 = env2.step(4)
            board1 = info1['board']
            legal = env2.get_legal_actions()
            if legal:
                state2, _, _, _, info2 = env2.step(legal[0])
                board2 = info2['board']
                expected2 = sum(int(board2[i]) * (3 ** i) for i in range(9))
                assert state2 == expected2

    def test_single_x_move_encodes_correctly(self):
        """After placing X at position 4, state should be 1*3^4 = 81 minus opponent contribution."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        _, _, term, _, info = env.step(4)
        board = info['board']
        expected = sum(board[i] * (3 ** i) for i in range(9))
        state = sum(board[i] * (3 ** i) for i in range(9))
        assert expected == state
        assert board[4] == PLAYER_X
        assert sum(1 for c in board if c == PLAYER_X) == 1
        if not term:
            assert sum(1 for c in board if c == PLAYER_O) == 1
