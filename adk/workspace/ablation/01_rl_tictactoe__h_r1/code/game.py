"""Encapsulates tic-tac-toe as a finite episodic MDP: board representation, legal action enumeration, alternating step logic with external opponent control, terminal detection, and payoff (+1 win, -1 loss, 0 draw) for the acting agent."""
EMPTY: int = 0
X: int = 1
O: int = 2
BOARD_SIZE: int = 3
NUM_CELLS: int = 9
WIN_REWARD: float = 1.0
LOSS_REWARD: float = -1.0
DRAW_REWARD: float = 0.0
WINNING_LINES: list[tuple[int, ...]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeGame:
    """Finite episodic tic-tac-toe MDP viewed from the perspective of the acting agent. The acting agent (player_symbol, default X=1) places its symbol via step(); the opponent (the other symbol) places its symbol via opponent_step(). Both methods accept an externally chosen legal action, allowing callers to supply any opponent policy (e.g. RandomAgent). The game terminates when one player completes a line of three or when all nine cells are filled (draw). Reward is returned from the acting agent's perspective: +1 if the acting agent wins, -1 if the opponent wins, 0 otherwise."""
    player_symbol: int = X

    def __init__(self, player_symbol: int=X) -> None:
        """Constructs a new game instance. ``player_symbol`` identifies the acting agent: ``X`` (1) or ``O`` (2). The opponent automatically plays the other symbol. Raises ``ValueError`` if ``player_symbol`` is neither ``X`` nor ``O``."""
        if player_symbol not in (X, O):
            raise ValueError(f'player_symbol must be X (1) or O (2), got {player_symbol}')
        self.player_symbol: int = player_symbol
        self._board: list[int] = [EMPTY] * NUM_CELLS
        self._steps: int = 0
        self._terminal: bool = False

    def reset(self) -> tuple[str, list[int]]:
        """Resets the board to all-empty (all cells ``0``), sets the internal step counter to zero, and clears the terminal flag. Returns a tuple ``(encoded_state, legal_actions_list)`` where ``encoded_state`` is the string produced by ``encode_state()`` for the freshly empty board and ``legal_actions_list`` is a sorted list of all nine cell indices ``[0, 1, 2, 3, 4, 5, 6, 7, 8]``. Always returns the same initial state and actions. Deterministic."""
        self._board = [EMPTY] * NUM_CELLS
        self._steps = 0
        self._terminal = False
        encoded_state = self.encode_state()
        actions = list(range(NUM_CELLS))
        return (encoded_state, actions)

    def step(self, action: int) -> tuple[str, float, bool, list[int]]:
        """Executes one half-move for the acting agent only. Places the acting agent's symbol at the cell indexed by ``action`` (0–8). Increments the internal step counter by 1. Checks whether the resulting board is terminal (a player has completed a line of three, or all cells are filled). Returns ``(encoded_state, reward, terminal, legal_actions)`` where ``encoded_state`` is the nine-character board string after the placement, ``reward`` is ``WIN_REWARD`` (1.0) if the acting agent completed a winning line, ``LOSS_REWARD`` (-1.0) if the opponent has also completed a winning line (theoretically possible after the acting agent's move), ``DRAW_REWARD`` (0.0) if the board is full with no winner, or 0.0 if the game is not yet terminal, ``terminal`` is ``True`` if and only if the game has ended, and ``legal_actions`` is an empty list ``[]`` when terminal, otherwise a sorted list of remaining empty cell indices. Raises ``ValueError`` if ``action`` is not in the current legal actions (out of range or already occupied) or if the game is terminal. Does not place any opponent move; the caller must invoke ``opponent_step()`` separately."""
        if self._terminal:
            raise ValueError('Game is already terminal; cannot take another step.')
        if not 0 <= action < NUM_CELLS:
            raise ValueError(f'Action {action} is out of range [0, {NUM_CELLS - 1}].')
        if self._board[action] != EMPTY:
            raise ValueError(f'Cell {action} is already occupied.')
        opponent_symbol = O if self.player_symbol == X else X
        self._board[action] = self.player_symbol
        self._steps += 1
        player_won = _check_winner(self._board, self.player_symbol)
        opponent_won = _check_winner(self._board, opponent_symbol)
        board_full = all((cell != EMPTY for cell in self._board))
        if player_won or opponent_won or board_full:
            self._terminal = True
        if player_won:
            reward: float = WIN_REWARD
        elif opponent_won:
            reward = LOSS_REWARD
        elif board_full:
            reward = DRAW_REWARD
        else:
            reward = 0.0
        if self._terminal:
            legal: list[int] = []
        else:
            legal = sorted((i for i in range(NUM_CELLS) if self._board[i] == EMPTY))
        encoded_state = self.encode_state()
        return (encoded_state, reward, self._terminal, legal)

    def opponent_step(self, action: int) -> tuple[str, float, bool, list[int]]:
        """Executes one half-move for the opponent agent only. Places the opponent's symbol (the symbol different from ``player_symbol``) at the cell indexed by ``action`` (0–8). Increments the internal step counter by 1. Checks whether the resulting board is terminal. Returns ``(encoded_state, reward, terminal, legal_actions)`` with the same semantics as ``step()``: ``reward`` is ``LOSS_REWARD`` (-1.0) if the opponent completed a winning line (from the acting agent's perspective), ``WIN_REWARD`` (1.0) if the acting agent completed a winning line (should not normally occur during the opponent's move unless the board already had a winning condition), ``DRAW_REWARD`` (0.0) if the board is full with no winner, or 0.0 if the game is not yet terminal. ``terminal`` is ``True`` iff the game has ended. ``legal_actions`` is ``[]`` when terminal, otherwise remaining empty cells. Raises ``ValueError`` if ``action`` is not a legal move (cell not empty or index out of range) or if the game is terminal."""
        if self._terminal:
            raise ValueError('Game is already terminal; cannot take another step.')
        if not 0 <= action < NUM_CELLS:
            raise ValueError(f'Action {action} is out of range [0, {NUM_CELLS - 1}].')
        if self._board[action] != EMPTY:
            raise ValueError(f'Cell {action} is already occupied.')
        opponent_symbol = O if self.player_symbol == X else X
        self._board[action] = opponent_symbol
        self._steps += 1
        opponent_won = _check_winner(self._board, opponent_symbol)
        player_won = _check_winner(self._board, self.player_symbol)
        board_full = EMPTY not in self._board
        if opponent_won or player_won or board_full:
            self._terminal = True
        if opponent_won:
            reward: float = LOSS_REWARD
        elif player_won:
            reward = WIN_REWARD
        elif board_full:
            reward = DRAW_REWARD
        else:
            reward = 0.0
        if self._terminal:
            legal: list[int] = []
        else:
            legal = sorted((i for i in range(NUM_CELLS) if self._board[i] == EMPTY))
        encoded_state = self.encode_state()
        return (encoded_state, reward, self._terminal, legal)

    def legal_actions(self) -> list[int]:
        """Returns a sorted list of integer cell indices (0–8) that are currently empty on the board. Returns ``[]`` if the game is terminal (board full or someone won). The returned list contains only ``int`` values in range 0 to 8."""
        if self._terminal:
            return []
        return sorted((i for i in range(NUM_CELLS) if self._board[i] == EMPTY))

    def is_terminal(self) -> bool:
        """Returns ``True`` if the game has ended: either one player has completed a line of three identical symbols, or all nine cells are occupied. Returns ``False`` if at least one cell is empty and no player has won."""
        return self._terminal

    def get_board(self) -> list[int]:
        """Returns a flat list of nine integers representing the current board in row-major order (index 0 is top-left, index 8 is bottom-right). Each cell is ``0`` (empty), ``1`` (X), or ``2`` (O). The list length is always exactly 9."""
        return list(self._board)

    def encode_state(self) -> str:
        """Returns a nine-character string encoding the current board, where each character is ``'0'`` (empty), ``'X'`` (cell equals 1), or ``'O'`` (cell equals 2), in row-major order. Suitable as a dictionary key for tabular Q-learning. Two boards are identical if and only if their encodings are identical."""
        mapping: dict[int, str] = {EMPTY: '0', X: 'X', O: 'O'}
        return ''.join((mapping[cell] for cell in self._board))

def _check_winner(board: list[int], symbol: int) -> bool:
    """Returns True if the given symbol has completed any winning line of three."""
    for line in WINNING_LINES:
        if all((board[i] == symbol for i in line)):
            return True
    return False
