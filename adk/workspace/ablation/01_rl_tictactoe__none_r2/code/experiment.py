"""Entrypoint: run the full experiment across all parameter configurations and seeds, aggregate metrics into results.csv, and save per-episode training history for learning curves."""
import numpy as np
import pandas as pd
from itertools import product
from parameters import EPISODES_LEVELS, LEARNING_RATE_LEVELS, SEEDS, EVAL_EPISODES, BASELINE_SEED_OFFSET
from game import TicTacToeEnv
from ql_agent import QLearningAgent
from random_agent import RandomAgent
from trainer import train_agent, evaluate_agent
_METHOD_QLEARNING: str = 'q_learning'
_METHOD_RANDOM: str = 'random_agent'
_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate', 'convergence_episode']

def run_experiment() -> None:
    """Run the full experiment across all parameter configurations and seeds, aggregate metrics into results.csv in the workspace root, and save per-episode training history to training_history.csv."""
    raw_rows: list[dict] = []
    history_rows: list[dict] = []
    for episodes, learning_rate in product(EPISODES_LEVELS, LEARNING_RATE_LEVELS):
        setting = f'episodes={episodes};learning_rate={learning_rate}'
        for seed in SEEDS:
            seed_val = int(seed)
            episodes_val = int(episodes)
            lr_val = float(learning_rate)
            result = train_agent(seed_val, episodes_val, lr_val)
            raw_rows.append({'method': _METHOD_QLEARNING, 'metric': 'win_rate', 'value': result['final_win_rate'], 'setting': setting})
            raw_rows.append({'method': _METHOD_QLEARNING, 'metric': 'draw_rate', 'value': result['final_draw_rate'], 'setting': setting})
            raw_rows.append({'method': _METHOD_QLEARNING, 'metric': 'loss_rate', 'value': result['final_loss_rate'], 'setting': setting})
            conv_ep = None
            for entry in result['evaluation_history']:
                if entry.get('convergence_episode') is not None:
                    conv_ep = entry['convergence_episode']
                    break
            raw_rows.append({'method': _METHOD_QLEARNING, 'metric': 'convergence_episode', 'value': conv_ep, 'setting': setting})
            for h in result['training_history']:
                history_rows.append({'method': _METHOD_QLEARNING, 'seed': seed_val, 'episodes': episodes_val, 'learning_rate': lr_val, 'episode': h['episode'], 'outcome': h['outcome'], 'episode_length': h['episode_length']})
            random_agent = RandomAgent(seed=int(seed_val) + BASELINE_SEED_OFFSET)
            eval_env = TicTacToeEnv()
            eval_result = evaluate_agent(random_agent, eval_env, int(EVAL_EPISODES), int(seed_val))
            raw_rows.append({'method': _METHOD_RANDOM, 'metric': 'win_rate', 'value': eval_result['win_rate'], 'setting': setting})
            raw_rows.append({'method': _METHOD_RANDOM, 'metric': 'draw_rate', 'value': eval_result['draw_rate'], 'setting': setting})
            raw_rows.append({'method': _METHOD_RANDOM, 'metric': 'loss_rate', 'value': eval_result['loss_rate'], 'setting': setting})
            raw_rows.append({'method': _METHOD_RANDOM, 'metric': 'convergence_episode', 'value': None, 'setting': setting})
    method_order = {_METHOD_QLEARNING: 0, _METHOD_RANDOM: 1}
    metric_order = {m: i for i, m in enumerate(_METRICS)}
    df = _aggregate_rows(raw_rows)
    df['_method_sort'] = df['method'].map(method_order)
    df['_metric_sort'] = df['metric'].map(metric_order)
    df['_setting_sort'] = df['setting'].apply(lambda s: 0 if s == '' else 1)
    df = df.sort_values(['_method_sort', '_metric_sort', '_setting_sort', 'setting'])
    df = df.drop(columns=['_method_sort', '_metric_sort', '_setting_sort'])
    df.to_csv('results.csv', index=False)
    if history_rows:
        pd.DataFrame(history_rows).to_csv('training_history.csv', index=False)

def _aggregate_rows(raw_rows: list[dict]) -> pd.DataFrame:
    """Aggregate raw per-seed rows into summary rows with mean, std_dev, and n_runs, plus per-method aggregate rows with empty setting."""
    groups: dict[tuple, list] = {}
    for row in raw_rows:
        key = (row['method'], row['metric'], row['setting'])
        groups.setdefault(key, []).append(row)
    summary: list[dict] = []
    for (method, metric, setting), rows in groups.items():
        values = [r['value'] for r in rows if r['value'] is not None]
        if values:
            mean_val = float(np.mean(values))
            std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        else:
            mean_val = 0.0
            std_val = 0.0
        summary.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': len(values), 'setting': setting})
    agg_groups: dict[tuple, list] = {}
    for row in raw_rows:
        agg_key = (row['method'], row['metric'])
        agg_groups.setdefault(agg_key, []).append(row)
    for (method, metric), rows in agg_groups.items():
        values = [r['value'] for r in rows if r['value'] is not None]
        if values:
            mean_val = float(np.mean(values))
            std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
        else:
            mean_val = 0.0
            std_val = 0.0
        summary.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': len(values), 'setting': ''})
    return pd.DataFrame(summary, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
