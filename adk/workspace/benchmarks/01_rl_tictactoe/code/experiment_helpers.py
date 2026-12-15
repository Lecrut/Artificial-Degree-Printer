"""Provides helper functions for aggregating raw per-seed experimental results into mean/std summaries and for running the random-vs-random self-play baseline."""
import numpy as np
from tic_tac_toe import TicTacToeEnv, PLAYER_X
from random_agent import RandomAgent, evaluate_random_as_agent
from parameters import N_RANDOM_EPISODES

def aggregate_strategy_results(raw_results: list[dict[str, str | float | None]]) -> list[dict[str, str | float | None]]:
    """Takes a flat list of raw result dicts and returns aggregated result rows grouped by method, metric, and setting."""
    if not raw_results:
        return []
    from collections import defaultdict
    raw_rows: list[dict[str, str | float | None]] = []
    passthrough: list[dict[str, str | float | None]] = []
    for row in raw_results:
        if row.get('std_dev') is None:
            raw_rows.append(row)
        else:
            passthrough.append(row)
    by_method_metric_setting: dict[tuple[str, str, str], list[float | None]] = defaultdict(list)
    for row in raw_rows:
        key = (str(row['method']), str(row['metric']), str(row['setting']))
        val = row.get('value')
        by_method_metric_setting[key].append(float(val) if val is not None else None)
    by_method_metric: dict[tuple[str, str], list[float | None]] = defaultdict(list)
    for (method, metric, setting), values in by_method_metric_setting.items():
        by_method_metric[method, metric].extend(values)

    def _aggregate(values: list[float | None], method: str, metric: str, setting: str) -> dict[str, str | float | None]:
        non_none = [v for v in values if v is not None]
        n = len(non_none)
        if n == 0:
            return {'method': method, 'metric': metric, 'value': None, 'std_dev': None, 'n_runs': 0, 'setting': setting}
        mean = float(np.mean(non_none))
        std = float(np.std(non_none, ddof=1)) if n >= 2 else 0.0
        return {'method': method, 'metric': metric, 'value': mean, 'std_dev': std, 'n_runs': n, 'setting': setting}
    result: list[dict[str, str | float | None]] = []
    for (method, metric), values in sorted(by_method_metric.items()):
        result.append(_aggregate(values, method, metric, ''))
    for (method, metric, setting), values in sorted(by_method_metric_setting.items()):
        result.append(_aggregate(values, method, metric, setting))
    result.extend(passthrough)
    return result

def run_random_baseline() -> dict[str, str | float | None]:
    """Runs a random-vs-random self-play baseline in TicTacToeEnv: creates two independent RandomAgent instances with seed 0 (one for PLAYER_X, one for PLAYER_O) and plays N_RANDOM_EPISODES games via evaluate_random_as_agent, using the agents' select_action methods as the agent callables. Returns a dict with keys: 'method' (str, value 'random'), 'metric' (str, value 'win_rate'), 'value' (float, the win rate of PLAYER_X in [0.0, 1.0], serving as a theoretical reference — the expected value for a fair symmetric game is approximately 1/3 since PLAYER_X has first-move advantage but both players are random), 'std_dev' (None), 'n_runs' (None), 'setting' (str, empty string). The returned dict has the same schema as a single row in results.csv and is intended to be appended to the aggregated results before writing. Two calls produce identical results (deterministic via fixed seeds)."""
    env = TicTacToeEnv()
    agent_x = RandomAgent(seed=0)
    agent_o = RandomAgent(seed=0)
    win_rate_x, _, _ = evaluate_random_as_agent(env, agent_x.select_action, agent_o.select_action, N_RANDOM_EPISODES, seed=0)
    return {'method': 'random', 'metric': 'win_rate', 'value': float(win_rate_x), 'std_dev': None, 'n_runs': None, 'setting': ''}
