"""Implements a two-player Tic-Tac-Toe environment for reinforcement learning where a single step represents a full turn (agent and opponent actions)."""
N_CELLS: int = 9
EMPTY_CELL: int = 0
PLAYER_X: int = 1
PLAYER_O: int = 2
BASE: int = 3
TURN_X: int = 0
TURN_O: int = 1
PLAYER_OFFSET: int = 1
REWARD_WIN: float = 1.0
REWARD_LOSE: float = -1.0
REWARD_NEUTRAL: float = 0.0
_WINNING_LINES: tuple[tuple[int, ...], ...] = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))

class TicTacToeEnvironment:
    """A finite-state Tic-Tac-Toe game environment that processes agent and opponent actions simultaneously in each step, encoding the game state as a base-3 integer."""
    board: tuple[int, ...]
    turn: int
    is_terminated: bool

    def __init__(self) -> None:
        self.reset()

    def reset(self) -> tuple[int, dict]:
        """Resets the game board to an empty state. Returns a tuple containing the initial state (int, always 0) and an info dictionary. The info dictionary contains the keys: 'board' (a 9-element tuple of ints: 0=empty, 1=X, 2=O, indexed row-wise 0-8), 'turn' (0 for X, 1 for O), and 'reward' (float, 0.0). The game always starts with player X (turn 0)."""
        self.board = tuple((EMPTY_CELL for _ in range(N_CELLS)))
        self.turn = TURN_X
        self.is_terminated = False
        state = self._board_to_state(self.board)
        info: dict[str, object] = {'board': self.board, 'turn': self.turn, 'reward': REWARD_NEUTRAL, 'winning_line': None}
        return (state, info)

    def step(self, action: int, opponent_action: int) -> tuple[int, float, bool, dict]:
        """Simulates a full turn by applying the agent's move (action, 0-8) followed by the opponent's move (opponent_action, 0-8). The agent plays first on its turn, then the opponent plays if the game is not terminated by the agent's move. If the opponent's move terminates the game, the opponent wins. Raises a ValueError if an action is invalid or the game is already finished. Returns a tuple: next_state (int, base-3 encoding), reward (float: 1.0 if agent wins, -1.0 if agent loses, 0.0 otherwise), done (bool), and info (dict with keys 'board', 'turn', 'winning_line'). The reward is calculated from the perspective of the agent (player X). If the game ends after the agent's move (e.g., agent wins), the opponent_action is ignored."""
        if self.is_terminated:
            raise ValueError('Game is already finished')
        if not 0 <= action < N_CELLS:
            raise ValueError(f'Invalid agent action index: {action}')
        if not 0 <= opponent_action < N_CELLS:
            raise ValueError(f'Invalid opponent action index: {opponent_action}')
        if self.turn == TURN_X:
            valid_moves = self.valid_actions()
            if action not in valid_moves:
                raise ValueError(f'Invalid agent action: {action}')
            self._apply_move(action, PLAYER_X)
            agent_win, agent_line = self._check_winner(self.board)
            if agent_win:
                self.is_terminated = True
                next_state = self._board_to_state(self.board)
                return (next_state, REWARD_WIN, True, {'board': self.board, 'turn': self.turn, 'winning_line': agent_line})
            if all((cell != EMPTY_CELL for cell in self.board)):
                self.is_terminated = True
                next_state = self._board_to_state(self.board)
                return (next_state, REWARD_NEUTRAL, True, {'board': self.board, 'turn': self.turn, 'winning_line': None})
            self.turn = TURN_O
            valid_moves = self.valid_actions()
            if opponent_action not in valid_moves:
                raise ValueError(f'Invalid opponent action: {opponent_action}')
            self._apply_move(opponent_action, PLAYER_O)
            opponent_win, opponent_line = self._check_winner(self.board)
            if opponent_win:
                self.is_terminated = True
                next_state = self._board_to_state(self.board)
                return (next_state, REWARD_LOSE, True, {'board': self.board, 'turn': self.turn, 'winning_line': opponent_line})
            if all((cell != EMPTY_CELL for cell in self.board)):
                self.is_terminated = True
                next_state = self._board_to_state(self.board)
                return (next_state, REWARD_NEUTRAL, True, {'board': self.board, 'turn': self.turn, 'winning_line': None})
            self.turn = TURN_X
        else:
            valid_moves = self.valid_actions()
            if opponent_action not in valid_moves:
                raise ValueError(f'Invalid opponent action: {opponent_action}')
            self._apply_move(opponent_action, PLAYER_O)
            opponent_win, opponent_line = self._check_winner(self.board)
            if opponent_win:
                self.is_terminated = True
                next_state = self._board_to_state(self.board)
                return (next_state, REWARD_LOSE, True, {'board': self.board, 'turn': self.turn, 'winning_line': opponent_line})
            if all((cell != EMPTY_CELL for cell in self.board)):
                self.is_terminated = True
                next_state = self._board_to_state(self.board)
                return (next_state, REWARD_NEUTRAL, True, {'board': self.board, 'turn': self.turn, 'winning_line': None})
            self.turn = TURN_X
            valid_moves = self.valid_actions()
            if action not in valid_moves:
                raise ValueError(f'Invalid agent action: {action}')
            self._apply_move(action, PLAYER_X)
            agent_win, agent_line = self._check_winner(self.board)
            if agent_win:
                self.is_terminated = True
                next_state = self._board_to_state(self.board)
                return (next_state, REWARD_WIN, True, {'board': self.board, 'turn': self.turn, 'winning_line': agent_line})
            self.turn = TURN_O
        next_state = self._board_to_state(self.board)
        return (next_state, REWARD_NEUTRAL, False, {'board': self.board, 'turn': self.turn, 'winning_line': None})

    def valid_actions(self) -> list[int]:
        """Returns a list of valid action indices (0-8) for the current player. The indices correspond to the empty cells on the board. If the game is already over, returns an empty list. This method reflects the state before the agent makes its move."""
        if self.is_terminated:
            return []
        return [i for i in range(N_CELLS) if self.board[i] == EMPTY_CELL]

    def _apply_move(self, action: int, player: int) -> None:
        self.board = self.board[:action] + (player,) + self.board[action + 1:]

    def _board_to_state(self, board: tuple[int, ...]) -> int:
        state = 0
        for i in range(N_CELLS):
            state = state * BASE + board[i]
        return state

    def _check_winner(self, board: tuple[int, ...]) -> tuple[bool, tuple[int, ...] | None]:
        for line in _WINNING_LINES:
            first, second, third = line
            if board[first] != EMPTY_CELL and board[first] == board[second] and (board[first] == board[third]):
                return (True, line)
        return (False, None)
