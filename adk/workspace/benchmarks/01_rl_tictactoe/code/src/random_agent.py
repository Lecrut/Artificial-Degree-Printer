"""Wdraża bazowego agenta losowego, który wybiera dozwolone ruchy w grze w kółko i krzyżyk, zwracając -1 gdy plansza jest pełna."""
import random


class RandomAgent:
    """Agent, który wybiera ruch losowo z listy dozwolonych ruchów w danym stanie gry."""

    rng: random.Random

    def __init__(self, seed: int = -1) -> None:
        """Inicjalizuje generator liczb pseudolosowych."""
        self.rng: random.Random = random.Random(None if seed == -1 else seed)

    def choose_action(self, state: str) -> int:
        """Wybiera losowy dozwolony ruch lub zwraca -1 gdy plansza jest pełna."""
        available_moves: list[int] = [i for i, cell in enumerate(state) if cell == ' ']
        if not available_moves:
            return -1
        return self.rng.choice(available_moves)
