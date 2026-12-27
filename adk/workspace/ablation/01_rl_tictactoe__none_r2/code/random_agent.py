"""Implement a baseline random agent that selects uniformly among legal actions, serving as the comparison opponent in tic-tac-toe experiments."""
import numpy as np
from typing import Optional

class RandomAgent:
    """An agent that selects actions uniformly at random from the set of legal actions, without any learning or memory of past states. Serves as the baseline opponent for comparison with the Q-Learning agent. Uses numpy's random number generator seeded via the constructor for reproducibility."""
    rng: np.random.Generator
    epsilon: float

    def __init__(self, seed: Optional[int]=None):
        """Initialize the random agent. If seed is not None, create a numpy Generator with that seed so that two agents constructed with the same seed produce identical action sequences given the same sequence of legal-action lists. If seed is None, use a randomly seeded Generator. The agent holds no Q-table or state; it is purely stateless apart from the RNG stream."""
        self.epsilon: float = 0.0
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        else:
            self.rng = np.random.default_rng()

    def select_action(self, observation: int, legal_actions: list[int]) -> int:
        """Select one action uniformly at random from the provided list of legal actions, ignoring the observation entirely (the random policy is uniform over legal moves, not over all actions). Returns a single integer that is an element of legal_actions. The list legal_actions must be non-empty; raises ValueError if it is empty. Each call advances the internal RNG by exactly one draw, so determinism depends on the order of calls."""
        if not legal_actions:
            raise ValueError("legal_actions must be non-empty")
        idx = self.rng.integers(0, len(legal_actions))
        return legal_actions[idx]

    def reset(self) -> None:
        """Reset the agent's internal state. For this agent, reset does not re-seed the RNG or alter any internal counters; it exists solely to satisfy the shared agent interface expected by trainer.py. After reset, subsequent calls to select_action continue from the current RNG state."""
        pass
