"""Definiuje agenta bazowego, który wykonuje ruchy w sposób całkowicie losowy z bieżącego zbioru dozwolonych akcji."""
import random


class RandomAgent:
    """Klasa implementująca agenta bazowego, który wybiera ruchy z równym prawdopodobieństwem z listy dozwolonych akcji."""

    def __init__(self, seed: int = 0) -> None:
        """Inicjalizuje agenta losowego, konfigurując generator liczb losowych o zadanym ziarnie."""
        self.rng: random.Random = random.Random(seed)

    def select_action(self, valid_actions: list[int]) -> int:
        """Wybiera jeden ruch z listy dozwolonych akcji. Zwraca wylosowane indeksowane akcje z tej listy; jeśli lista jest pusta, zwraca -1."""
        if not valid_actions:
            return -1
        return self.rng.choice(valid_actions)
