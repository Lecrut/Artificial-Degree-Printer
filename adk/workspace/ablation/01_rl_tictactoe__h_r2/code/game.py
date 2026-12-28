"""Implementacja gry w kółko i krzyżyk jako środowiska Gymnasium z zarządzaniem stanem planszy, wykrywaniem końca gry i przydzielaniem nagród terminalnych."""
import gymnasium as gym
import numpy as np
from gymnasium import spaces
from typing import Optional
N_ACTIONS: int = 9
WIN_REWARD: float = 1.0
DRAW_REWARD: float = 0.5
LOSE_REWARD: float = 0.0
EMPTY: int = 0
PLAYER_X: int = 1
PLAYER_O: int = -1
WINNING_LINES: list[tuple[int, int, int]] = [(0, 1, 2), (3, 4, 5), (6, 7, 8), (0, 3, 6), (1, 4, 7), (2, 5, 8), (0, 4, 8), (2, 4, 6)]

class TicTacToeEnv(gym.Env):
    """Środowisko Gymnasium implementujące grę w kółko i krzyżyk na planszy 3×3.

    Gracz X (agent uczący się) wykonuje ruch pierwszy. Plansza reprezentowana
    jako tablica numpy 3×3 z wartościami 0 (puste, EMPTY), 1 (X, PLAYER_X),
    -1 (O, PLAYER_O). Akcje to liczby całkowite 0–8 mapowane na pozycje planszy
    wierszami (action = row * 3 + col). Środowisko kończy epizod gdy ktoś wygra
    lub plansza się zapełni.
    """
    board: np.ndarray

    def reset(self, seed: Optional[int]=None, options: Optional[dict]=None) -> tuple[np.ndarray, dict]:
        """Resetuje planszę do stanu początkowego (wszystkie pola puste, wypełnione EMPTY=0).

        Zapisuje ziarno losowości w self.rng (numpy.random.Generator). Zwraca
        krotkę (observation, info) gdzie observation to np.ndarray kształtu (3, 3)
        dtype int z wartościami 0/1/-1, a info to pusty słownik {}.
        """
        if seed is not None:
            self.rng = np.random.default_rng(seed)
        elif not hasattr(self, 'rng'):
            self.rng = np.random.default_rng()
        if not hasattr(self, 'board'):
            self.board = np.zeros((3, 3), dtype=int)
        else:
            self.board[:] = EMPTY
        self.done = False
        observation = self.board.copy()
        info: dict = {}
        return (observation, info)

    def step(self, action: int) -> tuple[np.ndarray, float, bool, bool, dict]:
        """Wykonuje ruch gracza X na pozycji action, następnie losowy ruch gracza O.

        Jeśli pole jest zajęte, ruch X jest pomijany (plansza bez zmian przez X)
        i od razu wykonywany jest ruch O. Jeśli akcja spoza zakresu [0, N_ACTIONS),
        zgłaszany jest gymnasium.error.InvalidAction. Zwraca
        (observation, reward, terminated, truncated, info).
        """
        if self.done:
            raise gym.error.ResetNeeded()
        if action < 0 or action >= N_ACTIONS:
            raise gym.error.InvalidAction(f'Action {action} is invalid: must be in range 0-{N_ACTIONS - 1}.')
        row, col = (action // 3, action % 3)
        if self.board[row, col] == EMPTY:
            self.board[row, col] = PLAYER_X
            if self._check_winner(PLAYER_X):
                self.done = True
                return (self.board.copy(), WIN_REWARD, True, False, {'winner': PLAYER_X})
        if not self.done and (not np.any(self.board == EMPTY)):
            self.done = True
            return (self.board.copy(), DRAW_REWARD, True, False, {'winner': 0})
        o_action = self._random_opponent_move()
        o_row, o_col = (o_action // 3, o_action % 3)
        self.board[o_row, o_col] = PLAYER_O
        if self._check_winner(PLAYER_O):
            self.done = True
            return (self.board.copy(), LOSE_REWARD, True, False, {'winner': PLAYER_O})
        if self._is_draw():
            self.done = True
            return (self.board.copy(), DRAW_REWARD, True, False, {'winner': 0})
        return (self.board.copy(), 0.0, False, False, {'winner': 0})

    def action_space_size(self) -> int:
        """Zwraca liczbę wszystkich pól na planszy (stała N_ACTIONS = 9)."""
        return N_ACTIONS

    def _check_winner(self, player: int) -> bool:
        """Sprawdza, czy gracz o symbolu player ma trzy znaki w linii."""
        for a, b, c in WINNING_LINES:
            if self.board[a // 3, a % 3] == player and self.board[b // 3, b % 3] == player and (self.board[c // 3, c % 3] == player):
                return True
        return False

    def _is_draw(self) -> bool:
        """Zwraca True jeśli żadna linia nie jest wygrana i wszystkie 9 pól jest zajętych."""
        if self._check_winner(PLAYER_X) or self._check_winner(PLAYER_O):
            return False
        return not np.any(self.board == EMPTY)

    def _random_opponent_move(self) -> int:
        """Wybiera losowo jedną pustą pozycję na planszy przy użyciu self.rng."""
        empty_indices = np.flatnonzero(self.board.flatten() == EMPTY)
        chosen = self.rng.choice(empty_indices)
        return int(chosen)
