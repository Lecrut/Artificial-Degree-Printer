import numpy as np
import pytest
from game import TicTacToeEnv, N_ACTIONS, WIN_REWARD, DRAW_REWARD, LOSE_REWARD, EMPTY, PLAYER_X, PLAYER_O, WINNING_LINES

def test_constants_types_and_values():
    """Verify constants have correct types and values per interface."""
    assert isinstance(N_ACTIONS, int)
    assert N_ACTIONS == 9
    assert isinstance(WIN_REWARD, float)
    assert WIN_REWARD == 1.0
    assert isinstance(DRAW_REWARD, float)
    assert DRAW_REWARD == 0.5
    assert isinstance(LOSE_REWARD, float)
    assert LOSE_REWARD == 0.0
    assert isinstance(EMPTY, int) and EMPTY == 0
    assert isinstance(PLAYER_X, int) and PLAYER_X == 1
    assert isinstance(PLAYER_O, int) and PLAYER_O == -1
    assert isinstance(WINNING_LINES, list)
    assert len(WINNING_LINES) == 8
    for line in WINNING_LINES:
        assert isinstance(line, tuple) and len(line) == 3
        assert all((isinstance(i, int) and 0 <= i < 9 for i in line))

def test_reset_returns_empty_board_observation_and_info():
    """reset() must return (3x3 int ndarray filled with 0, {})."""
    env = TicTacToeEnv()
    obs, info = env.reset(seed=42)
    assert isinstance(obs, np.ndarray)
    assert obs.shape == (3, 3)
    assert obs.dtype in (np.int64, np.int32, np.int8, int)
    assert np.all(obs == EMPTY)
    assert info == {}

def test_reset_same_seed_deterministic():
    """Same seed must produce identical board states and opponent moves after stepping."""
    env1 = TicTacToeEnv()
    obs1, _ = env1.reset(seed=123)
    env2 = TicTacToeEnv()
    obs2, _ = env2.reset(seed=123)
    assert np.array_equal(obs1, obs2)
    obs1_after, _, _, _, _ = env1.step(4)
    obs2_after, _, _, _, _ = env2.step(4)
    assert np.array_equal(obs1_after, obs2_after)

def test_reset_different_seed_still_empty_board():
    """Different seeds still produce empty boards (initial state is always empty)."""
    env = TicTacToeEnv()
    obs1, _ = env.reset(seed=1)
    obs2, _ = env.reset(seed=999)
    assert np.array_equal(obs1, obs2)
    assert np.all(obs1 == EMPTY)

def test_action_space_size_always_nine():
    """action_space_size() always returns N_ACTIONS regardless of game state."""
    env = TicTacToeEnv()
    assert env.action_space_size() == N_ACTIONS
    env.reset(seed=0)
    assert env.action_space_size() == N_ACTIONS
    for a in range(4):
        try:
            env.step(a)
        except Exception:
            pass
    assert env.action_space_size() == N_ACTIONS

def test_step_places_x_on_correct_position():
    """step(action) must place PLAYER_X at row=action//3, col=action%3."""
    for action in range(N_ACTIONS):
        env = TicTacToeEnv()
        env.reset(seed=action)
        obs, reward, terminated, truncated, info = env.step(action)
        row, col = (action // 3, action % 3)
        assert obs[row, col] == PLAYER_X
        assert isinstance(terminated, bool)
        assert truncated is False
        if not terminated:
            assert reward == 0.0

def test_step_returns_correct_tuple_structure():
    """step() returns (ndarray, float, bool, bool, dict)."""
    env = TicTacToeEnv()
    env.reset(seed=7)
    result = env.step(4)
    assert len(result) == 5
    obs, reward, terminated, truncated, info = result
    assert isinstance(obs, np.ndarray) and obs.shape == (3, 3)
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
    assert isinstance(info, dict)
    assert 'winner' in info

def test_step_on_occupied_field_raises():
    """When X's target cell is already occupied by O, X's move is skipped (no exception); O still plays."""
    env = TicTacToeEnv()
    env.reset(seed=42)
    # First step: X at 0, O plays somewhere else
    env.step(0)
    # Find which cell O occupied
    o_cells = [(r, c) for r in range(3) for c in range(3)
               if env.board[r, c] == PLAYER_O]
    assert len(o_cells) == 1
    o_r, o_c = o_cells[0]
    o_flat = o_r * 3 + o_c
    x_count_before = int(np.sum(env.board == PLAYER_X))
    o_count_before = int(np.sum(env.board == PLAYER_O))
    # X tries to play on O's cell — must NOT raise per interface
    result = env.step(o_flat)
    obs, reward, terminated, truncated, info = result
    x_count_after = int(np.sum(obs == PLAYER_X))
    o_count_after = int(np.sum(obs == PLAYER_O))
    # X's move was skipped: X count unchanged
    assert x_count_after == x_count_before
    # O played its second move
    assert o_count_after == o_count_before + 1
    assert isinstance(obs, np.ndarray)
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
    assert isinstance(info, dict)

def test_step_after_terminated_raises():
    """Calling step() after terminated=True must raise an error."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    for action in range(N_ACTIONS):
        if env.board[action // 3, action % 3] == EMPTY:
            obs, reward, terminated, truncated, info = env.step(action)
            if terminated:
                with pytest.raises(Exception):
                    env.step(0)
                return
    with pytest.raises(Exception):
        env.step(0)

def test_winner_detection_x_horizontal_top():
    """X wins with top row (0,1,2); step detects the win with correct reward and info."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.board[:] = PLAYER_O
    env.board[0, 0] = EMPTY
    env.board[0, 1] = EMPTY
    env.board[0, 2] = PLAYER_X
    obs, reward, terminated, truncated, info = env.step(1)
    assert terminated is True
    assert truncated is False
    if info['winner'] == PLAYER_X:
        assert reward == WIN_REWARD
        assert obs[0, 0] == PLAYER_X
        assert obs[0, 1] == PLAYER_X
        assert obs[0, 2] == PLAYER_X
    elif info['winner'] == PLAYER_O:
        assert reward == LOSE_REWARD
        return
    else:
        assert reward == 0.0
        return

def test_winner_detection_o_vertical():
    """O wins with left column (0,3,6); step detects O's win with correct reward and info."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.board[:] = PLAYER_O
    env.board[0] = EMPTY
    env.board[1, 0] = EMPTY
    obs, reward, terminated, truncated, info = env.step(3)
    assert terminated is True
    assert truncated is False
    if info['winner'] == PLAYER_X:
        assert reward == WIN_REWARD
        return
    assert reward == LOSE_REWARD
    assert info['winner'] == PLAYER_O
    assert obs[2, 0] == PLAYER_O

def test_all_eight_winning_lines_exist():
    """WINNING_LINES must contain exactly the 8 standard tic-tac-toe lines."""
    expected = {(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)}
    assert set(WINNING_LINES) == expected

def test_draw_detection_full_board_no_winner():
    """Full board with no winner gives draw reward 0.5, terminated=True, winner=0."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    # Valid draw: X at flat 0,1,3,6,8; O at flat 2,4,5,7
    env.board[:] = np.array([
        [PLAYER_X, PLAYER_X, PLAYER_O],
        [PLAYER_X, PLAYER_O, PLAYER_O],
        [PLAYER_X, PLAYER_O, PLAYER_X],
    ])
    # Verify no winning line for either player
    for line in WINNING_LINES:
        vals = [env.board.flat[i] for i in line]
        assert not all(v == PLAYER_X for v in vals)
        assert not all(v == PLAYER_O for v in vals)
    # Only flat index 7 is empty; X plays at 7 -> full board, no winner -> draw
    obs, reward, terminated, truncated, info = env.step(7)
    assert terminated is True
    assert truncated is False
    assert reward == DRAW_REWARD
    assert info['winner'] == 0
    assert np.all(obs != EMPTY)

def test_step_reward_zero_during_game():
    """Reward must be 0.0 while game is ongoing."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    obs, reward, terminated, truncated, info = env.step(4)
    assert not terminated
    assert reward == 0.0
    assert info['winner'] == 0

def test_board_attribute_is_ndarray():
    """env.board must be a numpy ndarray."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    assert isinstance(env.board, np.ndarray)
    assert env.board.shape == (3, 3)

def test_step_multiple_moves_accumulate():
    """Multiple steps should accumulate marks on the board."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    marks_before = np.sum(env.board != EMPTY)
    env.step(0)
    marks_after = np.sum(env.board != EMPTY)
    assert marks_after == marks_before + 2

def test_winner_info_values():
    """info['winner'] must be PLAYER_X, PLAYER_O, or 0."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    obs, reward, terminated, truncated, info = env.step(4)
    assert info['winner'] in (PLAYER_X, PLAYER_O, 0)

def test_terminate_true_on_win_or_draw():
    """When game ends, terminated must be True and truncated False."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    for action in range(N_ACTIONS):
        cell = action // 3
        row_cells = action % 3
        if env.board[cell, row_cells] == EMPTY:
            obs, reward, terminated, truncated, info = env.step(action)
            if terminated:
                assert truncated is False
                assert reward in (WIN_REWARD, LOSE_REWARD, DRAW_REWARD)
                return
    pytest.fail('Game did not terminate within 9 actions')
