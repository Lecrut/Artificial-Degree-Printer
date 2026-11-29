"""Implements the Tic-Tac-Toe game environment including state representation, valid moves, and win detection."""
import numpy as np
from params import BOARD_SIZE

class TicTacToeEnv:
    """A finite-horizon, zero-sum Tic-Tac-Toe environment. Uses a flat board representation (0=empty, 1=X, -1=O) and supports valid move checking and win detection."""
    board: np.ndarray
    current_player: int
    done: bool
    winner: int

    def __init__(self, board_size: int=BOARD_SIZE) -> None:
        """Initializes the environment with a specific board size. Validates that board_size matches params.BOARD_SIZE and sets up the initial empty board state."""
        self.board_size: int = board_size
        self.reset()

    def reset(self, seed: int | None=None) -> dict:
        """Resets the board to an empty state, sets current_player to 1, done to False, and winner to 0. If seed is provided, initializes the environment's random number generator with it for reproducibility. Returns a `dict` containing the key 'observation' mapped to the flat numpy array representation of the empty board."""
        if seed is not None:
            np.random.seed(seed)
        self.board = np.zeros(self.board_size ** 2, dtype=int)
        self.current_player = 1
        self.done = False
        self.winner = 0
        return {'observation': self.board.copy()}

    def step(self, action: int) -> tuple[dict, float, bool, bool, dict]:
        """Executes the given action (index 0 to board_size**2 - 1) if valid. Updates state, checks for win/draw conditions, and switches player. Returns a tuple: `(info_dict, reward, done, truncated, info)` where `info_dict` contains 'observation' of the new state, and `info` contains metadata like 'valid_moves' (list of int indices)."""
        if self.done:
            raise RuntimeError('Environment is already finished. Call reset() first.')
        if not isinstance(action, int) or action < 0 or action >= self.board_size ** 2:
            raise ValueError(f'Invalid action: {action}. Must be an integer in [0, {self.board_size ** 2 - 1}].')
        if self.board[action] != 0:
            raise ValueError(f'Cell {action} is already occupied.')
        self.board[action] = self.current_player
        info: dict = {}
        reward: float = 0.0
        done: bool = False
        truncated: bool = False
        winner: int = 0
        if self._check_win(action):
            winner = self.current_player
            reward = 1.0 if self.current_player == winner else -1.0
            done = True
        elif np.all(self.board != 0):
            winner = 0
            reward = 0.0
            done = True
            truncated = True
        if not done:
            self.current_player *= -1
        self.winner = winner
        info_dict: dict = {'observation': self.board.copy()}
        metadata: dict = {'valid_moves': [i for i, s in enumerate(self.board) if s == 0], 'winner': self.winner, 'done': done}
        return (info_dict, reward, done, truncated, metadata)

    def get_valid_actions(self) -> list[int]:
        """Returns a list of valid move indices for the current state. A move is valid if the corresponding cell on the board is empty (value 0). Returns an empty list if the game is already done."""
        if self.done:
            return []
        return [i for i, s in enumerate(self.board) if s == 0]

    def _check_win(self, last_action: int) -> bool:
        """Helper method to check if the last move resulted in a win for either player."""
        size = self.board_size
        row = last_action // size
        col = last_action % size
        val = self.board[last_action]
        if np.all(self.board[row * size:(row + 1) * size] == val):
            return True
        if np.all(self.board[col::size] == val):
            return True
        if row == col and np.all(np.diag(self.board.reshape(size, size)) == val):
            return True
        if row + col == size - 1:
            anti_diag_indices = [i * size + (size - 1 - i) for i in range(size)]
            if np.all(self.board[anti_diag_indices] == val):
                return True
        return False

    def state_to_key(self) -> str:
        """Converts the current flat board array into a string key representation for Q-table indexing. The key is formed by concatenating the string values of each cell (e.g., '00010-1'). Returns the canonical state key string."""
        return ''.join((str(int(cell)) for cell in self.board))
