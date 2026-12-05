"""Implements a baseline agent that selects moves uniformly at random from the legal moves."""
import random
from tictactoe.game import TicTacToeGame

class RandomAgent:
    """A baseline agent that selects moves uniformly at random from the legal moves."""

    def choose_action(self, game: TicTacToeGame) -> int:
        """Returns a random legal move (an integer from 0 to 8) from the current game state. The agent uses the Python random module for uniform selection. If no legal moves are available (e.g., the game is terminal), it returns -1."""
        legal_moves = game.legal_moves()
        if not legal_moves:
            return -1
        return random.choice(legal_moves)
