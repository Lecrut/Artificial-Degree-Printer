"""Implements the finite-state Tic-Tac-Toe game environment with board management, move validation, and outcome detection."""
import random
BOARD_SIZE: int = 9
MIN_ACTION: int = 0
MAX_ACTION: int = 8
PLAYER_X: int = 1
PLAYER_O: int = 2
EMPTY: int = 0
DRAW: int = -1
REWARD_WIN: float = 1.0
REWARD_LOSS: float = -1.0
REWARD_DRAW: float = 0.0
WIN_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnvironment:
    """A wrapper for the finite-state Tic-Tac-Toe game supporting both training (with a random opponent) and evaluation (with a specified opponent type)."""
    board: tuple[int, ...]
    current_player: int
    done: bool
    opponent_type: str

    def __init__(self, opponent_type: str='random') -> None:
        """Initializes the environment with an empty board, current player 1, and opponent behavior."""
        self.opponent_type: str = opponent_type
        self.board: tuple[int, ...] = tuple((EMPTY for _ in range(BOARD_SIZE)))
        self.current_player: int = PLAYER_X
        self.done: bool = False

    def reset(self) -> tuple[int, ...]:
        """Resets the board to a blank state, sets the current player to 1, and returns the initial board state as a tuple of nine integers (0 for empty)."""
        self.board = tuple((EMPTY for _ in range(BOARD_SIZE)))
        self.current_player = PLAYER_X
        self.done = False
        return self.board

    def step(self, action: int) -> tuple[tuple[int, ...], float, bool, dict]:
        """Executes the given action for the current player and advances the game state."""
        info: dict = {'valid': False, 'winner': EMPTY, 'legal_actions': []}
        if self.done or not MIN_ACTION <= action <= MAX_ACTION or self.board[action] != EMPTY:
            info['legal_actions'] = []
            return (self.board, REWARD_DRAW, self.done, info)
        board_list = list(self.board)
        board_list[action] = self.current_player
        self.board = tuple(board_list)
        info['valid'] = True
        winner = self.check_winner()
        if winner != EMPTY:
            self.done = True
            if winner == PLAYER_X:
                reward = REWARD_WIN
            elif winner == PLAYER_O:
                reward = REWARD_LOSS
            else:
                reward = REWARD_DRAW
            info['winner'] = winner
            info['legal_actions'] = []
            return (self.board, reward, self.done, info)
        if self.opponent_type == 'random':
            self.current_player = PLAYER_O
            valid_moves = self.get_valid_actions()
            if not valid_moves:
                self.done = True
                info['winner'] = DRAW
                info['legal_actions'] = []
                return (self.board, REWARD_DRAW, self.done, info)
            opp_action = random.choice(valid_moves)
            board_list = list(self.board)
            board_list[opp_action] = PLAYER_O
            self.board = tuple(board_list)
            winner = self.check_winner()
            if winner != EMPTY:
                self.done = True
                if winner == PLAYER_X:
                    reward = REWARD_WIN
                elif winner == PLAYER_O:
                    reward = REWARD_LOSS
                else:
                    reward = REWARD_DRAW
                info['winner'] = winner
                info['legal_actions'] = []
                return (self.board, reward, self.done, info)
            self.current_player = PLAYER_X
            info['legal_actions'] = self.get_valid_actions()
            return (self.board, REWARD_DRAW, self.done, info)
        else:
            self.current_player = PLAYER_O
            info['legal_actions'] = self.get_valid_actions()
            return (self.board, REWARD_DRAW, self.done, info)

    def get_valid_actions(self) -> list[int]:
        """Returns a list of valid move indices (0-8) for the current player."""
        return [i for i in range(BOARD_SIZE) if self.board[i] == EMPTY]

    def check_winner(self) -> int:
        """Checks the board for a winning pattern or draw. Returns 1 if player 1 wins, 2 if player 2 wins, 0 if the game is not finished, or -1 if it is a draw."""
        for line in WIN_LINES:
            a, b, c = line
            if self.board[a] == self.board[b] == self.board[c] != EMPTY:
                return self.board[a]
        if EMPTY not in self.board:
            return DRAW
        return EMPTY
