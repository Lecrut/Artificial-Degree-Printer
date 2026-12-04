import pytest
from src.tictactoe_environment import TicTacToeEnv, BOARD_SIZE

def test_board_size_constant():
    """Test that BOARD_SIZE is 3 as expected for Tic-Tac-Toe."""
    assert BOARD_SIZE == 3

def test_reset_initial_state():
    """Test that reset initializes the environment correctly."""
    env = TicTacToeEnv()
    result = env.reset()
    assert 'state' in result
    assert 'action_mask' in result
    assert 'reward' in result
    assert 'done' in result
    assert 'info' in result
    assert result['done'] is False
    assert result['reward'] == 0.0
    assert env.current_player == 0
    assert env.game_over is False
    assert len(env.board) == BOARD_SIZE * BOARD_SIZE
    for cell in env.board:
        assert cell == 0

def test_step_win_scenario():
    """Test a winning scenario: X wins in a diagonal."""
    env = TicTacToeEnv()
    env.reset()
    r1 = env.step(0)
    assert r1['done'] is False
    r2 = env.step(1)
    assert r2['done'] is False
    r3 = env.step(4)
    assert r3['done'] is False
    r4 = env.step(2)
    assert r4['done'] is False
    r5 = env.step(8)
    assert r5['done'] is True
    assert env.game_over is True

def test_step_draw_scenario():
    """Test a draw scenario: X and O fill the board without winner."""
    env = TicTacToeEnv()
    env.reset()
    moves = [0, 2, 1, 3, 5, 4, 6, 7, 8]
    last_result = None
    for i, move in enumerate(moves):
        last_result = env.step(move)
        if i < 8:
            assert last_result['done'] is False
        else:
            assert last_result['done'] is True
    assert env.game_over is True

def test_step_invalid_action():
    """Test that stepping with an already occupied cell raises an error."""
    env = TicTacToeEnv()
    env.reset()
    env.step(0)
    with pytest.raises((ValueError, IndexError, AssertionError)):
        env.step(0)

def test_current_player_switches():
    """Test that current_player alternates between 0 and 1."""
    env = TicTacToeEnv()
    env.reset()
    assert env.current_player == 0
    env.step(0)
    assert env.current_player == 1
    env.step(1)
    assert env.current_player == 0

def test_action_mask_after_reset():
    """Test that action mask contains all valid moves after reset."""
    env = TicTacToeEnv()
    result = env.reset()
    expected_mask = list(range(BOARD_SIZE * BOARD_SIZE))
    assert result['action_mask'] == expected_mask

def test_action_mask_after_move():
    """Test that action mask excludes the moved cell after a step."""
    env = TicTacToeEnv()
    env.reset()
    env.step(0)
    result = env.step(1)
    assert 0 not in result['action_mask']
    assert 1 not in result['action_mask']
    for i in range(2, 9):
        assert i in result['action_mask']

def test_state_is_string():
    """Test that the state returned is a string."""
    env = TicTacToeEnv()
    result = env.reset()
    assert isinstance(result['state'], str)
    env.step(0)
    result = env.step(1)
    assert isinstance(result['state'], str)

def test_board_attribute_type():
    """Test that board attribute is a tuple of ints."""
    env = TicTacToeEnv()
    env.reset()
    assert isinstance(env.board, tuple)
    for cell in env.board:
        assert isinstance(cell, int)
