"""Implements a baseline random policy for the Tic-Tac-Toe environment."""
import random
from config import SEEDS

class RandomPolicy:
    """A baseline policy that selects a random valid move from the current game state."""
    _seed: int

    def __init__(self, seed: int=SEEDS[0]) -> None:
        """Initializes the RandomPolicy with a specific random seed for reproducibility. If no seed is provided, it defaults to the first seed in the SEEDS list."""
        self._seed: int = seed
        self._rng: random.Random = random.Random(seed)

    def get_action(self, valid_moves: list[int]) -> int:
        """Selects a random action from the provided list of valid moves. Returns an integer representing the chosen move index. If valid_moves is empty, returns -1. Two calls with the same initial seed and sequence of previous actions will produce the same result."""
        if not valid_moves:
            return -1
        return self._rng.choice(valid_moves)
