"""Moduł implementujący reguły gry w kółko i krzyżyk, reprezentację stanów (planszy) oraz logikę wygrywania."""
BOARD_SIZE: int = 9

def create_empty_board() -> list:
    """Zwraca nową listę dziewięciu elementów (list[int]) reprezentującą pustą planszę. Każdy element to 0 (pusta), 1 (krzyżyk) lub 2 (kółko). Elementy są zaindeksowane od 0 do 8 (od lewego górnego rogu do prawego dolnego, wiersz po wierszu)."""
    return [0] * BOARD_SIZE

def check_winner(board: list) -> str:
    """Sprawdza planszę pod kątem zwycięzcy. Zwraca 'X' jeśli gracz 1 wygrał, 'O' jeśli gracz 2 wygrał, 'draw' jeśli plansza jest pełna i nie ma zwycięzcy, lub 'none' jeśli gra nie jest jeszcze zakończona. Parametr board to list[int] przedstawiający aktualny stan gry."""
    _WIN_LINES: tuple[tuple[int, int, int], ...] = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))
    for row, col, diag in _WIN_LINES:
        if board[row] != 0 and board[row] == board[col] == board[diag]:
            return 'X' if board[row] == 1 else 'O'
    if 0 not in board:
        return 'draw'
    return 'none'

def get_valid_moves(board: list) -> list:
    """Zwraca listę dozwolonych ruchów (list[int]) dla aktualnej planszy. Ruchy to indeksy pól (0-8), które są puste (wartość 0). Jeśli plansza jest pełna lub gra się zakończyła, zwraca pustą listę."""
    if check_winner(board) != 'none':
        return []
    return [i for i in range(BOARD_SIZE) if board[i] == 0]

def is_terminal(board: list) -> bool:
    """Zwraca True, jeśli gra jest zakończona (któryś z graczy wygrał lub plansza jest pełna - remis), w przeciwnym przypadku zwraca False."""
    return check_winner(board) != 'none'

def apply_move(board: list, move: int, player: int=1) -> list:
    """Zwraca nową kopię planszy z nałożonym ruchem. Parametr move to indeks pola (0-8), player to identyfikator gracza wykonującego ruch (1 lub 2). Jeśli pole jest już zajęte lub ruch jest nieprawidłowy, zwraca bez zmian kopię oryginalnej planszy. Nie modyfikuje oryginalnej listy."""
    new_board = list(board)
    if not 0 <= move < BOARD_SIZE:
        return new_board
    if new_board[move] != 0:
        return new_board
    if player not in (1, 2):
        return new_board
    new_board[move] = player
    return new_board
