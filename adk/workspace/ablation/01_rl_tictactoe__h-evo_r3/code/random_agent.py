"""Implements a baseline agent that selects uniformly at random among legal moves, serving as the reference opponent for both training and evaluation."""
import random

class RandomAgent:
    """A baseline agent that chooses uniformly at random among the provided legal moves, used as the reference opponent during both training and evaluation."""
    rng: random.Random

    def __init__(self, seed: int):
        """Constructs a RandomAgent and initialises its internal random number generator with the given seed. Two agents constructed with the same seed will produce identical action sequences given the same sequence of legal-move lists. The seed is passed to random.Random to create the agent's private rng attribute."""
        self.rng = random.Random(seed)

    def select_action(self, legal_moves: list[int]) -> int:
        """Returns a single action chosen uniformly at random from the non-empty list of legal moves (list of int cell indices 0-8). The selection uses the agent's internal random.Random instance, so determinism is guaranteed for a given seed and sequence of calls. If legal_moves is empty, raises ValueError. The method does not modify the game state; it only selects an action for the caller to apply."""
        if not legal_moves:
            raise ValueError('legal_moves must be non-empty')
        return self.rng.choice(legal_moves)
