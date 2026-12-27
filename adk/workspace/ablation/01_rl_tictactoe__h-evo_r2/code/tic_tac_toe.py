"""Implements the 3×3 Tic-Tac-Toe game environment with state representation, legal move generation, win/draw detection, canonical symmetry encoding, and a random-opponent policy."""
import numpy as np
BOARD_EMPTY: int = 0
BOARD_X: int = 1
BOARD_O: int = -1
REWARD_WIN: float = 1.0
REWARD_LOSS: float = -1.0
REWARD_DRAW: float = 0.5
BOARD_SIZE: int = 3
WINNING_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnv:
    """A 3×3 Tic-Tac-Toe environment where the agent plays as X (BOARD_X) against a random opponent playing as O (BOARD_O). The board is a 9-element tuple of ints: 0 for empty, 1 for X, -1 for O, indexed row-major 0–8. Each episode starts with X (the agent) moving first. Rewards are terminal-only: +1.0 (REWARD_WIN) for X win, -1.0 (REWARD_LOSS) for X loss, +0.5 (REWARD_DRAW) for a draw."""
    board: tuple[int, ...]
    current_player: int
    terminal: bool

    def reset(self, seed: int | None=None) -> tuple[tuple[int, ...], int]:
        """Resets the board to all-empty, sets current_player to BOARD_X, terminal to False, and returns a tuple (initial_state, first_player) where initial_state is the 9-element tuple of ints representing the empty board and first_player is BOARD_X. The optional seed argument is used to seed internal randomness; two calls with the same seed produce the same initial state (which is always the empty board) and the same sequence of opponent moves. After reset the environment is ready for step."""
        self._rng: np.random.Generator = np.random.default_rng(seed)
        self.board: tuple[int, ...] = (BOARD_EMPTY,) * (BOARD_SIZE * BOARD_SIZE)
        self.current_player: int = BOARD_X
        self.terminal: bool = False
        return (self.board, self.current_player)

    def step(self, action: int) -> tuple[tuple[int, ...], float, bool, bool]:
        """Executes the agent's move (action as an int 0–8) on the current board, then immediately executes a random opponent move for the other player. Returns (next_state, reward, terminated, truncated) where next_state is the new 9-element tuple of ints (board after both moves or earlier if the game ended after the agent's move), reward is REWARD_WIN (1.0) if X wins, REWARD_LOSS (-1.0) if O wins, REWARD_DRAW (0.5) if the board is full with no winner, or 0.0 if the game continues. terminated is True when the game has ended (win or draw) and False otherwise. truncated is always False. The board, current_player, and terminal attributes are updated. Raises ValueError if action is not in legal_actions() or if the environment is already terminal."""
        if self.terminal:
            raise ValueError('Cannot step: environment is already terminal.')
        legal = self.legal_actions()
        if action not in legal:
            raise ValueError(f'Invalid action {action}. Legal actions: {legal}')
        board_list = list(self.board)
        board_list[action] = self.current_player
        self.board = tuple(board_list)
        winner = self._check_winner()
        if winner is not None:
            self.terminal = True
            self.current_player = BOARD_X
            reward = self._terminal_reward(winner)
            return (self.board, reward, True, False)
        if all((c != BOARD_EMPTY for c in self.board)):
            self.terminal = True
            self.current_player = BOARD_X
            return (self.board, REWARD_DRAW, True, False)
        self.current_player = -self.current_player
        opponent_legal = self.legal_actions()
        opponent_action = random_policy(opponent_legal, self._rng)
        board_list = list(self.board)
        board_list[opponent_action] = self.current_player
        self.board = tuple(board_list)
        winner = self._check_winner()
        if winner is not None:
            self.terminal = True
            self.current_player = BOARD_X
            reward = self._terminal_reward(winner)
            return (self.board, reward, True, False)
        if all((c != BOARD_EMPTY for c in self.board)):
            self.terminal = True
            self.current_player = BOARD_X
            return (self.board, REWARD_DRAW, True, False)
        self.current_player = BOARD_X
        return (self.board, 0.0, False, False)

    def legal_actions(self) -> list[int]:
        """Returns a sorted list of ints (indices 0–8) corresponding to empty cells on the current board. Returns an empty list when the board is full or the game is terminal."""
        if self.terminal:
            return []
        return [i for i, cell in enumerate(self.board) if cell == BOARD_EMPTY]

    def is_terminal(self) -> bool:
        """Returns True if the game has ended (a player has won or the board is full with no winner), False otherwise. Mirrors the internal terminal flag set by the most recent step call or False after reset."""
        return self.terminal

    def canonical_state(self) -> str:
        """Returns a string representation of the board by applying all 8 symmetry transformations (identity, 3 rotations, and their reflections) to the current board and selecting the lexicographically smallest representation. The string has length 9 and contains only characters '0', 'X', 'O'. Two boards related by symmetry yield the same canonical string. This enables Q-table state hashing that exploits rotational and reflectional symmetry of the game."""

        def _encode(board: tuple[int, ...]) -> str:
            """Encodes a board tuple into a string of '0', 'X', 'O'."""
            mapping = {BOARD_EMPTY: '0', BOARD_X: 'X', BOARD_O: 'O'}
            return ''.join((mapping[cell] for cell in board))

        def _rotate_90(board: tuple[int, ...]) -> tuple[int, ...]:
            """Rotates the 3×3 board 90 degrees clockwise."""
            return tuple((board[(2 - c) * BOARD_SIZE + r] for r in range(BOARD_SIZE) for c in range(BOARD_SIZE)))

        def _reflect(board: tuple[int, ...]) -> tuple[int, ...]:
            """Reflects the 3×3 board horizontally (swap columns)."""
            return tuple((board[r * BOARD_SIZE + (BOARD_SIZE - 1 - c)] for r in range(BOARD_SIZE) for c in range(BOARD_SIZE)))
        transforms: list[tuple[int, ...]] = []
        current = self.board
        for _ in range(4):
            transforms.append(current)
            current = _rotate_90(current)
        reflected = _reflect(self.board)
        current = reflected
        for _ in range(4):
            transforms.append(current)
            current = _rotate_90(current)
        return min((_encode(b) for b in transforms))

    def _check_winner(self) -> int | None:
        """Checks all winning lines and returns the winning player's mark (BOARD_X or BOARD_O) or None if no winner."""
        for a, b, c in WINNING_LINES:
            if self.board[a] != BOARD_EMPTY and self.board[a] == self.board[b] == self.board[c]:
                return self.board[a]
        return None

    def _terminal_reward(self, winner: int) -> float:
        """Returns the terminal reward from the agent's (X) perspective: REWARD_WIN if X won, REWARD_LOSS if O won."""
        return REWARD_WIN if winner == BOARD_X else REWARD_LOSS

def random_policy(legal_actions: list[int], rng: np.random.Generator) -> int:
    """Selects one action uniformly at random from the given list of legal actions using the provided numpy random number generator. Returns an int in the set legal_actions. Raises ValueError if legal_actions is empty."""
    if not legal_actions:
        raise ValueError('legal_actions must not be empty')
    return int(rng.choice(legal_actions))
