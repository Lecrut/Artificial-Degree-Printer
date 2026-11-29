"""Implements the random baseline agent and the minimax opponent for evaluation against the Q-learning agent."""
import params
from typing import List, Any

class RandomAgent:
    """An agent that chooses random legal moves uniformly from the available options."""

    def __init__(self, board_size: int) -> None:
        """Initializes the agent. Stores `board_size` for consistency with other agents."""
        self.board_size: int = board_size

    def act(self, state: dict, valid_actions: list[int]) -> int:
        """Selects a random legal move from the available actions.

        Args:
            state: The current environment state dictionary.
            valid_actions: A list of integers representing the indices of valid moves.

        Returns:
            An integer representing the index of the chosen action, uniformly sampled from `valid_actions`.

        Edge cases:
            - Raises ValueError if `valid_actions` is empty."""
        import random
        if not valid_actions:
            raise ValueError('valid_actions cannot be empty')
        return random.choice(valid_actions)

class MinimaxAgent:
    """An agent that uses the Minimax algorithm with alpha-beta pruning to determine the optimal move."""

    def __init__(self, board_size: int) -> None:
        """Initializes the agent. Stores `board_size` for consistency with other agents."""
        self.board_size: int = board_size

    def act(self, state: dict, valid_actions: list[int]) -> int:
        """Selects the optimal move using the Minimax algorithm.

    Args:
        state: The current environment state dictionary.
        valid_actions: A list of integers representing the indices of valid moves.

    Returns:
        An integer representing the index of the best possible move from `valid_actions` according to the minimax value. Returns the first valid action if `valid_actions` is empty or only contains one element.

    Edge cases:
        - Handles invalid states gracefully by falling back to the first valid action."""
        if not valid_actions:
            return valid_actions[0] if valid_actions else 0
        board: list[list[int]] = state['board']
        count_x: int = sum((row.count(1) for row in board))
        count_o: int = sum((row.count(-1) for row in board))
        if count_x == count_o:
            my_piece: int = 1
            opponent_piece: int = -1
        elif count_o == count_x + 1:
            my_piece = -1
            opponent_piece = 1
        else:
            my_piece = 1
            opponent_piece = -1
        best_score: float = -float('inf')
        best_move: int = valid_actions[0]
        for move in valid_actions:
            r: int = move // self.board_size
            c: int = move % self.board_size
            temp_board: list[list[int]] = [row[:] for row in board]
            temp_board[r][c] = my_piece
            score: float = _minimax(temp_board, 0, False, -float('inf'), float('inf'), my_piece, opponent_piece)
            if score > best_score:
                best_score = score
                best_move = move
                if best_score == 1.0:
                    break
        return best_move

def _minimax(board: list[list[int]], depth: int, is_maximizing: bool, alpha: float, beta: float, my_piece: int, opponent_piece: int) -> float:
    """Recursive minimax helper with alpha-beta pruning.

    Args:
        board: Current state of the board.
        depth: Current recursion depth (unused in this implementation).
        is_maximizing: Whether it is the maximizing player's turn.
        alpha: Best already-found option for maximizer on that path.
        beta: Best already-found option for minimizer on that path.
        my_piece: The piece value of the agent calling act (e.g., 1 or -1).
        opponent_piece: The piece value of the opponent.

    Returns:
        The score of the state from the perspective of the maximizing player (1 for X win, -1 for O win, 0 for draw).
    """
    winner: int = _check_winner(board)
    if winner == my_piece:
        return 1.0
    if winner == opponent_piece:
        return -1.0
    if all((cell != 0 for row in board for cell in row)):
        return 0.0
    if is_maximizing:
        max_eval: float = -float('inf')
        size: int = params.BOARD_SIZE
        for r in range(size):
            for c in range(size):
                if board[r][c] == 0:
                    board[r][c] = my_piece
                    eval_score: float = _minimax(board, depth + 1, False, alpha, beta, my_piece, opponent_piece)
                    board[r][c] = 0
                    max_eval = max(max_eval, eval_score)
                    alpha = max(alpha, eval_score)
                    if beta <= alpha:
                        break
            if beta <= alpha:
                break
        return max_eval
    else:
        min_eval: float = float('inf')
        size: int = params.BOARD_SIZE
        for r in range(size):
            for c in range(size):
                if board[r][c] == 0:
                    board[r][c] = opponent_piece
                    eval_score: float = _minimax(board, depth + 1, True, alpha, beta, my_piece, opponent_piece)
                    board[r][c] = 0
                    min_eval = min(min_eval, eval_score)
                    beta = min(beta, eval_score)
                    if beta <= alpha:
                        break
            if beta <= alpha:
                break
        return min_eval

def _check_winner(board: list[list[int]]) -> int:
    """Check for a winner in the board.

    Args:
        board: Current state of the board.

    Returns:
        1 if X wins, -1 if O wins, 0 otherwise.
    """
    size: int = params.BOARD_SIZE
    for i in range(size):
        if all((board[i][j] == 1 for j in range(size))):
            return 1
        if all((board[i][j] == -1 for j in range(size))):
            return -1
        if all((board[j][i] == 1 for j in range(size))):
            return 1
        if all((board[j][i] == -1 for j in range(size))):
            return -1
    if all((board[i][i] == 1 for i in range(size))) or all((board[i][size - 1 - i] == 1 for i in range(size))):
        return 1
    if all((board[i][i] == -1 for i in range(size))) or all((board[i][size - 1 - i] == -1 for i in range(size))):
        return -1
    return 0
