from tictactoe.game import TicTacToeGame
import pytest


def test_reset_initial_state():
    game = TicTacToeGame()
    state = game.reset()
    assert len(state) == 4
    status, player, winner, moves = state
    assert status == 0
    assert player == 1
    assert winner == 0
    assert moves == 0


def test_legal_moves_initial():
    game = TicTacToeGame()
    game.reset()
    moves = game.legal_moves()
    assert moves == list(range(9))


def test_step_valid_move():
    game = TicTacToeGame()
    game.reset()
    result = game.step(0)
    assert result[0] == 0
    assert result[1] == 0.0
    assert result[2] is False
    assert result[3] is False
    assert 'board' in result[4]
    assert 'legal_moves' in result[4]
    assert result[4]['board'][0] == 1


def test_step_invalid_move():
    game = TicTacToeGame()
    game.reset()
    with pytest.raises(ValueError):
        game.step(9)


def test_step_occupied_move():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    with pytest.raises(ValueError):
        game.step(0)


def test_step_terminal_game():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    game.step(3)
    game.step(1)
    game.step(4)
    game.step(2)
    assert game.is_terminal() is True
    assert game.get_winner() == 1
    with pytest.raises(ValueError):
        game.step(5)


def test_is_terminal_initial():
    game = TicTacToeGame()
    game.reset()
    assert game.is_terminal() is False


def test_is_terminal_after_win():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    game.step(3)
    game.step(1)
    game.step(4)
    game.step(2)
    assert game.is_terminal() is True


def test_legal_moves_after_move():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    moves = game.legal_moves()
    assert 0 not in moves
    assert len(moves) == 8


def test_state_hash_format():
    game = TicTacToeGame()
    game.reset()
    hash_str = game.state_hash()
    assert isinstance(hash_str, str)
    parts = hash_str.split(',')
    assert len(parts) == 10
    assert parts[-1] == '1'
    for part in parts[:-1]:
        assert part in ['0', '1', '-1']


def test_state_hash_changes():
    game = TicTacToeGame()
    game.reset()
    hash1 = game.state_hash()
    game.step(0)
    hash2 = game.state_hash()
    assert hash1 != hash2


def test_get_player_initial():
    game = TicTacToeGame()
    game.reset()
    assert game.get_player() == 1


def test_get_player_after_move():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    assert game.get_player() == -1


def test_get_player_terminal():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    game.step(3)
    game.step(1)
    game.step(4)
    game.step(2)
    assert game.get_player() == 0


def test_get_winner_initial():
    game = TicTacToeGame()
    game.reset()
    assert game.get_winner() == 0


def test_get_winner_after_win():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    game.step(3)
    game.step(1)
    game.step(4)
    game.step(2)
    assert game.get_winner() == 1


def test_draw_scenario():
    # Board: X O X / O O X / X X O (moves 0,1,2,3,5,4,6,8,7) ensures no lines for X or O
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    game.step(1)
    game.step(2)
    game.step(3)
    game.step(5)
    game.step(4)
    game.step(6)
    game.step(8)
    game.step(7)
    
    assert game.is_terminal() is True
    assert game.get_winner() == 0


def test_reward_on_win():
    game = TicTacToeGame()
    game.reset()
    game.step(0)
    game.step(3)
    game.step(1)
    game.step(4)
    result = game.step(2)
    assert result[1] == 1.0
    assert result[2] is True
    assert result[3] is True
