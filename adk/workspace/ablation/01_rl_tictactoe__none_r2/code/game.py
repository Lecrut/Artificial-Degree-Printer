"""Implement the tic-tac-toe game as a self-contained environment with state encoding, action validation, step and reset logic, and win/draw/loss detection."""
import numpy as np
EMPTY: int = 0
X: int = 1
O: int = 2
N_CELLS: int = 9
N_ACTIONS: int = 9
N_STATES: int = 5890

class TicTacToeEnv:
    """Tic-tac-toe environment following the gymnasium API: X is the learning agent, O is the opponent. The board is a list of 9 ints (index 0-8, row-major). Actions are cell indices 0-8. reset() returns (observation, info) where observation is an int encoding the empty board and info contains legal_actions. step(action) returns (observation, reward, terminated, truncated, info) where observation and info follow the same key conventions."""
    player: int
    opponent: int
    board: list[int]
    _rng: np.random.Generator

    def __init__(self, player: int=X, opponent: int=O):
        """Create the environment with the learning agent (player) and the opponent. Both are cell markers: X=1 or O=2. The board is not initialized until reset() is called. Stores the random number generator for opponent move simulation."""
        self.player = player
        self.opponent = opponent
        self.board = []
        self._rng = np.random.default_rng()

    def reset(self, seed: int | None=None, options: dict | None=None) -> tuple[int, dict]:
        """Reset the board to all-empty and return (observation, info). observation is an int encoding the empty board via encode_state. info is a dict with key 'legal_actions' mapping to a list[int] of all 9 cell indices (the board is empty). If seed is not None, the internal RNG is seeded with it for reproducibility. Returns the same observation for the same seed."""
        if seed is not None:
            self._rng = np.random.default_rng(seed)
        self.board = [EMPTY] * N_CELLS
        observation = encode_state(self.board)
        info: dict = {'legal_actions': list(range(N_CELLS))}
        return (observation, info)

    def step(self, action: int) -> tuple[int, float, bool, bool, dict]:
        """Apply the player's action on the current board, then simulate the opponent's move (randomly among legal cells). Returns a 5-tuple: (observation, reward, terminated, truncated, info). observation is the int encoding of the board after both moves. reward is a float: positive if the player wins, negative if the player loses, 0.0 for a draw (values come from parameters WIN_REWARD, LOSS_REWARD, DRAW_REWARD). terminated is True if the game ended (win or draw after both moves), False otherwise. truncated is always False. info is a dict with keys: 'legal_actions' (list[int], legal cells for the next step), 'player_move' (int, the action just played), 'opponent_move' (int, the opponent's random move), 'winner' (int or None, the winning marker), 'player_won' (bool), 'opponent_won' (bool), 'is_draw' (bool). Raises ValueError if the action is not in the legal_actions list returned by the last reset() or step() info."""
        from parameters import WIN_REWARD, LOSS_REWARD, DRAW_REWARD
        legal = [i for i in range(N_CELLS) if self.board[i] == EMPTY]
        if action not in legal:
            raise ValueError(f'Invalid action {action}: cell is already occupied or out of range')
        self.board[action] = self.player
        player_move = action
        winner_after_player = self.check_winner(self.board)
        if winner_after_player is not None:
            observation = encode_state(self.board)
            player_won = winner_after_player == self.player
            opponent_won = winner_after_player == self.opponent
            reward = float(WIN_REWARD if player_won else LOSS_REWARD)
            info: dict = {'legal_actions': [], 'player_move': player_move, 'opponent_move': action, 'winner': winner_after_player, 'player_won': player_won, 'opponent_won': opponent_won, 'is_draw': False}
            return (observation, reward, True, False, info)
        remaining = [i for i in range(N_CELLS) if self.board[i] == EMPTY]
        if not remaining:
            observation = encode_state(self.board)
            info = {'legal_actions': [], 'player_move': player_move, 'opponent_move': action, 'winner': None, 'player_won': False, 'opponent_won': False, 'is_draw': True}
            return (observation, float(DRAW_REWARD), True, False, info)
        opponent_move = int(self._rng.choice(remaining))
        self.board[opponent_move] = self.opponent
        winner = self.check_winner(self.board)
        player_won = winner == self.player
        opponent_won = winner == self.opponent
        is_draw = winner is None and all((c != EMPTY for c in self.board))
        if player_won:
            reward = float(WIN_REWARD)
        elif opponent_won:
            reward = float(LOSS_REWARD)
        else:
            reward = float(DRAW_REWARD)
        next_legal = [i for i in range(N_CELLS) if self.board[i] == EMPTY]
        terminated = winner is not None or is_draw
        observation = encode_state(self.board)
        info = {'legal_actions': next_legal, 'player_move': player_move, 'opponent_move': opponent_move, 'winner': winner, 'player_won': player_won, 'opponent_won': opponent_won, 'is_draw': is_draw}
        return (observation, reward, terminated, False, info)

    def n_states(self) -> int:
        """Return the number of legal (reachable) board configurations. This is the size of the Q-table the Q-Learning agent needs. Returns a positive int."""
        return compute_n_states()

    def n_actions(self) -> int:
        """Return the number of possible actions (9, one per cell). The Q-table has shape (n_states(), n_actions()). Returns 9."""
        return N_ACTIONS

    def encode_state(self, board: list[int]) -> int:
        """Instance method delegating to the module-level encode_state function. Encodes a board (list of 9 ints, each 0, 1, or 2) into a unique integer index in [0, n_states()). Returns the integer encoding."""
        return encode_state(board)

    def legal_actions(self) -> list[int]:
        """Return the list of legal action indices (cells that are still empty on the current board). Returns a non-empty list if there are still empty cells on the board; returns an empty list when the board is completely full."""
        if not self.board:
            return list(range(N_CELLS))
        if self.is_terminal():
            return []
        return [i for i in range(N_CELLS) if self.board[i] == EMPTY]

    def render(self) -> str:
        """Return a human-readable string representation of the current board, showing X, O, and '.' for empty cells in a 3x3 grid separated by dividers. Useful for debugging and thesis illustration."""
        _SYMBOLS: dict[int, str] = {EMPTY: '.', X: 'X', O: 'O'}
        divider: str = '---+---+---'
        rows: list[str] = []
        for r in range(3):
            cells: list[str] = []
            for c in range(3):
                cells.append(_SYMBOLS[self.board[r * 3 + c]])
            rows.append(' {} | {} | {} '.format(cells[0], cells[1], cells[2]))
        return '\n'.join([rows[0], divider, rows[1], divider, rows[2]])

    def check_winner(self, board: list[int] | None=None) -> int | None:
        """Check whether any player has won on the given board (or the current board if None). Returns the winning marker (X=1 or O=2) if there is a winner, None otherwise. Checks all 8 winning lines: 3 rows, 3 columns, 2 diagonals."""
        if board is None:
            board = self.board
        for a, b, c in _WINNING_LINES:
            if board[a] != EMPTY and board[a] == board[b] == board[c]:
                return board[a]
        return None

    def is_terminal(self) -> bool:
        """Return True if the current board represents a terminal state (either a player has won or the board is full / draw). Returns False if the game can continue."""
        if self.check_winner(self.board) is not None:
            return True
        return all((c != EMPTY for c in self.board))

def encode_state(board: list[int]) -> int:
    """Encode a board represented as a list of 9 ints (each 0, 1, or 2) into a unique integer index in the range [0, N_STATES). Uses a mixed-radix encoding where each cell has base 3 (cell i contributes board[i] * 3^i). Returns the integer encoding. The mapping is deterministic: the same board always yields the same index."""
    result: int = 0
    for i in range(N_CELLS):
        result += board[i] * 3 ** i
    return result

def compute_n_states() -> int:
    """Compute the total number of legal (reachable) tic-tac-toe board configurations. A board is reachable if X pieces >= O pieces, X pieces <= O pieces + 1, and not both players have at least one winning line. Returns a positive int."""
    count = 0
    for combo in range(3 ** N_CELLS):
        board = [combo // 3 ** i % 3 for i in range(N_CELLS)]
        x_count = board.count(X)
        o_count = board.count(O)
        if not o_count <= x_count <= o_count + 1:
            continue
        x_wins = 0
        o_wins = 0
        for a, b, c in _WINNING_LINES:
            if board[a] == board[b] == board[c] and board[a] != EMPTY:
                if board[a] == X:
                    x_wins += 1
                else:
                    o_wins += 1
        if x_wins > 0 and o_wins > 0:
            continue
        count += 1
    return count
_WINNING_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
