"""Implementacja agenta tabelarycznego Q-Learningu z konfigurowalnym współczynnikiem uczenia, dyskontowaniem i strategią eksploracji ε (stała lub z wygaszaniem), uczącego się na podstawie doświadczenia ze środowiska gry w kółko i krzyżyk."""
import numpy as np
import parameters


class QLearningAgent:
    """Agent tabelarycznego Q-Learningu uczący się polityki gry w kółko i krzyżyk na podstawie doświadczenia zbieranego ze środowiska TicTacToeEnv, z konfigurowalnym współczynnikiem uczenia α, dyskontowaniem γ i strategią eksploracji ε (stała lub z wygaszaniem)."""
    q_table: dict[tuple[int, ...], np.ndarray]
    alpha: float
    gamma: float
    epsilon: float
    strategy: str
    n_actions: int
    rng: np.random.Generator

    def __init__(self, alpha: float, gamma: float, epsilon: float, strategy: str, n_actions: int, seed: int):
        """Inicjalizuje agenta Q-Learningu. alpha — współczynnik uczenia (0, 1], gamma — współczynnik dyskontowania [0, 1), epsilon — początkowa wartość eksploracji [0, 1], strategy — jedna z strategii eksploracji: 'constant' (stałe ε) lub 'decay' (ε malejące o parameters.DECAY_FACTOR po każdym wywołaniu select_action w trybie treningowym, minimalna wartość 0), n_actions — liczba wszystkich możliwych akcji (9 dla planszy 3×3, akcje 0–8 indeksujące pola), seed — ziarno losowe dla np.random.Generator; dwa obiekty utworzone z tymi samymi parametrami i tym samym seedem dają identyczne sekwencje losowych wyborów. Q-table inicjowana jako pusta mapa — wiersze tworzone leniwie przy pierwszej wizycie w danym stanie, wypełniane zerami (numpy array długości n_actions, dtype float64). Atrybut self.q_table jest słownikiem kluczowanym krotką dziewięciu int-ów (stan planszy, 9 elementów: 0=puste, 1=X, -1=O), wartość to np.ndarray kształtu (n_actions,) z Q-value'ami dla każdej akcji. Współczynnik wygaszania ε pobierany jest z parameters.DECAY_FACTOR (stała modułu parameters), nie jest przekazywany jako argument ani nie stanowi lokalnej stałej tego modułu."""
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.strategy = strategy
        self.n_actions = n_actions
        self.rng = np.random.default_rng(seed)
        self.q_table: dict[tuple[int, ...], np.ndarray] = {}

    def select_action(self, state: tuple[int, ...], training: bool) -> int:
        """Wybiera akcję (int z zakresu [0, n_actions)) dla danego stanu. Tryb treningowy (training=True): strategia ε-greedy — z prawdopodobieństwem ε selecting losową akcję (równomiernie ze wszystkich n_actions), inaczej selecting akcję o maksymalnym Q-value (przy remisie losowo spośród optymalnych). Jeśli strategy == 'decay', ε jest zmniejszane o parameters.DECAY_FACTOR po każdym wywołaniu select_action w trybie treningowym (minimalna wartość 0). Tryb ewaluacyjny (training=False): zawsze selecting akcje zachłanną (argmax Q-value, przy remisie losowo), ε nie jest zmniejszane. Stan jest inicjowany leniwie w q_table jeśli jeszcze nieobecny (zerami). Zwraca int — indeks wybranej akcji."""
        if state not in self.q_table:
            self.q_table[state] = np.zeros(self.n_actions, dtype=np.float64)
        q_values = self.q_table[state]
        if training:
            if self.rng.random() < self.epsilon:
                action = int(self.rng.integers(self.n_actions))
            else:
                max_q = np.max(q_values)
                optimal_actions = np.flatnonzero(q_values == max_q)
                action = int(self.rng.choice(optimal_actions))
            if self.strategy == "decay":
                self.epsilon = max(0.0, self.epsilon * parameters.DECAY_FACTOR)
        else:
            max_q = np.max(q_values)
            optimal_actions = np.flatnonzero(q_values == max_q)
            action = int(self.rng.choice(optimal_actions))
        return action

    def update(self, state: tuple[int, ...], action: int, reward: float, next_state: tuple[int, ...], done: bool) -> None:
        """Aktualizuje Q-table regułą Q-Learningu (off-policy TD): Q(s,a) ← Q(s,a) + α·[r + γ·max_a' Q(s',a') − Q(s,a)], gdzie done determinuje wyraz dyskontowany — jeśli done=True (stan terminalny), cel to wyłącznie reward; jeśli done=False, cel to reward + γ·max Q(next_state). Oba stany (state i next_state) są inicjowane leniwie w q_table (zerami). Metoda modyfikuje q_table in-place i nie zwraca wartości. Powinna być wywoływana po każdej parze (akcja, następny stan) w pętli treningowej."""
        if state not in self.q_table:
            self.q_table[state] = np.zeros(self.n_actions, dtype=np.float64)
        if next_state not in self.q_table:
            self.q_table[next_state] = np.zeros(self.n_actions, dtype=np.float64)
        current_q = self.q_table[state][action]
        if done:
            target = reward
        else:
            target = reward + self.gamma * np.max(self.q_table[next_state])
        self.q_table[state][action] = current_q + self.alpha * (target - current_q)
