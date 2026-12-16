"""Punkt wejścia eksperymentu: przeprowadza siatkowe wyszukiwanie po hiperparametrach Q-Learningu z unikalnymi ziaren losowości na powtórzenie, zapisuje wiersze zarówno dla metody q_learning jak i baseline=random_agent oraz agreguje wyniki do results.csv z kolumną setting."""
import itertools
from pathlib import Path
from typing import Any
import numpy as np
import pandas as pd
from academic_blueprint.parameters import N_TEST_EPISODES, ALPHA_LEVELS, GAMMA_LEVELS, EPSILON_LEVELS, N_SEEDS, N_REPETITIONS
from experiment_runner import run_single_experiment
from tic_tac_toe_env import TicTacToeEnv
from random_agent import RandomAgent
_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate', 'avg_reward']

def run_experiment() -> None:
    """Entrypoint for the full grid-search experiment; writes results.csv in the workspace root."""
    env = TicTacToeEnv()
    n_states: int = env.n_states
    n_actions: int = env.ACTION_SIZE
    rows: list[dict[str, Any]] = []
    combos = list(itertools.product(ALPHA_LEVELS, GAMMA_LEVELS, EPSILON_LEVELS))
    all_ql: dict[str, list[float]] = {m: [] for m in _METRICS}
    all_ra: dict[str, list[float]] = {m: [] for m in _METRICS}
    for alpha, gamma, epsilon in combos:
        setting = f'alpha={alpha};gamma={gamma};epsilon={epsilon}'
        ql_mv: dict[str, list[float]] = {m: [] for m in _METRICS}
        for rep in range(N_REPETITIONS):
            for s in range(N_SEEDS):
                seed = rep * N_SEEDS + s
                result = run_single_experiment(n_states, n_actions, alpha, gamma, epsilon, seed)
                test = result['test_results']
                for metric in _METRICS:
                    val = float(test[metric])
                    ql_mv[metric].append(val)
                    all_ql[metric].append(val)
        n_ql_runs = len(next(iter(ql_mv.values())))
        for metric in _METRICS:
            values = ql_mv[metric]
            std_val = float(np.std(values, ddof=1)) if len(values) > 1 else float('nan')
            rows.append({'method': 'q_learning', 'metric': metric, 'value': float(np.mean(values)), 'std_dev': std_val, 'n_runs': n_ql_runs, 'setting': setting})
        combo_idx = combos.index((alpha, gamma, epsilon))
        ra_rng = np.random.default_rng(combo_idx)
        ra_metrics: dict[str, float] = {'win_rate': 0.0, 'draw_rate': 0.0, 'loss_rate': 0.0, 'total_reward': 0.0}
        for _ep in range(N_TEST_EPISODES):
            ep_seed: int = int(ra_rng.integers(0, 2 ** 31))
            state, _ = env.reset(seed=ep_seed)
            agent = RandomAgent(ra_rng)
            done = False
            total_ep_reward = 0.0
            terminal_reward = 0.0
            while not done:
                action = agent.select_action(state)
                state, reward, terminated, truncated, _info = env.step(action)
                done = terminated or truncated
                total_ep_reward += float(reward)
                if done:
                    terminal_reward = float(reward)
            if terminal_reward > 0:
                ra_metrics['win_rate'] += 1.0
            elif terminal_reward == 0:
                ra_metrics['draw_rate'] += 1.0
            else:
                ra_metrics['loss_rate'] += 1.0
            ra_metrics['total_reward'] += total_ep_reward
        ra_rates: dict[str, float] = {'win_rate': ra_metrics['win_rate'] / N_TEST_EPISODES, 'draw_rate': ra_metrics['draw_rate'] / N_TEST_EPISODES, 'loss_rate': ra_metrics['loss_rate'] / N_TEST_EPISODES, 'avg_reward': ra_metrics['total_reward'] / N_TEST_EPISODES}
        for metric in _METRICS:
            val = float(ra_rates[metric])
            rows.append({'method': 'random_agent', 'metric': metric, 'value': val, 'std_dev': float('nan'), 'n_runs': 1, 'setting': setting})
            all_ra[metric].append(val)
    for metric in _METRICS:
        ql_vals = all_ql[metric]
        rows.append({'method': 'q_learning', 'metric': metric, 'value': float(np.mean(ql_vals)), 'std_dev': float('nan'), 'n_runs': len(ql_vals), 'setting': ''})
        ra_vals = all_ra[metric]
        rows.append({'method': 'random_agent', 'metric': metric, 'value': float(np.mean(ra_vals)), 'std_dev': float('nan'), 'n_runs': len(ra_vals), 'setting': ''})
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df.to_csv(Path('results.csv'), index=False)
