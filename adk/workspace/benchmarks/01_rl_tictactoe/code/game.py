"""Encapsulates tic-tac-toe game rules, board representation, legal-move generation, and game-outcome detection as a self-contained game environment."""
from __future__ import annotations
from random import Random
from typing import List, Tuple, Optional, Dict
REWARD_WIN: float = 1.0
REWARD_LOSS: float = -1.0
REWARD_DRAW: float = 0.5
BOARD_SIZE: int = 3
EMPTY_CELL: str = '.'
PLAYER_X: str = 'X'
PLAYER_O: str = 'O'
CELLS: int = 9
WINNING_LINES: List[Tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeGame:
    """A 3x3 tic-tac-toe environment that manages board state, turn alternation, legal-move generation, terminal detection, and reward computation from a single-agent perspective (PLAYER_X)."""
    board: tuple[str, ...]
    current_player: str
    _rng: Random

    def __init__(self, seed: int):
        """Initializes the game with the given random seed for reproducibility. The board is reset to all EMPTY_CELL and current_player is set to PLAYER_X. Two calls with the same seed produce identical sequences of random decisions during the game (used for random-agent opponent moves)."""
        self._rng = Random(seed)
        self.board = tuple((EMPTY_CELL for _ in range(CELLS)))
        self.current_player = PLAYER_X

    def reset(self) -> dict[str, object]:
        """Resets the board to all EMPTY_CELL, sets current_player to PLAYER_X, and returns a dict with key 'observation' (value: tuple[str, ...] of 9 cells, row-major, each cell one of '.', 'X', 'O'). Calling reset on a fresh game is valid and idempotent."""
        self.board = tuple((EMPTY_CELL for _ in range(CELLS)))
        self.current_player = PLAYER_X
        return {'observation': self.board}

    def legal_actions(self) -> list[int]:
        """Returns a sorted list of integer indices (0–8) of all cells currently equal to EMPTY_CELL. Returns an empty list if the board is full. The list is never empty on a non-terminal board."""
        return [i for i, cell in enumerate(self.board) if cell == EMPTY_CELL]

    def step(self, action: int) -> dict[str, object]:
        """Places the current player's symbol at position `action` (0–8), then alternates current_player. If the opponent (PLAYER_O) is the new current player and the game is not terminal, the opponent automatically makes one random legal move using the internal Random instance. Returns a dict with keys: 'observation' (tuple[str, ...] — board snapshot after all moves), 'reward' (float — non-zero only if the game just ended from PLAYER_X's perspective: REWARD_WIN if X wins, REWARD_LOSS if O wins, REWARD_DRAW if draw; 0.0 otherwise), 'done' (bool — True if the game is terminal after all moves), 'info' (dict with key 'x_action' value int and 'o_action' value Optional[int], where o_action is None if the game ended before O moved). Raises ValueError if action is not in legal_actions()."""
        if action not in self.legal_actions():
            raise ValueError(f'Illegal action: {action}')
        x_action: int = action
        board_list = list(self.board)
        board_list[action] = self.current_player
        self.board = tuple(board_list)
        self.current_player = PLAYER_O if self.current_player == PLAYER_X else PLAYER_X
        o_action: Optional[int] = None
        if not self.is_terminal():
            legal = self.legal_actions()
            o_action = self._rng.choice(legal)
            board_list = list(self.board)
            board_list[o_action] = PLAYER_O
            self.board = tuple(board_list)
            self.current_player = PLAYER_X
        done = self.is_terminal()
        r = self.reward() if done else 0.0
        return {'observation': self.board, 'reward': r, 'done': done, 'info': {'x_action': x_action, 'o_action': o_action}}

    def is_terminal(self) -> bool:
        """Returns True if the current board represents a finished game: either a player has formed a winning line (three in a row/column/diagonal) or the board is completely full (draw). Returns False otherwise."""
        for a, b, c in WINNING_LINES:
            if self.board[a] != EMPTY_CELL and self.board[a] == self.board[b] == self.board[c]:
                return True
        return EMPTY_CELL not in self.board

    def reward(self) -> float:
        """Returns the reward for the current terminal board state from PLAYER_X's perspective: REWARD_WIN if X has a winning line, REWARD_LOSS if O has a winning line, REWARD_DRAW if the board is full with no winner. Returns 0.0 if the game is not terminal. Must be called after step() when the returned 'done' is True to confirm the reward, or may be queried independently."""
        for a, b, c in WINNING_LINES:
            if self.board[a] != EMPTY_CELL and self.board[a] == self.board[b] == self.board[c]:
                return REWARD_WIN if self.board[a] == PLAYER_X else REWARD_LOSS
        if EMPTY_CELL not in self.board:
            return REWARD_DRAW
        return 0.0
