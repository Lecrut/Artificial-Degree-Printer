"""Wprowadza punkt wejścia eksperymentu, uruchamia kolejne etapy uczenia i ewaluacji, a następnie zapisuje wyniki do pliku CSV."""
from trainer import train_agent
from evaluator import evaluate_agent, evaluate_baseline
from config import NUM_SEEDS, SEEDS, NUM_EVALUATION_EPISODES
from agent import QLearningAgent
import pandas as pd
RESULTS_FILE_NAME: str = 'results.csv'

def run_experiment() -> None:
    """Wykonuje powtarzalny eksperyment badawczy i zapisuje wyniki do pliku 'results.csv'. Dla każdego ziarna z config.SEEDS trenuje agenta (train_agent) i następnie prowadzi ewaluację (evaluate_agent oraz evaluate_baseline) z liczbą epizodów z config.NUM_EVALUATION_EPISODES. Zbiera wartości metryk 'win_rate', 'average_reward' oraz 'convergence_step' dla metod 'q_learning' i 'random_policy'. Wyniki są zapisywane w pliku 'results.csv' w formacie tidy: kolumny method, metric, value, std_dev, n_runs, setting. Dla każdej metody i metryki generowany jest wiersz agregujący wszystkie ziarna (setting: pusty) oraz wiersze szczegółowe dla każdego ziarna (setting: seed=<int>). Funkcja nie zwraca niczego (None)."""
    rows: list[dict[str, object]] = []
    for seed in SEEDS:
        train_agent(seed)
        metrics_q = evaluate_agent(seed, NUM_EVALUATION_EPISODES)
        metrics_b = evaluate_baseline(NUM_EVALUATION_EPISODES)
        for metric_name in ['win_rate', 'average_reward', 'convergence_step']:
            if metric_name in metrics_q:
                rows.append({'method': 'q_learning', 'metric': metric_name, 'value': metrics_q[metric_name], 'setting': f'seed={seed}'})
        for metric_name in ['win_rate', 'average_reward', 'convergence_step']:
            if metric_name in metrics_b:
                rows.append({'method': 'random_policy', 'metric': metric_name, 'value': metrics_b[metric_name], 'setting': f'seed={seed}'})
    if not rows:
        return
    df = pd.DataFrame(rows)
    agg_rows = []
    grouped = df.groupby(['method', 'metric'])
    for (method, metric), group in grouped:
        values = group['value'].astype(float)
        n_runs = len(values)
        mean_val = values.mean()
        std_val = values.std(ddof=1) if n_runs > 1 else 0.0
        agg_rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': n_runs, 'setting': ''})
    df_detailed = df.copy()
    df_detailed['std_dev'] = 0.0
    df_detailed['n_runs'] = 1
    df_agg = pd.DataFrame(agg_rows)
    final_df = pd.concat([df_agg, df_detailed], ignore_index=True)
    final_df = final_df.sort_values(['method', 'metric', 'setting']).reset_index(drop=True)
    final_df = final_df[['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']]
    final_df.to_csv(RESULTS_FILE_NAME, index=False)
