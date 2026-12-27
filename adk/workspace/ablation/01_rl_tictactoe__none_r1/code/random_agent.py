"""Implement a baseline agent that selects uniformly at random among all legal moves, serving as the opponent in training and as the performance baseline in evaluation."""
import numpy as np

class RandomAgent:
    """A stateless agent that selects uniformly at random from the list of legal actions, used both as the opponent during Q-learning training and as the baseline for performance comparison."""

    def select_action(self, legal_actions: list[int], rng: np.random.Generator) -> int:
        """Return a single action chosen uniformly at random from legal_actions using the provided rng."""
        if not legal_actions:
            raise ValueError('legal_actions must be a non-empty list of ints')
        idx = rng.integers(0, len(legal_actions))
        return int(legal_actions[idx])
