"""Implement the Tic-Tac-Toe game environment with a 9-cell board, string state key, legal-move computation, terminal detection, reward assignment from the Q-learning player's ('X') perspective, and optional symmetry-based state canonicalisation."""
from typing import Optional
from parameters import REWARD_WIN, REWARD_LOSS, REWARD_DRAW
BOARD_SIZE: int = 3
CELL_EMPTY: str = '.'
CELL_PLAYER: str = 'X'
CELL_OPPONENT: str = 'O'

class TicTacToeGame:
    """Tic-Tac-Toe game environment where the player ('X') always moves first and the opponent ('O') moves second; rewards are always from 'X's perspective; supports optional symmetry-based canonicalisation of state keys to reduce Q-table size."""
    board: list[str]
    current_turn: str
    game_over: bool
    player_symbol: str
    opponent_symbol: str
    use_symmetry: bool
    _winning_lines: list[tuple[int, ...]]

    def __init__(self, use_symmetry: bool):
        """Create a new TicTacToeGame. The player always moves first ('X'). use_symmetry: when True, state_key() returns the lexicographically smallest canonical form among all 8 symmetry transforms (4 rotations × identity/reflection) of the current board, reducing the Q-table size for symmetric positions; when False, state_key() returns the raw board string. The 8 transforms are: identity, 90°-CW, 180°, 270°-CW, horizontal-flip, then those four flipped. _winning_lines is initialised to all 8 lines (3 rows, 3 columns, 2 diagonals) as tuples of flat cell indices in [0, 8]. Initialises the board as empty; call reset() to play."""
        self.use_symmetry = use_symmetry
        self.player_symbol = CELL_PLAYER
        self.opponent_symbol = CELL_OPPONENT
        self.board: list[str] = [CELL_EMPTY] * (BOARD_SIZE * BOARD_SIZE)
        self.current_turn: str = self.player_symbol
        self.game_over: bool = False
        self._winning_lines: list[tuple[int, ...]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

    def reset(self) -> None:
        """Reset the board to the initial empty state: all 9 cells set to CELL_EMPTY ('.'), current_turn set to player_symbol ('X'), game_over set to False. After reset, legal_actions() returns all 9 actions [0..8] and state_key() returns a string of nine '.' characters (or their canonical form)."""
        self.board = [CELL_EMPTY] * (BOARD_SIZE * BOARD_SIZE)
        self.current_turn = self.player_symbol
        self.game_over = False

    def legal_actions(self) -> list[int]:
        """Return a sorted list of flat indices (int in [0, 8]) for every empty cell on the board. Returns an empty list when the game is terminal (game_over is True). Returns [0, 1, 2, 3, 4, 5, 6, 7, 8] after reset. The list is always sorted in ascending order."""
        if self.game_over:
            return []
        return [i for i, cell in enumerate(self.board) if cell == CELL_EMPTY]

    def step(self, action: int) -> tuple[bool, float, bool]:
        """Place the current player's symbol at the given flat action index (0–8) and advance the turn. Precondition: action must be in legal_actions(); raises ValueError if the game is already over or action is not a legal move. After placing the symbol, check whether the current player has formed any of the 8 winning lines (3 rows, 3 cols, 2 diagonals) to set game_over=True; if the board is full and no winner exists, also set game_over=True (draw). current_turn is flipped after each call (X↔O). Returns (terminal, reward, player_won). terminal is True when game_over becomes True after this move, False otherwise. reward is always from the player X's perspective: REWARD_WIN (1.0) when player X has won (regardless of which symbol just moved), REWARD_LOSS (-1.0) when player O has won, REWARD_DRAW (0.5) when the game ended in a draw (board full, no winner), and 0.0 when the game continues (not terminal). player_won is True if and only if player X ('X') has won, regardless of which symbol just moved; it is False otherwise. The trainer calls step for both players and uses the returned reward directly for Q-learning update without any sign adjustment, because the reward is fixed to X's perspective."""
        if self.game_over:
            raise ValueError('Cannot step: the game is already over.')
        if action < 0 or action >= len(self.board) or self.board[action] != CELL_EMPTY:
            raise ValueError(f'Invalid action {action}: not a legal move.')
        self.board[action] = self.current_turn
        current_player_won = any((all((self.board[i] == self.current_turn for i in line)) for line in self._winning_lines))
        board_full = all((cell != CELL_EMPTY for cell in self.board))
        if current_player_won or board_full:
            self.game_over = True
        self.current_turn = self.opponent_symbol if self.current_turn == self.player_symbol else self.player_symbol
        terminal = self.game_over
        if not terminal:
            return (False, 0.0, False)
        player_won = any((all((self.board[i] == self.player_symbol for i in line)) for line in self._winning_lines))
        if player_won:
            reward = REWARD_WIN
        elif current_player_won:
            reward = REWARD_LOSS
        else:
            reward = REWARD_DRAW
        return (terminal, reward, player_won)

    def is_terminal(self) -> bool:
        """Return True if the game has ended (a win has been detected or the board is full → draw), False otherwise. Mirrors the internal game_over flag. After reset() returns False; after a winning or drawing step returns True."""
        return self.game_over

    def state_key(self) -> str:
        """Return a string representation of the current board state, always from the player's ('X') perspective. The string length equals 9. When use_symmetry is False: the raw board string where each character is CELL_EMPTY ('.'), CELL_PLAYER ('X'), or CELL_OPPONENT ('O'), read in row-major order (index = row*3 + col). When use_symmetry is True: the lexicographically smallest string among all 8 symmetry transforms of the raw board string (identity, 90°-CW, 180°, 270°-CW rotations of the raw board, and each of those four applied to the horizontal mirror of the raw board). Two boards that are rotations or reflections of each other produce the same state_key when use_symmetry is True. The state_key is suitable as a dictionary key for the Q-table."""
        raw = ''.join(self.board)
        if not self.use_symmetry:
            return raw
        size = BOARD_SIZE
        grid = [list(raw[r * size:(r + 1) * size]) for r in range(size)]
        mirror = ''.join((''.join(row[::-1]) for row in grid))
        candidates: list[str] = []
        for b in (raw, mirror):
            cur = b
            for _ in range(4):
                candidates.append(cur)
                cur = ''.join((cur[(size - 1 - c) * size + r] for r in range(size) for c in range(size)))
        return min(candidates)
