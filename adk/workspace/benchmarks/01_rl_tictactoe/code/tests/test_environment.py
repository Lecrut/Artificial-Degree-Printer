import numpy as np
import pytest
from src.environment import TicTacToeEnv, WIN_REWARD, LOSS_REWARD, DRAW_REWARD, ZERO_REWARD

def test_constants():
    """Verify the reward constants match the documented interface values."""
    assert WIN_REWARD == 1.0
    assert DRAW_REWARD == 0.5
    assert LOSS_REWARD == -1.0
    assert ZERO_REWARD == 0.0

def test_initial_state():
    """Verify the initial state of the environment after instantiation."""
    env = TicTacToeEnv()
    assert env.board == [0] * 9
    assert env.current_player == 1
    assert env.game_over is False
    valid_actions = env.get_valid_actions()
    assert valid_actions == list(range(9))

def test_reset():
    """Verify that reset returns the initial state hash and resets the board."""
    env = TicTacToeEnv()
    env.step(0)
    env.step(1)
    initial_hash = env.reset()
    assert env.board == [0] * 9
    assert env.current_player == 1
    assert env.game_over is False
    assert env.get_valid_actions() == list(range(9))
    initial_hash_2 = env.reset()
    assert initial_hash == initial_hash_2

def test_step_valid_moves():
    """Test basic valid moves and state transitions."""
    env = TicTacToeEnv()
    state_hash, reward, done = env.step(0)
    assert isinstance(state_hash, int)
    assert reward == ZERO_REWARD
    assert done is False
    assert env.board[0] == 1
    assert env.current_player == 2
    assert env.game_over is False
    state_hash, reward, done = env.step(1)
    assert reward == ZERO_REWARD
    assert done is False
    assert env.board[1] == 2
    assert env.current_player == 1

def test_step_invalid_action():
    """Test that stepping with an occupied cell raises ValueError."""
    env = TicTacToeEnv()
    env.step(0)
    with pytest.raises(ValueError):
        env.step(0)

def test_step_after_game_over():
    """Test that stepping after the game is over raises ValueError."""
    env = TicTacToeEnv()
    env.step(0)
    env.step(3)
    env.step(1)
    env.step(4)
    env.step(2)
    assert env.game_over is True
    with pytest.raises(ValueError):
        env.step(3)

def test_game_win_detection():
    """Verify that a winning move ends the game and assigns the correct reward."""
    env = TicTacToeEnv()
    env.step(0)
    env.step(3)
    env.step(1)
    env.step(4)
    state_hash, reward, done = env.step(2)
    assert done is True
    assert env.game_over is True
    assert reward == WIN_REWARD
    assert env.get_game_result(1) == 'win'
    assert env.get_game_result(2) == 'loss'

def test_game_draw_detection() -> None:
    """Verify that a full board without a winner results in a draw."""
    env = TicTacToeEnv()
    moves = [0, 2, 1, 3, 5, 4, 6, 7, 8]
    for move in moves:
        env.step(move)
    assert env.game_over is True
    expected_board = [1, 1, 2, 2, 2, 1, 1, 2, 1]
    assert env.board == expected_board
    assert env.get_game_result(1) == 'draw'
    assert env.get_game_result(2) == 'draw'

def test_reward_0_for_intermediate_moves():
    """Ensure intermediate moves yield ZERO_REWARD and done=False."""
    env = TicTacToeEnv()
    env.step(0)
    state_hash, reward, done = env.step(3)
    assert reward == ZERO_REWARD
    assert done is False
    state_hash, reward, done = env.step(1)
    assert reward == ZERO_REWARD
    assert done is False

def test_loss_reward_for_losing_player() -> None:
    """Verify that `get_game_result` returns 'loss' for the losing player."""
    env = TicTacToeEnv()
    env.step(0)
    env.step(3)
    env.step(1)
    env.step(4)
    state_hash, reward, done = env.step(2)
    assert done is True
    assert env.game_over is True
    assert env.get_game_result(1) == 'win'
    assert env.get_game_result(2) == 'loss'
