"""Procedura ewaluacji wytrenowanego agenta Q-Learning przez rozgrywkę N gier przeciwko losowemu przeciwnikowi (wbudowanemu w TicTacToeEnv), obliczająca win rate w oknie uśredniającym oraz liczbę epizodów treningowych potrzebnych do osiągnięcia zadanego progu skuteczności."""
import numpy as np
from game import TicTacToeEnv
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent

def evaluate_agent(env: TicTacToeEnv, agent: QLearningAgent, opponent: RandomAgent, n_games: int, rolling_window: int, seed: int) -> tuple[float, float, list[float]]:
    """Ewaluuje wytrenowanego agenta Q-Learning rozgrywając n_games gier w kółko i krzyżyk, w których agent steruje pozycją X, a losowy przeciwnik (losowo wybierany przez wewnętrzny mechanizm TicTacToeEnv.step) pozycją O. Każda gra zaczyna się od env.reset(seed=seed + game_index) gdzie game_index to indeks gry (0-based), aby zapewnić deterministyczne powtarzalne wyniki przy tym samym ziarnie początkowym; agent wybiera akcje w trybie ewaluacyjnym (select_action(state_tuple, training=False), gdzie state_tuple = tuple of int — spłaszczony stan planszy z observation ndarray 3x3). Po zakończonej grze odczytywany jest winner z info_dict['winner'] (1 dla X, 0 dla remisu, -1 dla O). Win rate dla pojedynczej gry: wygrana (winner == 1) to 1.0, remis (winner == 0) to 0.5, przegrana (winner == -1) to 0.0. Funkcja zwraca krotkę z trzema elementami: (1) mean_win_rate — float w zakresie [0, 1], średnia win rate ze wszystkich n_games gier; (2) rolling_win_rate — float w zakresie [0, 1], win rate liczona wyłącznie z ostatnich rolling_window gier (jeśli n_games < rolling_window, z wszystkich gier); (3) game_win_rates — list[float] długości n_games z win rate dla każdej pojedynczej gry (1.0, 0.5 lub 0.0), posortowana chronologicznie. Edge cases: przy n_games == 0 mean_win_rate i rolling_win_rate wynoszą 0.0, a game_win_rates to pusta lista. Parametr opponent (RandomAgent) jest przyjmowany dla zgodności z interfejsem modułu training.py, ale nie jest aktywnie używany w ewaluacji — losowy przeciwnik jest wbudowany w TicTacToeEnv.step(). Funkcja nie modyfikuje stanu wewnętrznego agenta ani q_table."""
    if n_games == 0:
        return (0.0, 0.0, [])
    game_win_rates: list[float] = []
    for game_index in range(n_games):
        obs, _ = env.reset(seed=seed + game_index)
        done = False
        winner = 0
        while not done:
            state_tuple = tuple(obs.flatten().tolist())
            action = agent.select_action(state_tuple, training=False)
            obs, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
            winner = info['winner']
        if winner == 1:
            game_win_rates.append(1.0)
        elif winner == 0:
            game_win_rates.append(0.5)
        else:
            game_win_rates.append(0.0)
    mean_win_rate = float(np.mean(game_win_rates))
    window = game_win_rates[-rolling_window:] if n_games >= rolling_window else game_win_rates
    rolling_win_rate = float(np.mean(window))
    return (mean_win_rate, rolling_win_rate, game_win_rates)

def compute_learning_speed(reward_history: list[float], threshold: float) -> int:
    """Oblicza liczbę epizodów treningowych potrzebnych do osiągnięcia zadanego progu skuteczności (learning speed). reward_history to lista średnich nagród z okna uśredniającego (rolling window) po każdym epizodzie treningowym, gdzie każda wartość to float z zakresu [0.0, 1.0] odpowiadająca średniej nagrodzie ze środowiska w oknie (0.0 = przegrane, 0.5 = remisy, 1.0 = wygrane). Wartość ta jest numerycznie równoważna win rate (loss→0, draw→0.5, win→1), ponieważ TicTacToeEnv.step() zwraca reward = 1.0 (X wygrywa), 0.0 (O wygrywa) lub 0.5 (remis) w terminalnych stanach. Funkcja iteruje po reward_history i zwraca 1-based pozycję (indeks + 1) pierwszego elementu, którego wartość >= threshold. Jeśli żaden element nie osiąga progu, zwraca -1 (sygnał braku zbieżności). Edge cases: pusta lista → -1; lista jednoelementowa mniejsza od progu → -1; lista jednoelementowa >= progu → 1; gdy threshold <= 0, pierwszy element zawsze spełnia warunek → zwraca 1 (jeśli lista niepusta). Funkcja jest czysta — nie modyfikuje wejścia."""
    for i, reward in enumerate(reward_history):
        if reward >= threshold:
            return i + 1
    return -1
