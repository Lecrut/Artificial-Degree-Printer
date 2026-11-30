"""Implements a baseline agent that selects actions uniformly at random from available moves."""
import random

class RandomAgent:
    """A baseline agent that selects actions uniformly at random from the set of valid actions provided by the environment."""
    seed: int | None

    def __init__(self, seed: int | None = None) -> None:
        """Initializes the RandomAgent with an optional seed for reproducibility. If a seed is provided, it configures an internal random.Random instance; otherwise, it uses the global random state."""
        self.seed: int | None = seed
        if seed is not None:
            self._rng: random.Random = random.Random(seed)
        else:
            self._rng = random.Random()

    def choose_action(self, state: tuple[int, ...], available_actions: list[int]) -> int:
        """Selects and returns an action uniformly at random from the available_actions list. The state parameter is accepted for interface consistency but is not used in the random selection. If available_actions is empty, raises a ValueError."""
        if not available_actions:
            raise ValueError('available_actions must not be empty')
        return self._rng.choice(available_actions)

    def select_action(self, state: tuple[int, ...], available_actions: list[int]) -> int:
        """Alias for choose_action, providing the interface expected by the evaluator."""
        return self.choose_action(state, available_actions)
