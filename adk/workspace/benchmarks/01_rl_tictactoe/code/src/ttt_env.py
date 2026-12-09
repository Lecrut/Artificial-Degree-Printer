"""Implements a Gymnasium-compatible environment for the finite-state game of Tic-Tac-Toe, where the agent plays as X against an internally simulated random opponent (O)."""
import gymnasium as gym
import numpy as np

class TicTacToeEnv(gym.Env):
    """A Gymnasium environment for the Tic-Tac-Toe game where the agent plays as X and the opponent (O) plays random valid moves internally. The state is an integer index encoding the board, and actions are integers from 0 to 8 representing cell positions."""
    state_size: int
    action_size: int

    def __init__(self) -> None:
        """Initializes the environment, setting up the observation space (Discrete with state_size) and action space (Discrete with 9). The environment is configured so the agent always acts as X and the environment handles the opponent's (O) moves internally via random selection from valid moves."""
        self.state_size: int = 3 ** 9
        self.action_size: int = 9
        self.observation_space: gym.spaces.Discrete = gym.spaces.Discrete(self.state_size)
        self.action_space: gym.spaces.Discrete = gym.spaces.Discrete(self.action_size)
        self._board: list[int] = [0] * 9
        self._done: bool = False
        self._rng: np.random.Generator = np.random.default_rng()

    def reset(self, *, seed: int | None=None, options: dict | None=None) -> tuple[int, dict]:
        """Resets the board to an empty state. Returns an integer state index representing the empty board and an info dict. The returned state is from the agent's (X) perspective, ready for the agent to make the first move."""
        super().reset(seed=seed)
        self._board = [0] * 9
        self._done = False
        return (self._board_to_state(), {})

    def step(self, action: int) -> tuple[int, float, bool, bool, dict]:
        """Steps the environment by applying the agent's move (X) and, if the game is not over, immediately applying the opponent's (O) random move. The returned state is the integer index of the board after both moves. The reward is from the agent's (X) perspective: 1.0 for a win, -1.0 for a loss, 0.0 for a draw or ongoing game. `done` is True if the game has ended (win, loss, or draw). If the agent's move results in a terminal state, the opponent does not move and the state reflects the terminal board. If the agent's move is invalid (occupied cell), the step returns a penalty reward of -1.0, `done` is True, and the state reflects the current board."""
        if self._done:
            return (self._board_to_state(), 0.0, True, True, {'warning': 'step called after done'})
        if self._board[action] != 0:
            self._done = True
            return (self._board_to_state(), -1.0, True, True, {'invalid': True})
        self._board[action] = 1
        winner: int | None = self._check_winner()
        if winner is not None:
            self._done = True
            if winner == 1:
                reward: float = 1.0
            elif winner == 2:
                reward = -1.0
            else:
                reward = 0.0
            return (self._board_to_state(), reward, True, False, {})
        self._opponent_move()
        winner = self._check_winner()
        if winner is not None:
            self._done = True
            if winner == 1:
                reward = 1.0
            elif winner == 2:
                reward = -1.0
            else:
                reward = 0.0
            return (self._board_to_state(), reward, True, False, {})
        return (self._board_to_state(), 0.0, False, False, {})

    def render(self) -> None:
        """Prints the current board state to the console in a human-readable format. Returns None."""
        symbols: dict[int, str] = {0: '·', 1: 'X', 2: 'O'}
        for row in range(3):
            line: str = ' '.join((symbols[self._board[row * 3 + col]] for col in range(3)))
            print(line)
            if row < 2:
                print('-' * 5)

    def _board_to_state(self) -> int:
        """Converts the internal board list into a base-3 integer state index."""
        state: int = 0
        for cell in self._board:
            state = state * 3 + cell
        return state

    def _check_winner(self) -> int | None:
        """Checks the board for a winner. Returns 1 for X, 2 for O, or 0 for a draw if the board is full."""
        lines: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
        for a, b, c in lines:
            if self._board[a] != 0 and self._board[a] == self._board[b] == self._board[c]:
                return self._board[a]
        if 0 not in self._board:
            return 0
        return None

    def _opponent_move(self) -> None:
        """Applies a random valid move for the opponent (O, value 2) to the board."""
        valid_moves: list[int] = [i for i in range(9) if self._board[i] == 0]
        if valid_moves:
            move: int = self._rng.choice(valid_moves)
            self._board[move] = 2
