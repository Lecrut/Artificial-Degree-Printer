"""Implements the tic-tac-toe game as a plain-Python class with tuple-based state encoding, action validation, terminal detection and reward computation for the acting player."""
BOARD_SIZE: int = 3
EMPTY: str = '.'
PLAYER_X: str = 'X'
PLAYER_O: str = 'O'
_WINNING_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnv:
    """A plain-Python tic-tac-toe environment with a 3x3 board; state is an immutable tuple of nine characters; actions are integer indices 0-8 mapping left-to-right, top-to-bottom; the environment tracks whose turn it is and assigns rewards from the acting player's perspective (+1.0 acting player wins, 0.0 for ongoing or drawn games)."""
    board_size: int

    def __init__(self) -> None:
        """Initialises the environment with an empty board ready for immediate play. No separate reset() call is required; reset() is still provided to restart a finished game."""
        self.board_size = BOARD_SIZE
        self._state: tuple[str, ...] = (EMPTY,) * (BOARD_SIZE * BOARD_SIZE)
        self._current_player: str = PLAYER_X
        self._done: bool = False

    def reset(self) -> dict:
        """Resets the board to an empty 3x3 grid and sets the current player to X. Returns a dict with 'state' (tuple of 9 chars) and 'legal_actions' (list[int]). Calling reset() at any time is valid and idempotent."""
        self.board_size = BOARD_SIZE
        self._state = (EMPTY,) * (BOARD_SIZE * BOARD_SIZE)
        self._current_player = PLAYER_X
        self._done = False
        return {'state': self._state, 'legal_actions': list(range(BOARD_SIZE * BOARD_SIZE))}

    def step(self, action: int) -> dict:
        """Places the current player's mark at *action*, switches turn, checks terminal conditions, and returns a dict with 'state', 'reward', 'done', 'legal_actions'. Reward is 1.0 if the acting player wins, 0.0 for ongoing or drawn games."""
        if self._done:
            raise RuntimeError('Environment is in a terminal state. Call reset() to start a new game.')
        if not isinstance(action, int) or action < 0 or action >= self.board_size * self.board_size:
            raise ValueError(f'Action {action} is out of range [0, {self.board_size * self.board_size}).')
        if self._state[action] != EMPTY:
            raise ValueError(f"Cell {action} is already occupied by '{self._state[action]}'.")
        player = self._current_player
        opponent = PLAYER_O if player == PLAYER_X else PLAYER_X
        board = list(self._state)
        board[action] = player
        self._state = tuple(board)
        self._current_player = opponent
        if any((self._state[a] == player and self._state[b] == player and (self._state[c] == player) for a, b, c in _WINNING_LINES)):
            self._done = True
            return {'state': self._state, 'reward': 1.0, 'done': True, 'legal_actions': []}
        legal = [i for i, c in enumerate(self._state) if c == EMPTY]
        if len(legal) == 0:
            self._done = True
            return {'state': self._state, 'reward': 0.0, 'done': True, 'legal_actions': []}
        return {'state': self._state, 'reward': 0.0, 'done': False, 'legal_actions': sorted(legal)}

    def get_legal_actions(self) -> list[int]:
        """Returns a sorted list[int] of every index whose board cell is EMPTY, representing all positions where the current player may legally place their mark."""
        return sorted((i for i, c in enumerate(self._state) if c == EMPTY))
