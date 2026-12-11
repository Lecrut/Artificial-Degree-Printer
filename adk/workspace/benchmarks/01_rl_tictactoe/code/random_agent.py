"""Implements a baseline agent that selects actions uniformly at random from legal moves, serving as the comparison opponent in the tic-tac-toe experiment."""
import random

class RandomAgent:
    """A baseline agent that chooses an action uniformly at random from the list of legal moves available in the current state."""
    rng: random.Random

    def __init__(self, seed: int):
        """Initializes the random agent with a dedicated random-number generator seeded by *seed*. Two calls to select_action on the same instance with the same legal-actions list and generator state will return the same action, ensuring full reproducibility when the seed is fixed. The generator is stored as self.rng for potential external seeding or inspection."""
        self.rng = random.Random(seed)

    def select_action(self, legal_actions: list[int]) -> int:
        """Returns a single action chosen uniformly at random from *legal_actions*, using the instance's rng (self.rng). The input *legal_actions* is a non-empty list of integer action indices representing the cells that are currently unoccupied. The returned value is guaranteed to be an element of *legal_actions*. Raises IndexError if *legal_actions* is empty. The selection is deterministic given the current state of the rng; two separate RandomAgent instances initialized with the same seed will produce the same sequence of selected actions when called in the same order with the same inputs."""
        return self.rng.choice(legal_actions)
