"""Encapsulates the tic-tac-toe game as a self-contained environment with board representation, legal-move enumeration, move application, terminal-state detection, reward assignment, and a canonical string key for each board position."""
BOARD_SIZE: int = 3
NUM_CELLS: int = 9
EMPTY: int = 0
PLAYER: int = 1
OPPONENT: int = -1
REWARD_WIN: int = 1
REWARD_LOSS: int = -1
REWARD_DRAW: int = 0

class TicTacToe:
    """Tic-tac-toe environment where the agent plays as PLAYER (1) against a fixed OPPONENT (-1); the opponent's moves are placed by the caller (e.g. a RandomAgent) via step, and the environment alternates turns internally. Each instance maintains independent state."""
    board: list[int]
    current_player: int
    terminal: bool
    last_reward: int

    def __init__(self) -> None:
        """Initialises a new TicTacToe instance with independent state: sets self.board to a fresh list of NUM_CELLS elements all equal to EMPTY (0), self.current_player to PLAYER (1), self.terminal to False, and self.last_reward to 0. Each TicTacToe instance created via this constructor has its own board and state, so two instances do not interfere with each other."""
        self.board: list[int] = [EMPTY] * NUM_CELLS
        self.current_player: int = PLAYER
        self.terminal: bool = False
        self.last_reward: int = 0

    def reset(self) -> int:
        """Resets the board to all-empty (all cells equal EMPTY==0), sets current_player to PLAYER, sets terminal to False, sets last_reward to 0, and returns PLAYER (1) as the starting player. After reset the game is ready for a new episode."""
        self.board = [EMPTY] * NUM_CELLS
        self.current_player = PLAYER
        self.terminal = False
        self.last_reward = 0
        return PLAYER

    def legal_moves(self) -> list[int]:
        """Returns a sorted list of integer cell indices (0–8) whose board value is EMPTY. The list is empty if the game is terminal (all cells filled or a player has won). Indices correspond to positions in the flat board list (row-major: index = row*3 + col)."""
        if self.terminal:
            return []
        return [i for i in range(NUM_CELLS) if self.board[i] == EMPTY]

    def step(self, action: int) -> tuple[str, int, bool, None]:
        """Places current_player's mark at cell index action (must be a legal move), then checks whether the game has reached a terminal state (win for either player or all cells filled). If terminal, sets self.terminal to True, computes self.last_reward from the perspective of PLAYER (REWARD_WIN if PLAYER wins, REWARD_LOSS if OPPONENT wins, REWARD_DRAW if draw), and returns (state_key_str, last_reward, terminal, None). If not terminal, switches current_player to the other player, keeps last_reward at 0, and returns (state_key_str, 0, False, None). The fourth element is a placeholder for potential extra info. Raises ValueError if action is not in legal_moves() or if the game is already terminal."""
        if self.terminal:
            raise ValueError('Game is already terminal; cannot take a step.')
        if action not in self.legal_moves():
            raise ValueError(f'Action {action} is not a legal move.')
        self.board[action] = self.current_player
        winner = _check_winner(self.board)
        if winner is not None:
            self.terminal = True
            if winner == PLAYER:
                self.last_reward = REWARD_WIN
            elif winner == OPPONENT:
                self.last_reward = REWARD_LOSS
            else:
                self.last_reward = REWARD_DRAW
        elif EMPTY not in self.board:
            self.terminal = True
            self.last_reward = REWARD_DRAW
        else:
            self.last_reward = 0
            self.current_player = -self.current_player
        return (self.state_key(), self.last_reward, self.terminal, None)

    def is_terminal(self) -> bool:
        """Returns True if the game has ended — either a player has won (three in a row, column, or diagonal) or all nine cells are occupied (draw). Returns False otherwise. This flag is set by step() and cleared by reset()."""
        return self.terminal

    def reward(self, player: int) -> int:
        """Returns the terminal reward for the given player. If the game is not terminal, raises RuntimeError. If player == PLAYER: returns REWARD_WIN (1) if PLAYER won, REWARD_LOSS (-1) if OPPONENT won, REWARD_DRAW (0) if draw. If player == OPPONENT: returns the mirror value. For any other player value, raises ValueError."""
        if not self.terminal:
            raise RuntimeError('Game is not terminal; cannot query reward.')
        if player == PLAYER:
            return self.last_reward
        elif player == OPPONENT:
            return -self.last_reward
        else:
            raise ValueError(f'Invalid player value: {player}')

    def state_key(self) -> str:
        """Returns a canonical string representation of the current board as nine characters: '0' for EMPTY, 'X' for PLAYER, 'O' for OPPONENT, concatenated in row-major order (index 0 to 8). The resulting string has length 9 and is used as the dictionary key in the Q-table, so the same board configuration always produces the same string regardless of how it was reached."""
        _CELL_CHARS: dict[int, str] = {EMPTY: '0', PLAYER: 'X', OPPONENT: 'O'}
        return ''.join((_CELL_CHARS[cell] for cell in self.board))

def _check_winner(board: list[int]) -> int | None:
    """Returns PLAYER (1) or OPPONENT (-1) if that player has three in a row, column, or diagonal; returns None otherwise."""
    for r in range(BOARD_SIZE):
        if board[r * BOARD_SIZE] != EMPTY and board[r * BOARD_SIZE] == board[r * BOARD_SIZE + 1] == board[r * BOARD_SIZE + 2]:
            return board[r * BOARD_SIZE]
    for c in range(BOARD_SIZE):
        if board[c] != EMPTY and board[c] == board[c + BOARD_SIZE] == board[c + 2 * BOARD_SIZE]:
            return board[c]
    if board[0] != EMPTY and board[0] == board[4] == board[8]:
        return board[0]
    if board[2] != EMPTY and board[2] == board[4] == board[6]:
        return board[2]
    return None
