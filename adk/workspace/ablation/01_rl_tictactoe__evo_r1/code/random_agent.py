"""Implements a baseline agent that selects uniformly at random among legal moves, serving as both the training opponent and the evaluation baseline."""
from __future__ import annotations

import random


class RandomAgent:
    """An agent that uniformly at random selects one of the legal actions each time it is queried."""

    def select_action(self, legal_actions: list[int], training: bool=False) -> int:
        """Returns a single int chosen uniformly at random from *legal_actions*. The list must be non-empty. The *training* parameter is accepted for interface compatibility with QLearningAgent and BaselinePlayer but has no effect on behaviour: the agent always selects uniformly at random regardless of whether training is True or False. The method holds no internal state and is stateless across calls; reproducibility depends entirely on the RNG state of the caller's environment (the caller is responsible for seeding). Uses Python's ``random`` module internally."""
        return random.choice(legal_actions)
