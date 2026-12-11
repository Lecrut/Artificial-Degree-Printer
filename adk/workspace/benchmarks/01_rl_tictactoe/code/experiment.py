"""Runs the full hyperparameter grid experiment across all epsilon-alpha configurations and seeds, evaluates the Q-Learning agent and the random baseline, writes results.csv, and prints a summary."""
import numpy as np
import pandas as pd
from parameters import EPSILON_VALUES, ALPHA_VALUES, SEEDS, N_EVAL_GAMES, TRAINING_EPISODES, HIGH_WIN_THRESHOLD
from trainer import train_agent, evaluate_agent, evaluate_random_agent
RESULTS_FILE: str = 'results.csv'
_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate', 'avg_reward', 'convergence_episodes']
_EVAL_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate', 'avg_reward']

def run_experiment() -> None:
    """Executes the complete experiment and writes results.csv.

    The CSV has columns: method, metric, value, std_dev, n_runs, setting.
    Writes EXACTLY one aggregate row per (method, metric) with setting set
    to empty string. For q_learning: iterates over every (epsilon, alpha)
    pair and every seed, collects all values, then writes one row per metric
    with value=mean, std_dev=sample std (ddof=1, 0.0 if fewer than 2),
    n_runs=total count, setting=''. For random_agent: calls
    evaluate_random_agent(SEEDS[0], N_EVAL_GAMES) once and writes one row
    per eval metric with value as measured, std_dev empty, n_runs empty,
    setting=''. No per-seed rows and no per-config rows are written.
    """
    _rows: list[dict[str, object]] = []
    all_vals: dict[str, list[float]] = {m: [] for m in _METRICS}
    for eps in EPSILON_VALUES:
        for alpha in ALPHA_VALUES:
            for seed in SEEDS:
                train_result = train_agent(epsilon=eps, alpha=alpha, seed=seed, episodes=TRAINING_EPISODES)
                all_vals['convergence_episodes'].append(float(train_result['convergence_episode']))
                eval_result = evaluate_agent(epsilon=eps, alpha=alpha, seed=seed, n_games=N_EVAL_GAMES, eval_seed=seed)
                for m in _EVAL_METRICS:
                    all_vals[m].append(float(eval_result[m]))
    for m in _METRICS:
        vals = all_vals[m]
        n = len(vals)
        mean_val = float(np.mean(vals))
        std_val = float(np.std(vals, ddof=1)) if n > 1 else 0.0
        _rows.append({'method': 'q_learning', 'metric': m, 'value': mean_val, 'std_dev': std_val, 'n_runs': n, 'setting': ''})
    rand_result = evaluate_random_agent(seed=SEEDS[0], n_games=N_EVAL_GAMES)
    for m in _EVAL_METRICS:
        _rows.append({'method': 'random_agent', 'metric': m, 'value': float(rand_result[m]), 'std_dev': '', 'n_runs': '', 'setting': ''})
    df = pd.DataFrame(_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv(RESULTS_FILE, index=False)

def _print_summary(df: pd.DataFrame) -> None:
    """Prints experiment summary table and key findings to stdout."""
    print('=' * 70)
    print('EXPERIMENT SUMMARY: Q-Learning vs Random Agent in Tic-Tac-Toe')
    print('=' * 70)
    print(f'Configurations tested: {len(EPSILON_VALUES) * len(ALPHA_VALUES)}')
    print(f'Seeds per configuration: {SEEDS}')
    print(f'Evaluation games per seed: {N_EVAL_GAMES}')
    print(f'Training episodes: {TRAINING_EPISODES}')
    print()
    print(f"{'epsilon':<10} {'alpha':<10} {'mean_win_rate':<15} {'meets_threshold':<15}")
    print('-' * 50)
    best_win_rate: float = 0.0
    best_config: tuple[float, float] = (0.0, 0.0)
    for eps in EPSILON_VALUES:
        for alpha in ALPHA_VALUES:
            setting_str = f'epsilon={eps};alpha={alpha}'
            subset = df[(df['method'] == 'q_learning') & (df['metric'] == 'win_rate') & (df['setting'] == setting_str)]
            mean_wr = float(subset['value'].iloc[0]) if not subset.empty else 0.0
            meets = 'YES' if mean_wr >= HIGH_WIN_THRESHOLD else 'no'
            print(f'{eps:<10} {alpha:<10} {mean_wr:<15.4f} {meets:<15}')
            if mean_wr > best_win_rate:
                best_win_rate = mean_wr
                best_config = (eps, alpha)
    print('-' * 50)
    print(f'Best configuration: epsilon={best_config[0]}, alpha={best_config[1]} (win_rate={best_win_rate:.4f})')
    print(f'HIGH_WIN_THRESHOLD: {HIGH_WIN_THRESHOLD}')
    print(f'Threshold met: {best_win_rate >= HIGH_WIN_THRESHOLD}')
    print()
    rand_rows = df[(df['method'] == 'random_agent') & (df['metric'] == 'win_rate')]
    rand_wr = float(rand_rows['value'].iloc[0]) if not rand_rows.empty else 0.0
    print(f'Random agent win_rate: {rand_wr:.4f}')
    print(f'Q-Learning improvement over random: {best_win_rate - rand_wr:+.4f}')
    print('=' * 70)
