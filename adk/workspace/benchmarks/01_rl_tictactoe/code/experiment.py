"""Entrypoint that sweeps the full hyperparameter grid over learning rate, epsilon, and gamma factors, trains and evaluates both the q_learning agent and the randomized_q baseline for each configuration across multiple seeds, and writes results.csv."""
from itertools import product
import numpy as np
import pandas as pd
from parameters import LEARNING_RATES_LEVELS, EPSILONS_LEVELS, GAMMAS_LEVELS, N_EPISODES, N_SEEDS, N_EVAL_GAMES, SEED_BASE, SMOKE_OVERRIDES, N_EVAL_EPISODES, TRAINING_STEPS
from tic_tac_toe import TicTacToeEnv, RandomOpponent
from q_learning_agent import QLearningAgent
from baseline_agent import RandomizedQAgent
from trainer import train_single_config
from evaluator import evaluate_agent
BASELINE_EPISODE_FRACTION: float = 0.5
Q_LEARNING_METHOD: str = 'q_learning'
RANDOMIZED_Q_METHOD: str = 'randomized_q'
METRIC_WIN_RATE: str = 'win_rate'
METRIC_DRAW_RATE: str = 'draw_rate'
METRIC_LOSS_RATE: str = 'loss_rate'
_METRICS: list[str] = [METRIC_WIN_RATE, METRIC_DRAW_RATE, METRIC_LOSS_RATE]

def run_experiment() -> None:
    """Entrypoint for the full experiment. Sweeps 72 hyperparameter configurations and writes results.csv.

    For each config and each seed: trains the Q-Learning agent and the
    RandomizedQ baseline, then evaluates both.  Writes per-config rows
    (setting = 'learning_rate=<lr>;epsilon=<eps>;gamma=<g>'),
    per-config aggregate rows (setting = ''),
    single-factor rows (setting = 'learning_rate=<v>' etc.),
    and 2 global aggregate rows (setting = '') per (method, metric) pair.
    """
    n_episodes: int = N_EPISODES
    n_seeds: int = N_SEEDS
    n_eval: int = N_EVAL_GAMES
    if 'N_EPISODES' in SMOKE_OVERRIDES:
        n_episodes = SMOKE_OVERRIDES['N_EPISODES']
    if 'N_SEEDS' in SMOKE_OVERRIDES:
        n_seeds = SMOKE_OVERRIDES['N_SEEDS']
    if 'N_EVAL_GAMES' in SMOKE_OVERRIDES:
        n_eval = SMOKE_OVERRIDES['N_EVAL_GAMES']
    default_lr: float = LEARNING_RATES_LEVELS[0]
    default_eps: float = EPSILONS_LEVELS[0]
    default_gamma: float = GAMMAS_LEVELS[0]
    ofat_configs: list[tuple[float, float, float]] = []
    for v in LEARNING_RATES_LEVELS:
        ofat_configs.append((v, default_eps, default_gamma))
    for v in EPSILONS_LEVELS:
        ofat_configs.append((default_lr, v, default_gamma))
    for v in GAMMAS_LEVELS:
        ofat_configs.append((default_lr, default_eps, v))
    cart_configs: list[tuple[float, float, float]] = list(product(LEARNING_RATES_LEVELS, EPSILONS_LEVELS, GAMMAS_LEVELS))
    grid_configs: list[tuple[float, float, float]] = ofat_configs + cart_configs
    n_baseline_episodes: int = max(1, int(n_episodes * BASELINE_EPISODE_FRACTION))
    raw_rows: list[dict[str, object]] = []
    for seed_idx in range(n_seeds):
        current_seed: int = SEED_BASE + seed_idx
        for learning_rate, epsilon, gamma in grid_configs:
            trained_ql: QLearningAgent = train_single_config(learning_rate, epsilon, gamma, n_episodes, current_seed)[1]
            baseline_agent: RandomizedQAgent = RandomizedQAgent(gamma=gamma, seed=current_seed)
            baseline_agent.reset()
            baseline_env: TicTacToeEnv = TicTacToeEnv()
            for _ in range(n_baseline_episodes):
                obs: tuple[tuple[int, ...], dict[str, bool]] = baseline_env.reset(seed=current_seed)
                current_obs: tuple[int, ...] = obs[0]
                done: bool = False
                while not done:
                    valid_actions: list[int] = baseline_env.get_valid_actions(current_obs)
                    action: int = baseline_agent.select_action(current_obs, valid_actions)
                    next_obs, reward, terminated, truncated, info = baseline_env.step(action)
                    done = terminated or truncated
                    baseline_agent.update(current_obs, action, reward, next_obs, done)
                    current_obs = next_obs
            eval_env: TicTacToeEnv = TicTacToeEnv()
            eval_opponent: RandomOpponent = RandomOpponent()
            ql_eval: dict[str, float] = evaluate_agent(eval_env, trained_ql.greedy_policy_fn(), eval_opponent, n_eval, current_seed)
            baseline_eval_env: TicTacToeEnv = TicTacToeEnv()
            baseline_eval_opponent: RandomOpponent = RandomOpponent()
            rq_eval: dict[str, float] = evaluate_agent(baseline_eval_env, baseline_agent.greedy_policy_fn(), baseline_eval_opponent, n_eval, current_seed)
            setting_str: str = f'learning_rate={learning_rate};epsilon={epsilon};gamma={gamma}'
            for metric in _METRICS:
                raw_rows.append({'method': Q_LEARNING_METHOD, 'metric': metric, 'value': float(ql_eval[metric]), 'setting': setting_str})
                raw_rows.append({'method': RANDOMIZED_Q_METHOD, 'metric': metric, 'value': float(rq_eval[metric]), 'setting': setting_str})
    df: pd.DataFrame = pd.DataFrame(raw_rows)
    per_config_rows: list[dict[str, object]] = []
    grouped = df.groupby(['method', 'metric', 'setting'], as_index=False)
    for (method, metric, setting), group in grouped:
        values = group['value'].to_numpy(dtype=float)
        per_config_rows.append({'method': method, 'metric': metric, 'value': float(np.mean(values)), 'std_dev': float(np.std(values, ddof=0)), 'n_runs': int(len(values)), 'setting': ''})
    single_factor_rows: list[dict[str, object]] = []
    for lr_val in LEARNING_RATES_LEVELS:
        lr_prefix = f'learning_rate={lr_val};'
        subset = df[df['setting'].str.startswith(lr_prefix)]
        for metric in _METRICS:
            for method in [Q_LEARNING_METHOD, RANDOMIZED_Q_METHOD]:
                mask = (subset['method'] == method) & (subset['metric'] == metric)
                vals = subset.loc[mask, 'value'].to_numpy(dtype=float)
                if len(vals) > 0:
                    single_factor_rows.append({'method': method, 'metric': metric, 'value': float(np.mean(vals)), 'std_dev': float(np.std(vals, ddof=0)), 'n_runs': int(len(vals)), 'setting': f'learning_rate={lr_val}'})
    for eps_val in EPSILONS_LEVELS:
        eps_prefix = f'epsilon={eps_val};'
        subset = df[df['setting'].str.contains(f';{eps_prefix}', regex=False)]
        subset2 = df[df['setting'].str.startswith(eps_prefix.replace('epsilon=', ''))]
        for metric in _METRICS:
            for method in [Q_LEARNING_METHOD, RANDOMIZED_Q_METHOD]:
                combined = pd.concat([subset, subset2])
                mask = (combined['method'] == method) & (combined['metric'] == metric)
                vals = combined.loc[mask, 'value'].to_numpy(dtype=float)
                if len(vals) > 0:
                    single_factor_rows.append({'method': method, 'metric': metric, 'value': float(np.mean(vals)), 'std_dev': float(np.std(vals, ddof=0)), 'n_runs': int(len(vals)), 'setting': f'epsilon={eps_val}'})
    for gamma_val in GAMMAS_LEVELS:
        gamma_prefix = f'gamma={gamma_val}'
        subset = df[df['setting'].str.contains(gamma_prefix, regex=False)]
        for metric in _METRICS:
            for method in [Q_LEARNING_METHOD, RANDOMIZED_Q_METHOD]:
                mask = (subset['method'] == method) & (subset['metric'] == metric)
                vals = subset.loc[mask, 'value'].to_numpy(dtype=float)
                if len(vals) > 0:
                    single_factor_rows.append({'method': method, 'metric': metric, 'value': float(np.mean(vals)), 'std_dev': float(np.std(vals, ddof=0)), 'n_runs': int(len(vals)), 'setting': f'gamma={gamma_val}'})
    global_rows: list[dict[str, object]] = []
    for (method, metric), group in df.groupby(['method', 'metric']):
        config_means: np.ndarray = group.groupby('setting')['value'].mean().to_numpy(dtype=float)
        global_rows.append({'method': method, 'metric': metric, 'value': float(np.mean(config_means)), 'std_dev': float(np.std(config_means, ddof=0)), 'n_runs': int(len(config_means)), 'setting': ''})
    all_rows: list[dict[str, object]] = per_config_rows + single_factor_rows + global_rows
    out_df: pd.DataFrame = pd.DataFrame(all_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    out_df.to_csv('results.csv', index=False)
