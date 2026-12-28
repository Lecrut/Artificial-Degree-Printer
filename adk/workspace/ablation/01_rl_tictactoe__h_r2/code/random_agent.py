"""Implementacja losowego gracza bazowego (uniform random policy) wybierającego równomiernie losowo jedną z dozwolonych pozycji na planszy, służącego jako rozwiązanie odniesienia w porównaniu z agentem Q-Learning."""
from typing import Optional
import numpy as np

class RandomAgent:
    """Losowy gracz bazowy wybujący równomiernie losowo jedną z dozwolonych pozycji (pól pustych) na planszy 3×3. Stan reprezentowany jako np.ndarray kształtu (3, 3) dtype int z wartościami 0 (puste), 1 (X), -1 (O). Akcje to liczby całkowite 0–8 mapowane na pozycje planszy (action = row * 3 + col). Ziarno losowości zapewniaje powtarzalność wyników przy tym samym seed."""
    rng: np.random.Generator
    n_actions: int

    def __init__(self, n_actions: int, seed: Optional[int]) -> None:
        """Inicjalizuje losowego gracza z liczbą możliwych akcji (n_actions, zwykle 9) i ziarnem losowości.

    Args:
        n_actions: Liczba możliwych akcji (pozycji na planszy).
        seed: Ziarno losowości dla powtarzalności wyników.
    """
        self.rng = np.random.default_rng(seed)
        self.n_actions = n_actions

    def select_action(self, state: np.ndarray, training: bool) -> int:
        """Wybiera równomiernie losowo jedną z dozwolonych pozycji na planszy.

    Args:
        state: Plansza 3×3 jako np.ndarray dtype int (0=puste, 1=X, -1=O).
        training: Ignorowany — losowy gracz nie zmienia zachowania.

    Returns:
        Indeks 0–8 odpowiadający wybranej pustej pozycji (row * board_width + col).
    """
        board_width = state.shape[1]
        empty_mask = state == 0
        rows, cols = np.nonzero(empty_mask)
        valid_indices = rows * board_width + cols
        valid_indices = valid_indices[valid_indices < self.n_actions]
        chosen_index = self.rng.choice(valid_indices)
        return int(chosen_index)
