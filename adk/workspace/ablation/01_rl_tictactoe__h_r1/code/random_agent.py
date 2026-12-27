"""Provides a baseline agent that selects actions uniformly at random from the set of legal moves, used as a random opponent in training and evaluation."""
import numpy as np

class RandomAgent:
    """A baseline agent that chooses uniformly at random among legal actions. Holds a numpy Generator instance for reproducible randomness. Used both as the random opponent during Q-Learning training and as an evaluation baseline."""
    rng: np.random.Generator

    def __init__(self, seed: int=0) -> None:
        """Constructs a RandomAgent and initialises its internal numpy Generator with the given seed. Two agents created with the same seed will produce identical action sequences when called in the same order. A seed of 0 uses the default seeding strategy."""
        self.rng = np.random.default_rng(seed)

    def select_action(self, legal_actions: list[int]) -> int:
        """Selects one action uniformly at random from the provided list of legal actions. Returns a single int drawn uniformly from legal_actions. The list must be non-empty and contain only valid cell indices (0–8). Raises ValueError if legal_actions is empty."""
        if not legal_actions:
            raise ValueError('legal_actions must be non-empty')
        return int(self.rng.choice(legal_actions))
