"""A finite-state Tic-Tac-Toe game environment for reinforcement learning, providing the environment class and local reward constants."""

import hashlib

WIN_REWARD: float = 1.0
DRAW_REWARD: float = 0.5
LOSS_REWARD: float = -1.0
ZERO_REWARD: float = 0.0

BOARD_SIZE: int = 9
CELL_EMPTY: int = 0
PLAYER_X: int = 1
PLAYER_O: int = 2
HASH_BYTES: int = 8
CELL_INDEX_2: int = 2
WIN_LINES: list[list[int]] = [
    [0, 1, CELL_INDEX_2], [3, 4, 5], [6, 7, 8],
    [0, 3, 6], [1, 4, 7], [2, 5, 8],
    [0, 4, 8], [2, 4, 6]
]

class TicTacToeEnv:
    """A Tic-Tac-Toe game environment that tracks the board state, turn order, and game termination conditions."""
    board: list[int]
    current_player: int
    game_over: bool

    def __init__(self) -> None:
        """Initializes the environment with an empty board, player X as the first to move, and the game in a non-terminal state."""
        self.board: list[int] = [CELL_EMPTY] * BOARD_SIZE
        self.current_player: int = PLAYER_X
        self.game_over: bool = False

    def reset(self) -> int:
        """Resets the environment to an empty board with player X to move and returns the integer hash of the initial state."""
        self.board = [CELL_EMPTY] * BOARD_SIZE
        self.current_player = PLAYER_X
        self.game_over = False
        return self._state_hash()

    def get_valid_actions(self) -> list[int]:
        """Returns a list of valid empty board indices for the current player. Returns an empty list if the game is already over."""
        if self.game_over:
            return []
        return [i for i, cell in enumerate(self.board) if cell == CELL_EMPTY]

    def step(self, action: int) -> tuple[int, float, bool]:
        """Executes an action for the current player. Returns a tuple containing the integer hash of the next state, the immediate scalar reward, and a boolean flag indicating if the game has ended. Raises ValueError if the action is invalid or the game is already over."""
        if self.game_over:
            raise ValueError("Game is already over")
        if action < 0 or action >= BOARD_SIZE:
            raise ValueError("Invalid action index")
        if self.board[action] != CELL_EMPTY:
            raise ValueError("Action is invalid: cell is already occupied")

        self.board[action] = self.current_player
        winner = self._check_winner()
        is_terminal = False
        reward = ZERO_REWARD

        if winner is not None:
            self.game_over = True
            is_terminal = True
            reward = WIN_REWARD
        elif not any(cell == CELL_EMPTY for cell in self.board):
            self.game_over = True
            is_terminal = True
            reward = DRAW_REWARD
        else:
            self.current_player = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X

        next_state_hash = self._state_hash()
        return next_state_hash, reward, is_terminal

    def get_game_result(self, player: int) -> str:
        """Returns the game outcome from the perspective of the given player as a string based on the final board state."""
        winner = self._check_winner()

        if winner is not None:
            if winner == player:
                return 'win'
            else:
                return 'loss'
        else:
            if self.game_over:
                return 'draw'
            else:
                raise ValueError("Game is not over, cannot determine final result")

    def _state_hash(self) -> int:
        """Generates a deterministic integer hash for the current board state and current player."""
        state_str = "".join(map(str, self.board)) + str(self.current_player)
        h = hashlib.md5(state_str.encode('utf-8'))
        return int.from_bytes(h.digest()[:HASH_BYTES], 'big')

    def _check_winner(self) -> int | None:
        """Checks the board for a winning line. Returns the player who won (1 or 2) or None if no winner."""
        for line in WIN_LINES:
            if self.board[line[0]] == self.board[line[1]] == self.board[line[CELL_INDEX_2]] != CELL_EMPTY:
                return self.board[line[0]]
        return None