"""Implements the Tic-Tac-Toe environment as a discrete finite MDP with integer-encoded state, legal-move computation, terminal detection, reward assignment, and a two-player turn mechanic."""
BOARD_SIZE: int = 9
EMPTY: int = 0
PLAYER_X: int = 1
PLAYER_O: int = 2
REWARD_WIN: float = 1.0
REWARD_DRAW: float = 0.0
REWARD_STEP: float = 0.0
WINNING_LINES: list[tuple[int, ...]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnv:
    """Discrete finite MDP for two-player Tic-Tac-Toe; supports reset, step, legal-move query, and terminal-state detection."""
    board: tuple[int, ...]

    def reset(self, seed: int=0) -> tuple[tuple[int, ...], int]:
        """Resets the environment to an empty 3x3 board.

        Returns a tuple (observation, current_player) where observation is a
        tuple of 9 integers (each in {EMPTY, PLAYER_X, PLAYER_O}) in row-major
        order (index = row*3 + col), and current_player is PLAYER_X (the first
        player always starts). The seed parameter ensures reproducibility but
        the game is fully deterministic (no randomness in the environment
        itself), so the seed does not change the initial state. After reset
        the board is all-zeros and current_player is PLAYER_X.
        """
        self.board = (EMPTY,) * BOARD_SIZE
        self._current_player = PLAYER_X
        return (self.board, PLAYER_X)

    def step(self, action: int) -> tuple[tuple[int, ...], int, float, bool, bool, dict[str, int]]:
        """Applies the given action (an integer in 0..8 representing the board cell) on behalf of the current player.

        Returns a 6-tuple (observation, current_player, reward, terminated, truncated, info).

        Raises:
            RuntimeError: If the action is out of range, cell occupied,
                episode already done, or reset() not called.
        """
        if not hasattr(self, '_current_player'):
            raise RuntimeError('No current player set. Call reset() first.')
        if self._check_winner(self.board) != EMPTY or self._is_full(self.board):
            raise RuntimeError('Episode is already done. Cannot step after termination.')
        if action < 0 or action >= BOARD_SIZE:
            raise RuntimeError(f'Invalid action: {action}. Action must be in 0..{BOARD_SIZE - 1}.')
        if self.board[action] != EMPTY:
            raise RuntimeError(f'Cell {action} is already occupied by player {self.board[action]}.')
        current_player = self._current_player
        board_list = list(self.board)
        board_list[action] = current_player
        new_board = tuple(board_list)
        self.board = new_board
        winner = self._check_winner(new_board)
        truncated = False
        if winner != EMPTY:
            terminated = True
            reward = REWARD_WIN
            self._current_player = EMPTY
            info: dict[str, int] = {'winner': winner}
            return (new_board, EMPTY, reward, terminated, truncated, info)
        elif self._is_full(new_board):
            terminated = True
            reward = REWARD_DRAW
            self._current_player = EMPTY
            info = {'winner': EMPTY}
            return (new_board, EMPTY, reward, terminated, truncated, info)
        else:
            terminated = False
            reward = REWARD_STEP
            next_player = PLAYER_O if current_player == PLAYER_X else PLAYER_X
            self._current_player = next_player
            info = {'winner': EMPTY}
            return (new_board, next_player, reward, terminated, truncated, info)

    def get_legal_moves(self, observation: tuple[int, ...]) -> list[int]:
        """Returns a sorted list of legal move integers (cell indices 0..8) for the current position. A cell is legal if it is EMPTY (0) on the board. If the game is terminal (win or draw), returns an empty list. The observation is a tuple of 9 integers representing the board state; this method does not rely on internal state and works on any board configuration passed to it."""
        if self._check_winner(observation) != EMPTY or self._is_full(observation):
            return []
        return [i for i in range(BOARD_SIZE) if observation[i] == EMPTY]

    def is_done(self, observation: tuple[int, ...]) -> bool:
        """Returns True if the given board configuration is terminal (one player has won via a line of 3, or all 9 cells are filled), False otherwise. The observation is a tuple of 9 integers. A board with a winner takes precedence over a full board: if a winning line exists, the state is terminal regardless of remaining empty cells (though in practice the winning line fills the last move, so this is equivalent). Checks all 8 winning lines defined in WINNING_LINES."""
        return self._check_winner(observation) != EMPTY or self._is_full(observation)

    def _check_winner(self, observation: tuple[int, ...]) -> int:
        """Private helper that returns PLAYER_X or PLAYER_O if that player has a winning line on the board, or EMPTY if no player has won. Iterates over WINNING_LINES and checks whether all three cells hold the same non-zero value."""
        for line in WINNING_LINES:
            a, b, c = (observation[line[0]], observation[line[1]], observation[line[2]])
            if a != EMPTY and a == b == c:
                return a
        return EMPTY

    def _is_full(self, observation: tuple[int, ...]) -> bool:
        """Private helper that returns True if all 9 cells in the observation are non-zero (no EMPTY cells remain), indicating a draw."""
        return all((cell != EMPTY for cell in observation))
