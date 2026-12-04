"""Implementuje grę w kółko i krzyżyk jako środowisko z interfejsem środowiskowym, zwracając stan, nagrodę i informację o zakończeniu gry."""
from academic_blueprint.parameters import REWARD_WIN, REWARD_LOSS, REWARD_DRAW
BOARD_SIZE: int = 3
NUM_CELLS: int = BOARD_SIZE ** 2
PLAYER_X_ID: int = 0
PLAYER_O_ID: int = 1
PLAYER_X_MARK: int = 1
PLAYER_O_MARK: int = 2
EMPTY_CELL: int = 0
_WINNING_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnv:
    """Środowisko symulujące grę w kółko i krzyżyk dla dwóch graczy, zwracające informacje o stanie gry, nagrodzie i statusie zakończenia."""
    board: tuple[int, ...]
    current_player: int
    game_over: bool

    def _check_winner(self) -> int | None:
        """Sprawdza, czy na planszy jest zwycięzca, zwraca znak zwycięzcy lub None."""
        for line in _WINNING_LINES:
            a, b, c = line
            if self.board[a] != EMPTY_CELL and self.board[a] == self.board[b] and (self.board[b] == self.board[c]):
                return self.board[a]
        return None

    def _get_observation(self, reward: float) -> dict:
        """Buduje aktualną obserwację zawierającą stan, maskę akcji i metryki."""
        state_str = ''.join(('.' if cell == EMPTY_CELL else 'X' if cell == PLAYER_X_MARK else 'O' for cell in self.board))
        valid_moves = [i for i, cell in enumerate(self.board) if cell == EMPTY_CELL]
        info = {'valid_moves': valid_moves, 'winner': self._check_winner()}
        return {'state': state_str, 'action_mask': valid_moves, 'reward': reward, 'done': self.game_over, 'info': info}

    def reset(self) -> dict:
        """Resetuje grę do pustej planszy, ustawiającego jako gracza o id 0 (X) i zwraca stan gry. Zwraca słownik o strukturze: {'state': str, 'action_mask': list[int], 'reward': float, 'done': bool, 'info': dict}."""
        self.board = (EMPTY_CELL,) * NUM_CELLS
        self.current_player = PLAYER_X_ID
        self.game_over = False
        return self._get_observation(0.0)

    def step(self, action: int) -> dict:
        """Wykonuje ruch na planszy dla bieżącego gracza. Zwraca słownik o strukturze: {'state': str, 'action_mask': list[int], 'reward': float, 'done': bool, 'info': dict}."""
        if self.game_over:
            raise ValueError('Game is already over.')
        valid_moves = [i for i, cell in enumerate(self.board) if cell == EMPTY_CELL]
        if action not in valid_moves:
            return self._get_observation(0.0)
        board_list: list[int] = list(self.board)
        player_mark = PLAYER_X_MARK if self.current_player == PLAYER_X_ID else PLAYER_O_MARK
        board_list[action] = player_mark
        self.board = tuple(board_list)
        winner = self._check_winner()
        is_draw = winner is None and EMPTY_CELL not in self.board
        reward = 0.0
        if winner is not None:
            self.game_over = True
            reward = REWARD_WIN if winner == player_mark else REWARD_LOSS
        elif is_draw:
            self.game_over = True
            reward = REWARD_DRAW
        else:
            self.current_player = PLAYER_O_ID if self.current_player == PLAYER_X_ID else PLAYER_X_ID
        return self._get_observation(reward)
