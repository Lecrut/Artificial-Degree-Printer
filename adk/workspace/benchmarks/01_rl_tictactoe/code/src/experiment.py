import csv
from academic_blueprint.parameters import NUM_REPS, SEEDS, TRAIN_EPISODES, TEST_EPISODES, EXPLORATION_RATE
from src.evaluator import evaluate_agents
from src.trainer import train_agent
_RESULTS_FILENAME: str = 'results.csv'
_METRIC_KEYS: tuple[str, ...] = ('win_rate', 'loss_rate', 'draw_rate')
_METHOD_NAMES: tuple[str, str] = ('q_learning', 'random')

def run_experiment() -> None:
    """Przeprowadza eksperyment porównujący agenta Q-Learningu z agentem losowym w grze w kółko i krzyżyk, zwracając wynik zapisany w pliku results.csv. Wykonuje NUM_REPS powtórzeń, jedno dla każdego ziarna z listy SEEDS. W każdym powtórzeniu agent Q-Learningu jest trenowany przez TRAIN_EPISODES epizodów (z wykorzystaniem parametru EXPLORATION_RATE), a następnie oceniany przez TEST_EPISODES epizodów. Funkcja nie przyjmuje żadnych argumentów. Zwraca None. Plik results.csv zawiera metryki win_rate, loss_rate i draw_rate dla metody q_learning oraz dla metody random. Dla każdej metryki i metody zapisywane są wiersze dla każdego ziarna (w kolumnie setting zawartość 'seed=<value>') oraz wiersz agregujący wyniki wszystkich powtórzeń (w kolumnie setting zawartość pusta). Kolumny pliku to: method, metric, value, std_dev, n_runs, setting."""
    results: dict[str, dict[str, list[float]]] = {method: {metric: [] for metric in _METRIC_KEYS} for method in _METHOD_NAMES}
    for idx, seed in enumerate(SEEDS[:NUM_REPS]):
        train_agent(epsilon=EXPLORATION_RATE, num_episodes=TRAIN_EPISODES, seed=seed)
        metrics = evaluate_agents(test_episodes=TEST_EPISODES, seed=seed)
        for method_name, pair_key in zip(_METHOD_NAMES, ('q_learner_vs_random', 'random_vs_random'), strict=True):
            for metric_name in _METRIC_KEYS:
                value: float = float(metrics[pair_key][metric_name])
                results[method_name][metric_name].append(value)
    rows: list[list[float | str]] = []
    for method_name in _METHOD_NAMES:
        for metric_name in _METRIC_KEYS:
            values: list[float] = results[method_name][metric_name]
            n: int = len(values)
            for i, value in enumerate(values):
                rows.append([method_name, metric_name, value, '', 1, f'seed={SEEDS[i]}'])
            mean: float = sum(values) / n if n > 0 else 0.0
            variance: float = sum(((v - mean) ** 2 for v in values)) / (n - 1) if n > 1 else 0.0
            std_dev: float = variance ** 0.5
            rows.append([method_name, metric_name, mean, std_dev, n, ''])
    with open(_RESULTS_FILENAME, 'w', newline='', encoding='utf-8') as fh:
        writer = csv.writer(fh)
        writer.writerow(['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
        for row in rows:
            writer.writerow(row)
