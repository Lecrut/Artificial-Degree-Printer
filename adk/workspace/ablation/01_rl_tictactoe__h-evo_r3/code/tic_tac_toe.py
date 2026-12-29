"""Encapsulates the tic-tac-toe game rules: board representation, legal move computation, move application, terminal-state detection, win/draw/loss reward assignment, all independent of any learning algorithm or external agent."""
import random
EMPTY: int = 0
PLAYER_X: int = 1
PLAYER_O: int = 2
N_CELLS: int = 9
WIN_REWARD: float = 1.0
DRAW_REWARD: float = 0.0
LOSS_REWARD: float = -1.0
WINNING_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]
INITIAL_BOARD: tuple[int, ...] = (0, 0, 0, 0, 0, 0, 0, 0, 0)

class Game:
    """A 3x3 tic-tac-toe game instance that tracks board state, current player, terminal status and reward. The board is stored internally as a flat tuple of 9 integers (indices 0-8, row-major). Actions are integer cell indices 0-8; a player may only place their symbol on a cell that is currently EMPTY. X (PLAYER_X, 1) and O (PLAYER_O, 2) alternate turns; X always moves first after reset. After every applied move the game checks for a winner or draw and updates terminal status and reward accordingly. The Game does not contain an opponent; callers drive both sides explicitly."""
    _board: tuple[int, ...]
    _current_player: int
    _terminal: bool
    _reward: float

    def __init__(self) -> None:
        """Constructs a new Game instance with no arguments. The board is initialised to all EMPTY cells (9 zeros), _current_player is set to PLAYER_X (1), _terminal is False and _reward is 0.0. Calling this constructor does not start a game loop; the caller drives turns by selecting actions for each side and passing them to step."""
        self._board: tuple[int, ...] = INITIAL_BOARD
        self._current_player: int = PLAYER_X
        self._terminal: bool = False
        self._reward: float = 0.0

    def reset(self) -> None:
        """Resets the board to the empty initial state (all cells EMPTY), sets _current_player to PLAYER_X (1), _terminal to False and _reward to 0.0. After reset, legal_moves() returns all 9 cell indices [0, 1, 2, 3, 4, 5, 6, 7, 8]. Calling reset on a fresh game has no additional effect."""
        self._board = INITIAL_BOARD
        self._current_player = PLAYER_X
        self._terminal = False
        self._reward = 0.0

    def step(self, action: int) -> tuple[tuple[int, ...], float, bool, dict]:
        """Places the symbol of the current player (_current_player) on the cell indicated by action (int, 0-8), then switches the turn to the other player and returns a 4-tuple (next_board, reward, done, info) following the Gymnasium convention. next_board is the board state after the move as a flat tuple of 9 ints. reward is a float from the perspective of PLAYER_X: WIN_REWARD (1.0) if X has won, LOSS_REWARD (-1.0) if O has won, DRAW_REWARD (0.0) if the board is full with no winner, or 0.0 if the game is not yet terminal. done is True if the game is terminal (win or draw), False otherwise. info is an empty dict (reserved for future extensions). Raises ValueError if the game is already terminal or if action is not in legal_moves(). After step, the internal _current_player has been switched to the other player."""
        if self._terminal:
            raise ValueError('Cannot step: the game is already terminal.')
        legal = self.legal_moves()
        if action not in legal:
            raise ValueError(f'Illegal action {action}: not in legal moves {legal}.')
        mover = self._current_player
        board_list = list(self._board)
        board_list[action] = mover
        new_board = tuple(board_list)
        self._board = new_board
        if _check_winner(new_board, mover):
            if mover == PLAYER_X:
                self._reward = WIN_REWARD
            else:
                self._reward = LOSS_REWARD
            self._terminal = True
        elif _is_draw(new_board):
            self._reward = DRAW_REWARD
            self._terminal = True
        else:
            self._reward = 0.0
        self._current_player = PLAYER_O if mover == PLAYER_X else PLAYER_X
        return (new_board, self._reward, self._terminal, {})

    def apply_move(self, player: int, action: int) -> None:
        """Places the symbol for the given player on the cell indicated by action (int, 0-8). player must be PLAYER_X (1) or PLAYER_O (2). Raises ValueError if the game is already terminal, if action is not in legal_moves() (out of range or cell already occupied), or if it is not the given player's turn (_current_player != player). On success, places the player's symbol on the cell, then checks for a winner (via _check_winner) or draw (via _is_draw) and updates _terminal and _reward accordingly. If terminal: _reward is WIN_REWARD (1.0) if X won, LOSS_REWARD (-1.0) if O won, DRAW_REWARD (0.0) if draw. If not terminal: _reward is 0.0. Switches _current_player to the other player. Returns None."""
        if self._terminal:
            raise ValueError('Cannot apply_move: the game is already terminal.')
        if self._current_player != player:
            raise ValueError(f"Not {player}'s turn: current player is {self._current_player}.")
        legal = self.legal_moves()
        if action not in legal:
            raise ValueError(f'Illegal action {action}: not in legal moves {legal}.')
        board_list = list(self._board)
        board_list[action] = player
        new_board = tuple(board_list)
        self._board = new_board
        if _check_winner(new_board, player):
            if player == PLAYER_X:
                self._reward = WIN_REWARD
            else:
                self._reward = LOSS_REWARD
            self._terminal = True
        elif _is_draw(new_board):
            self._reward = DRAW_REWARD
            self._terminal = True
        else:
            self._reward = 0.0
        self._current_player = PLAYER_O if player == PLAYER_X else PLAYER_X

    def select_random_action(self, rng: random.Random) -> int:
        """If the game is not terminal and _current_player is PLAYER_O (2), selects a uniformly random cell from legal_moves() using rng (a random.Random instance) and calls apply_move(PLAYER_O, chosen_action). Returns the chosen action (int, 0-8). If the game is terminal or _current_player is PLAYER_X (1), returns -1 (sentinel) and the state is unchanged. The caller supplies the RNG so that determinism is controlled externally."""
        if self._terminal or self._current_player != PLAYER_O:
            return -1
        moves = [i for i in range(N_CELLS) if self._board[i] == EMPTY]
        if not moves:
            return -1
        chosen = moves[rng.randrange(len(moves))]
        self.apply_move(PLAYER_O, chosen)
        return chosen

    def legal_moves(self) -> list[int]:
        """Returns a sorted list of integer indices (0-8) of all cells on the board that are currently EMPTY. Returns an empty list if the board is full or the game is terminal. The returned list is a new list each call; mutating it does not affect the game state."""
        if self._terminal:
            return []
        return [i for i in range(N_CELLS) if self._board[i] == EMPTY]

    def is_terminal(self) -> bool:
        """Returns True if the game has ended (one player has three in a row, or the board is full — a draw). Returns False otherwise. Once True, no further step or apply_move calls will change the state."""
        return self._terminal

    def reward(self) -> float:
        """Returns the reward of the current game state from the perspective of PLAYER_X. Returns WIN_REWARD (1.0) if X has won, LOSS_REWARD (-1.0) if O has won, DRAW_REWARD (0.0) if the game is a draw, or 0.0 if the game is not yet terminal. Only meaningful after is_terminal() returns True; before any terminal state this returns 0.0."""
        return self._reward

    def board(self) -> tuple[int, ...]:
        """Returns the current board as a flat tuple of 9 integers in row-major order (index = row*3 + col). Each element is EMPTY (0), PLAYER_X (1) or PLAYER_O (2). The returned tuple is immutable; the caller cannot modify the game's internal state through it. On a fresh game or after reset(), all elements are 0."""
        return self._board

    def current_player(self) -> int:
        """Returns the integer identifying whose turn it is: PLAYER_X (1) or PLAYER_O (2). After reset() this is PLAYER_X (1). After each step or apply_move it alternates. When the game is terminal the value reflects the player whose turn would be next but is not changed further."""
        return self._current_player

def _check_winner(board: tuple[int, ...], player: int) -> bool:
    """Returns True if the given player occupies all three cells of any winning line (as defined by WINNING_LINES); False otherwise. Pure function, no side effects. board must be a 9-element tuple of ints; player must be PLAYER_X or PLAYER_O. An empty board (all EMPTY) always returns False."""
    for a, b, c in WINNING_LINES:
        if board[a] == player and board[b] == player and (board[c] == player):
            return True
    return False

def _is_draw(board: tuple[int, ...]) -> bool:
    """Returns True if the board is full (no cell equals EMPTY) and no player has a winning line; False otherwise. Pure function, no side effects. A board with a winner returns False even if it is full."""
    if any((cell == EMPTY for cell in board)):
        return False
    if _check_winner(board, PLAYER_X) or _check_winner(board, PLAYER_O):
        return False
    return True
