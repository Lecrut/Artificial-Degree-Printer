"""Entrypoint that sweeps all hyperparameter combinations across seeds, trains and evaluates a Q-Learning agent for each configuration, and writes tidy results to results.csv."""
import itertools
import numpy as np
import pandas as pd
from parameters import ALPHA_LEVELS, GAMMA_LEVELS, EPISODES_LEVELS, EPSILON, N_SEEDS, N_EVAL_EPISODES, N_EVAL_VS_RANDOM, SMOKE_OVERRIDES, METRIC_NAMES
from trainer import train_agent, evaluate_agent, evaluate_random_agent
RESULTS_PATH: str = 'results.csv'

def run_experiment() -> None:
    """Sweeps all hyperparameter combinations, trains and evaluates agents, and writes results.csv."""
    n_seeds = SMOKE_OVERRIDES.get('N_SEEDS', N_SEEDS)
    n_eval_episodes = SMOKE_OVERRIDES.get('N_EVAL_EPISODES', N_EVAL_EPISODES)
    n_eval_vs_random = SMOKE_OVERRIDES.get('N_EVAL_VS_RANDOM', N_EVAL_VS_RANDOM)
    _combo_count: int = len(ALPHA_LEVELS) * len(GAMMA_LEVELS) * len(EPISODES_LEVELS)
    all_rows: list[dict[str, object]] = []
    for alpha, gamma, episodes in itertools.product(ALPHA_LEVELS, GAMMA_LEVELS, EPISODES_LEVELS):
        setting_str = f'alpha={alpha};gamma={gamma};episodes={episodes}'
        metric_values: dict[str, list[float]] = {m: [] for m in METRIC_NAMES}
        for seed_idx in range(n_seeds):
            seed = seed_idx * _combo_count
            agent, _ = train_agent(alpha, gamma, EPSILON, episodes, seed)
            eval_seed = seed + 1000000
            eval_result = evaluate_agent(agent, n_eval_episodes, eval_seed)
            for m in METRIC_NAMES:
                metric_values[m].append(float(eval_result[m]))
        for m in METRIC_NAMES:
            vals = metric_values[m]
            all_rows.append({'method': 'q_learning', 'metric': m, 'value': float(np.mean(vals)), 'std_dev': float(np.std(vals, ddof=1)) if len(vals) > 1 else float('nan'), 'n_runs': len(vals), 'setting': setting_str})
    for m in METRIC_NAMES:
        q_rows = [r for r in all_rows if r['method'] == 'q_learning' and r['metric'] == m]
        if q_rows:
            all_means = [float(r['value']) for r in q_rows]
            all_rows.append({'method': 'q_learning', 'metric': m, 'value': float(np.mean(all_means)), 'std_dev': float(np.std(all_means, ddof=1)) if len(all_means) > 1 else float('nan'), 'n_runs': sum((int(r['n_runs']) for r in q_rows)), 'setting': ''})
    random_results = evaluate_random_agent(n_eval_vs_random, 0)
    for m in METRIC_NAMES:
        all_rows.append({'method': 'random_agent', 'metric': m, 'value': float(random_results[m]), 'std_dev': float('nan'), 'n_runs': 1, 'setting': ''})
    df = pd.DataFrame(all_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv(RESULTS_PATH, index=False)
