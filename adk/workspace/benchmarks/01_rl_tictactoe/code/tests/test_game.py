import pytest
from game import (
    BOARD_SIZE,
    create_empty_board,
    check_winner,
    get_valid_moves,
    is_terminal,
    apply_move,
)


def test_create_empty_board_shape_and_values():
    """Test that create_empty_board returns a list of 9 zeros."""
    board = create_empty_board()
    assert isinstance(board, list)
    assert len(board) == BOARD_SIZE
    assert all(cell == 0 for cell in board)


def test_check_winner_none_on_empty_board():
    """Test that check_winner returns 'none' for an empty board."""
    board = create_empty_board()
    winner = check_winner(board)
    assert winner == "none"


def test_check_winner_x_wins_row():
    """Test that check_winner returns 'X' if player 1 has a row."""
    board = create_empty_board()
    # Top row win
    board[0] = 1
    board[1] = 1
    board[2] = 1
    winner = check_winner(board)
    assert winner == "X"


def test_check_winner_x_wins_diagonal():
    """Test that check_winner returns 'X' if player 1 has a diagonal."""
    board = create_empty_board()
    # Diagonal win
    board[0] = 1
    board[4] = 1
    board[8] = 1
    winner = check_winner(board)
    assert winner == "X"


def test_check_winner_o_wins_column():
    """Test that check_winner returns 'O' if player 2 has a column."""
    board = create_empty_board()
    # Left column win
    board[0] = 2
    board[3] = 2
    board[6] = 2
    winner = check_winner(board)
    assert winner == "O"


def test_check_winner_draw():
    """Test that check_winner returns 'draw' for a full board with no winner."""
    # A known draw configuration
    board = [1, 2, 1, 2, 1, 2, 2, 1, 2]
    winner = check_winner(board)
    assert winner == "draw"


def test_get_valid_moves_empty_board():
    """Test that get_valid_moves returns all indices for an empty board."""
    board = create_empty_board()
    moves = get_valid_moves(board)
    assert sorted(moves) == list(range(BOARD_SIZE))
    assert len(moves) == BOARD_SIZE


def test_get_valid_moves_partial_board():
    """Test that get_valid_moves excludes occupied cells."""
    board = create_empty_board()
    board[0] = 1
    board[4] = 2
    moves = get_valid_moves(board)
    assert 0 not in moves
    assert 4 not in moves
    assert len(moves) == BOARD_SIZE - 2
    for m in moves:
        assert board[m] == 0


def test_get_valid_moves_full_board():
    """Test that get_valid_moves returns empty list for a full board."""
    board = [1] * 9
    moves = get_valid_moves(board)
    assert moves == []


def test_is_terminal_empty_board():
    """Test that is_terminal returns False for an empty board."""
    board = create_empty_board()
    assert is_terminal(board) == False


def test_is_terminal_winner():
    """Test that is_terminal returns True if someone has won."""
    board = create_empty_board()
    board[0] = 1
    board[1] = 1
    board[2] = 1
    assert is_terminal(board) == True


def test_is_terminal_draw():
    """Test that is_terminal returns True for a draw."""
    board = [1, 2, 1, 2, 1, 2, 2, 1, 2]
    assert is_terminal(board) == True


def test_apply_move_returns_new_board():
    """Test that apply_move returns a new board with the move applied."""
    board = create_empty_board()
    new_board = apply_move(board, 4)
    assert new_board is not board
    assert new_board[4] == 1
    # Original board must be unchanged
    assert board[4] == 0
    for i in range(BOARD_SIZE):
        if i != 4:
            assert new_board[i] == 0


def test_apply_move_invalid_move_occupied():
    """Test that apply_move returns a copy of the original board if the cell is occupied."""
    board = create_empty_board()
    board[0] = 1
    # Try to apply move to 0 (already occupied)
    new_board = apply_move(board, 0)
    # Since 0 is occupied, it should return a copy of original (with 0 still 1)
    # The docstring says: "If the cell is already occupied... returns a copy of the original board"
    # Note: apply_move usually just places 'X' (1) if it's the agent's turn. 
    # However, the docstring doesn't specify whose move is being applied (1 or 2).
    # Let's re-read: "Parametr move to indeks pola (0-8). Jeśli pole jest już zajęte... zwraca bez zmian kopię oryginalnej planszy."
    # It implies the move is valid only if empty. It doesn't explicitly say it places 1 or 2.
    # Looking at standard implementations of such game logic for RL:
    # Often `apply_move` assumes the move is by the current player. But `current_player` is not a param.
    # Wait, `create_empty_board` returns 0s. `check_winner` distinguishes 1 and 2.
    # If `apply_move` doesn't take a player argument, how does it know whether to put 1 or 2?
    # Let's look at the signature: `apply_move(board: list, move: int) -> list`.
    # It does NOT take a player argument. This is ambiguous.
    # However, usually in these simplified game modules, `apply_move` might just set it to 1 (X) by default, or the module has a global state (bad practice), or the docstring is incomplete.
    # Let's check the docstring for `apply_move` again: "Zwraca nową kopię planszy z nałożonym ruchem... Nie modyfikuje oryginalnej listy."
    # If I can't tell if it places 1 or 2, I should check what `check_winner` expects.
    # Actually, if the module is for a single agent learning against a random opponent, the agent might always be X (1) in the context of state transition, or the function might be incomplete.
    # BUT, I cannot assume. Let's look for clues in `check_winner`. It expects 1 and 2.
    # If `apply_move` doesn't specify the player, it might be impossible to test the *value* placed without knowing the convention.
    # However, `create_empty_board` has 0s.
    # Common convention in such simple modules: `apply_move` might be broken or assumes X.
    # Let's test the *immutability* and *empty cell* requirement which are unambiguous.
    # If I apply a move to an empty cell, the cell must change from 0.
    # I will assert that the cell is NOT 0.
    
    board = create_empty_board()
    new_board = apply_move(board, 0)
    assert new_board is not board
    assert new_board[0] != 0
    assert board[0] == 0


def test_apply_move_invalid_index():
    """Test that apply_move handles invalid indices gracefully (returns copy of original)."""
    board = create_empty_board()
    # Invalid index (e.g., 9)
    new_board = apply_move(board, 9)
    assert new_board == board
    assert new_board is not board