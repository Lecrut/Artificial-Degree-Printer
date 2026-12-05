"""Implements the Tic-Tac-Toe game environment, including state representation, move validation, and game outcome determination."""
BOARD_SIZE: int = 9
CELL_EMPTY: int = 0
PLAYER_X: int = 1
PLAYER_O: int = -1
REWARD_WIN: float = 1.0
REWARD_LOSS: float = -1.0
REWARD_DRAW: float = 0.0
REWARD_CONTINUED: float = 0.0
WIN_LINES: tuple[tuple[int, int, int], ...] = ((0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6))

class TicTacToeGame:
    """A finite state game environment for Tic-Tac-Toe supporting state management, move validation, and outcome tracking."""

    def __init__(self) -> None:
        self._board: tuple[int, ...] = tuple([CELL_EMPTY] * BOARD_SIZE)
        self._player: int = PLAYER_X
        self._winner: int = CELL_EMPTY
        self._done: bool = False

    def _check_winner(self) -> int:
        """Determines the winner of the game by checking all possible win lines."""
        for a, b, c in WIN_LINES:
            if self._board[a] != CELL_EMPTY and self._board[a] == self._board[b] and (self._board[a] == self._board[c]):
                return self._board[a]
        return CELL_EMPTY

    def reset(self) -> tuple[int, int, int, int]:
        """Resets the game to the initial state. Returns status, current player, winner, and move count."""
        self._board = tuple([CELL_EMPTY] * BOARD_SIZE)
        self._player = PLAYER_X
        self._winner = CELL_EMPTY
        self._done = False
        self._moves = 0
        status = 0
        return (status, self._player, self._winner, self._moves)

    def step(self, move: int) -> tuple[int, float, bool, bool, dict]:
        """Executes a move, returns (move, reward, done, terminated, info)."""
        if self._done:
            raise ValueError('Game is already terminal')
        if not isinstance(move, int) or move < CELL_EMPTY or move >= BOARD_SIZE:
            raise ValueError(f'Move {move} is out of range')
        if self._board[move] != CELL_EMPTY:
            raise ValueError(f'Move {move} is illegal (cell occupied)')
        board_list = list(self._board)
        board_list[move] = self._player
        self._board = tuple(board_list)
        self._moves += 1
        winner = self._check_winner()
        is_draw = all((cell != CELL_EMPTY for cell in self._board))
        if winner != CELL_EMPTY:
            self._winner = winner
            self._done = True
            reward = REWARD_WIN if winner == self._player else REWARD_LOSS
        elif is_draw:
            self._winner = CELL_EMPTY
            self._done = True
            reward = REWARD_DRAW
        else:
            self._player = self._player * PLAYER_O
            reward = REWARD_CONTINUED
        terminated = self._winner != CELL_EMPTY
        legal_moves = self.legal_moves()
        info: dict = {'legal_moves': legal_moves, 'board': self._board}
        return (move, reward, self._done, terminated, info)

    def is_terminal(self) -> bool:
        """Returns True if the game has ended (win, loss, or draw), False otherwise."""
        return self._done

    def legal_moves(self) -> list[int]:
        """Returns a list of integers (0-8) representing all valid move positions available to the current player. Returns an empty list if the game is terminal."""
        if self._done:
            return []
        return [i for i in range(BOARD_SIZE) if self._board[i] == CELL_EMPTY]

    def state_hash(self) -> str:
        """Returns a string representation of the current game state suitable for use as a Q-table key. The string consists of the board cells (0, 1, or -1) concatenated with commas, followed by a comma and the current player (1 or -1), e.g., '0,0,0,0,0,0,0,0,0,1'."""
        return ','.join(map(str, self._board)) + ',' + str(self._player)

    def get_player(self) -> int:
        """Returns the ID of the player whose turn it is to move: 1 for player 1 (X) or -1 for player 2 (O). Returns 0 if the game is terminal."""
        if self._done:
            return CELL_EMPTY
        return self._player

    def get_winner(self) -> int:
        """Returns the winner of the game: 1 if player 1 won, -1 if player 2 won, 0 if the game is ongoing or a draw occurred."""
        return self._winner
