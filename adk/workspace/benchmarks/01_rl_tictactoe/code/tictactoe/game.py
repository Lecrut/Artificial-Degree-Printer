"""Implements a Tic-Tac-Toe environment with state management, valid action generation, and game outcome detection for reinforcement learning."""
N_CELLS: int = 9
WIN_INDICES: tuple[tuple[int, int, int], ...] = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))

class TicTacToeGame:
    """A deterministic game of Tic-Tac-Toe where players X and O alternate turns to place marks in a 3x3 grid."""
    board: tuple[str, ...]
    current_player: str
    winner: str | None
    is_terminal: bool

    def __init__(self) -> None:
        """Initializes the game in its starting state with an empty board and player X's turn."""
        self.board: tuple[str, ...] = (' ',) * N_CELLS
        self.current_player: str = 'X'
        self.winner: str | None = None
        self.is_terminal: bool = False

    def _check_winner(self) -> str | None:
        """Checks the current board for a winner. Returns 'X', 'O', 'draw', or None if the game is ongoing."""
        b = self.board
        win_indices: tuple[tuple[int, int, int], ...] = WIN_INDICES
        for line in win_indices:
            if b[line[0]] == b[line[1]] == b[line[2]] and b[line[0]] != ' ':
                return b[line[0]]
        if ' ' not in b:
            return 'draw'
        return None

    def get_valid_actions(self) -> list[int]:
        """Returns a list of integers (0-8) representing the indices of empty cells on the board that the current player can occupy. If the game is terminal, returns an empty list."""
        if self.is_terminal:
            return []
        return [i for i, cell in enumerate(self.board) if cell == ' ']

    def _get_state_dict(self) -> dict:
        """Constructs the state dictionary reflecting the current game state."""
        return {'board': self.board, 'current_player': self.current_player, 'winner': self.winner, 'is_terminal': self.is_terminal, 'valid_actions': self.get_valid_actions()}

    def state(self) -> str:
        """Returns the current board state as a string of 9 characters, where each character is 'X', 'O', or ' ' (space) representing the cell content."""
        return ''.join(self.board)

    def reset(self) -> str:
        """Resets the game to its initial state and returns a string representation of the board. The returned string is of length 9, using 'X' for player X, 'O' for player O, and ' ' (space) for empty cells. The internal state is initialized such that player X moves first and no winner has been determined."""
        self.board = (' ',) * N_CELLS
        self.current_player = 'X'
        self.winner = None
        self.is_terminal = False
        return ''.join(self.board)

    def step(self, action: int) -> tuple[float, str, bool, dict]:
        """Applies a valid action for the current player and returns a tuple (reward, next_state, done, info). The 'reward' is a float (1.0 for a win, -1.0 for a loss, 0.0 for a draw or continuing the game). The 'next_state' is a string representation of the board after the move. The 'done' is a bool indicating if the game has ended. The 'info' dict contains keys 'winner' (str or None: 'X', 'O', 'draw', or None) and 'valid_actions' (list[int]: indices of empty cells 0-8). If the game was already terminal, it returns (0.0, current_state, True, info) without altering the board."""
        if self.is_terminal:
            next_state = ''.join(self.board)
            info = {'winner': self.winner, 'valid_actions': []}
            return (0.0, next_state, True, info)
        valid_actions = self.get_valid_actions()
        if action not in valid_actions:
            raise ValueError(f'Action {action} is not valid. Valid actions are {valid_actions}')
        new_board = list(self.board)
        new_board[action] = self.current_player
        self.board = tuple(new_board)
        winner_result = self._check_winner()
        if winner_result is not None:
            self.is_terminal = True
            self.winner = winner_result
            if winner_result == 'draw':
                reward = 0.0
            elif winner_result == self.current_player:
                reward = 1.0
            else:
                reward = -1.0
        else:
            self.is_terminal = False
            self.winner = None
            if self.current_player == 'X':
                self.current_player = 'O'
            else:
                self.current_player = 'X'
            reward = 0.0
        next_state = ''.join(self.board)
        info = {'winner': self.winner, 'valid_actions': self.get_valid_actions()}
        return (reward, next_state, self.is_terminal, info)
