"""Implementation of the tic-tac-toe game environment as a finite Markov Decision Process with state encoding, legal move computation, step logic and terminal-state detection with rewards from the learning agent's perspective."""
BOARD_SIZE: int = 3
EMPTY: int = 0
PLAYER_X: int = 1
PLAYER_O: int = 2
REWARD_WIN: float = 1.0
REWARD_DRAW: float = 0.0
REWARD_LOSS: float = -1.0
_WINNING_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnv:
    """Tic-tac-toe environment modelled as a single-agent finite MDP where the learning agent always plays as X (PLAYER_X) and the opponent plays as O (PLAYER_O). The environment tracks whose turn it is internally. step() always acts on behalf of the current player and advances the turn, so callers (trainer, evaluator) must call step() for BOTH agents: once for the learning agent on X's turn and once for the random opponent on O's turn. Rewards are only non-zero at terminal states and are always from X's perspective (+1 X wins, 0 draw, -1 O wins)."""

    def __init__(self) -> None:
        """Creates a new environment instance with an empty board (all cells EMPTY), current player set to PLAYER_X, and terminal flag set to False."""
        self._board: list[int] = [EMPTY] * 9
        self._current_player: int = PLAYER_X

    def reset(self) -> tuple[tuple[int, ...], int]:
        """Resets the board to a fresh empty 3x3 grid (nine cells, all EMPTY) and sets the current turn to PLAYER_X. Returns a tuple (state, current_player) where state is a tuple of 9 integers and current_player is PLAYER_X."""
        self._board = [EMPTY] * 9
        self._current_player = PLAYER_X
        return (tuple(self._board), PLAYER_X)

    def step(self, action: int) -> tuple[tuple[int, ...], float, bool, int]:
        """Applies the given action (cell index 0-8) on behalf of the current player and advances the game by one half-move, then switches the current player. Raises ValueError if the environment is terminal, the action is out of range, or the cell is occupied. Returns (state, reward, terminated, next_player)."""
        if self._check_win(PLAYER_X) or self._check_win(PLAYER_O):
            raise ValueError('Environment is in a terminal state.')
        if action < 0 or action > 8:
            raise ValueError(f'Action {action} is out of range.')
        if self._board[action] != EMPTY:
            raise ValueError(f'Cell {action} is already occupied.')
        self._board[action] = self._current_player
        reward = 0.0
        terminated = False
        if self._check_win(self._current_player):
            terminated = True
            reward = REWARD_WIN if self._current_player == PLAYER_X else REWARD_LOSS
        elif all((cell != EMPTY for cell in self._board)):
            terminated = True
            reward = REWARD_DRAW
        if not terminated:
            self._current_player = PLAYER_O if self._current_player == PLAYER_X else PLAYER_X
        return (tuple(self._board), reward, terminated, self._current_player)

    def get_legal_actions(self) -> list[int]:
        """Returns a sorted ascending list of integer cell indices (0-8) for all cells that are currently EMPTY. Returns an empty list if the board is full or in a terminal state."""
        if self.is_terminal():
            return []
        return [i for i, cell in enumerate(self._board) if cell == EMPTY]

    def encode_state(self, state: tuple[int, ...]) -> int:
        """Encodes a board state (tuple of 9 integers, each 0, 1, or 2) as a unique integer using base-3 encoding where index 0 is the least-significant digit: sum(state[i] * 3^i for i in range(9))."""
        encoded = 0
        for i in range(9):
            encoded += state[i] * 3 ** i
        return encoded

    def num_states(self) -> int:
        """Returns 3**9 = 19683, the total size of the encoded state space using base-3 encoding."""
        return 3 ** 9

    def num_actions(self) -> int:
        """Returns 9, the total number of discrete actions (one per cell on the board)."""
        return 9

    def _check_win(self, player: int) -> bool:
        """Private helper. Returns True if the given player has three marks in a row according to the eight winning lines."""
        return any((self._board[a] == player and self._board[b] == player and (self._board[c] == player) for a, b, c in _WINNING_LINES))

    def is_terminal(self) -> bool:
        """Returns True if the current board is in a terminal configuration: either PLAYER_X has three in a row, PLAYER_O has three in a row, or the board is completely full. Returns False otherwise."""
        if self._check_win(PLAYER_X) or self._check_win(PLAYER_O):
            return True
        return all((cell != EMPTY for cell in self._board))
