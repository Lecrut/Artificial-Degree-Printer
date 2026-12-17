"""Entrypoint that sweeps each hyperparameter factor (learning_rate, epsilon, gamma) one-at-a-time around a shared near-optimal base configuration, trains and evaluates both the q_learning agent and the randomized_q baseline with equal training budgets, and writes tidy results.csv."""
import numpy as np
import pandas as pd
from parameters import LEARNING_RATES_LEVELS, EPSILONS_LEVELS, GAMMAS_LEVELS, N_EPISODES, N_SEEDS, N_EVAL_GAMES, SEED_BASE, SMOKE_OVERRIDES
from tic_tac_toe import TicTacToeEnv, RandomOpponent
from baseline_agent import RandomizedQAgent
from trainer import train_single_config
from evaluator import evaluate_agent

Q_LEARNING_METHOD: str = 'q_learning'
RANDOMIZED_Q_METHOD: str = 'randomized_q'
_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate']


def _build_configs(base_lr: float, base_eps: float, base_gamma: float) -> list[tuple[float, float, float]]:
    """Builds the one-at-a-time (OFAT) hyperparameter configurations for the experiment sweep."""
    seen: set[tuple[float, float, float]] = set()
    configs: list[tuple[float, float, float]] = []
    base: tuple[float, float, float] = (base_lr, base_eps, base_gamma)
    configs.append(base)
    seen.add(base)
    for v in LEARNING_RATES_LEVELS:
        cfg = (v, base_eps, base_gamma)
        if cfg not in seen:
            configs.append(cfg)
            seen.add(cfg)
    for v in EPSILONS_LEVELS:
        cfg = (base_lr, v, base_gamma)
        if cfg not in seen:
            configs.append(cfg)
            seen.add(cfg)
    for v in GAMMAS_LEVELS:
        cfg = (base_lr, base_eps, v)
        if cfg not in seen:
            configs.append(cfg)
            seen.add(cfg)
    return configs


def _train_baseline(env: TicTacToeEnv, agent: RandomizedQAgent, n_episodes: int, seed: int) -> None:
    """Trains a RandomizedQAgent for n_episodes tic-tac-toe episodes against the TicTacToeEnv environment."""
    for ep in range(n_episodes):
        ep_seed: int = seed + ep
        obs, _ = env.reset(seed=ep_seed)
        current_obs: tuple[int, ...] = obs
        done: bool = False
        while not done:
            valid_actions: list[int] = env.get_valid_actions(current_obs)
            action: int = agent.select_action(current_obs, valid_actions)
            next_obs, reward, terminated, truncated, _ = env.step(action)
            done = terminated or truncated
            agent.update(current_obs, action, reward, next_obs, done)
            current_obs = next_obs


def run_experiment() -> None:
    """Entrypoint for the full experiment. Sweeps all levels of each factor, trains/evaluates agents, writes results.csv."""
    n_episodes: int = SMOKE_OVERRIDES.get('N_EPISODES', N_EPISODES)
    n_seeds: int = SMOKE_OVERRIDES.get('N_SEEDS', N_SEEDS)
    n_eval: int = SMOKE_OVERRIDES.get('N_EVAL_GAMES', N_EVAL_GAMES)

    base_lr: float = LEARNING_RATES_LEVELS[1]
    base_eps: float = EPSILONS_LEVELS[0]
    base_gamma: float = GAMMAS_LEVELS[2]
    configs: list[tuple[float, float, float]] = _build_configs(base_lr, base_eps, base_gamma)

    all_rows: list[dict[str, object]] = []

    for lr, eps, gamma in configs:
        setting_str: str = f'learning_rate={lr};epsilon={eps};gamma={gamma}'
        ql_values: dict[str, list[float]] = {m: [] for m in _METRICS}
        rq_values: dict[str, list[float]] = {m: [] for m in _METRICS}

        for seed_idx in range(n_seeds):
            current_seed: int = SEED_BASE + seed_idx
            _, trained_ql = train_single_config(lr, eps, gamma, n_episodes, current_seed)

            baseline_env: TicTacToeEnv = TicTacToeEnv()
            baseline_agent: RandomizedQAgent = RandomizedQAgent(
                learning_rate=lr, gamma=gamma, seed=current_seed
            )
            baseline_agent.reset()
            _train_baseline(baseline_env, baseline_agent, n_episodes, current_seed)

            ql_eval: dict[str, float] = evaluate_agent(
                TicTacToeEnv(), trained_ql.greedy_policy_fn(), RandomOpponent(), n_eval, current_seed
            )
            rq_eval: dict[str, float] = evaluate_agent(
                TicTacToeEnv(), baseline_agent.greedy_policy_fn(), RandomOpponent(), n_eval, current_seed
            )

            for metric in _METRICS:
                ql_values[metric].append(float(ql_eval[metric]))
                rq_values[metric].append(float(rq_eval[metric]))

        # Per-config aggregate rows (mean/std over seeds for this setting)
        for metric in _METRICS:
            ql_arr: np.ndarray = np.array(ql_values[metric], dtype=float)
            rq_arr: np.ndarray = np.array(rq_values[metric], dtype=float)

            all_rows.append({
                'method': Q_LEARNING_METHOD, 'metric': metric,
                'value': float(np.mean(ql_arr)),
                'std_dev': float(np.std(ql_arr, ddof=0)),
                'n_runs': int(n_seeds),
                'setting': setting_str
            })
            all_rows.append({
                'method': RANDOMIZED_Q_METHOD, 'metric': metric,
                'value': float(np.mean(rq_arr)),
                'std_dev': float(np.std(rq_arr, ddof=0)),
                'n_runs': int(n_seeds),
                'setting': setting_str
            })

    # Global aggregate rows (empty setting, aggregated over all configs and seeds)
    for method in [Q_LEARNING_METHOD, RANDOMIZED_Q_METHOD]:
        for metric in _METRICS:
            sub: pd.DataFrame = pd.DataFrame(all_rows)
            mask: pd.Series = (sub['method'] == method) & (sub['metric'] == metric)
            values: np.ndarray = sub.loc[mask, 'value'].to_numpy(dtype=float)
            all_rows.append({
                'method': method, 'metric': metric,
                'value': float(np.mean(values)),
                'std_dev': float(np.std(values, ddof=0)),
                'n_runs': int(len(values)),
                'setting': ''
            })

    out_df: pd.DataFrame = pd.DataFrame(
        all_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    )
    out_df.to_csv('results.csv', index=False)
