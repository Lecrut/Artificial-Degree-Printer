import pytest
from environment import TicTacToeEnv
from config import REWARD_WIN, REWARD_LOSE, REWARD_DRAW, REWARD_STEP
from game import get_valid_moves, check_winner

def test_reset_returns_empty_board():
    """Reset should return a list of 9 zeros."""
    env = TicTacToeEnv()
    state = env.reset(seed=42)
    assert isinstance(state, list)
    assert len(state) == 9
    assert all((x == 0 for x in state))
    assert all((x == 0 for x in env.board))

def test_reset_sets_current_player():
    """Reset should set current player to X (1)."""
    env = TicTacToeEnv()
    env.reset(seed=42)
    assert env.current_player == 1

def test_reset_isolation():
    """Modifying the returned state should not affect internal board."""
    env = TicTacToeEnv()
    state = env.reset(seed=42)
    state[0] = 1
    assert env.board[0] == 0

def test_step_win_for_agent():
    """Test that the environment returns REWARD_WIN and terminated=True when agent (X) wins."""
    env = TicTacToeEnv()
    env.reset(seed=42)
    env.step(0)
    env.step(1)
    state, reward, term, info = env.step(2)
    assert term is True
    assert reward == REWARD_WIN

def test_step_invalid_action():
    """Invalid action (occupied or terminal) should result in REWARD_LOSE and terminated=True."""
    env = TicTacToeEnv()
    env.reset(seed=42)
    env.step(0)
    env.step(1)
    state, r, term, info = env.step(2)
    assert term is True
    state_after, r_after, term_after, info_after = env.step(3)
    assert r_after == REWARD_LOSE
    assert term_after is True

def test_step_draw() -> None:
    """Test that the environment returns REWARD_DRAW and terminated=True for a draw."""
    env = TicTacToeEnv()
    env.reset(seed=42)
    # Board: X at 0, 1, 3, 6; O at 2, 4, 5, 7. Only index 8 is empty.
    # X moves at 8. The board becomes full with no winner -> Draw.
    env.board = [1, 1, 2, 1, 2, 2, 1, 2, 0]
    env.current_player = 1
    state, reward, term, info = env.step(8)
    assert term is True
    assert reward == REWARD_DRAW
    assert info['valid_moves'] == []
