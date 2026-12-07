"""Implements a random baseline player for Tic-Tac-Toe that selects valid moves uniformly at random."""
import random

class RandomPlayer:
    """A stateless agent that selects a random valid action from the game state."""
    seed: int = None

    def __init__(self, seed: int | None=None) -> None:
        """Initializes the player with an optional random seed. If seed is None, the system's default randomness is used. Setting the same seed makes the player's sequence of actions deterministic."""
        self.seed: int | None = seed
        self._rng = random.Random(seed)

    def get_action(self, game) -> int:
        """Selects a random valid action from the current game state. It queries game.get_valid_actions() to obtain the list of available moves and returns a uniformly chosen element from that list. Raises IndexError if no valid actions are available (e.g., if called after the game has ended)."""
        valid_actions: list[int] = game.get_valid_actions()
        if not valid_actions:
            raise IndexError('No valid actions available in the current game state.')
        return self._rng.choice(valid_actions)
