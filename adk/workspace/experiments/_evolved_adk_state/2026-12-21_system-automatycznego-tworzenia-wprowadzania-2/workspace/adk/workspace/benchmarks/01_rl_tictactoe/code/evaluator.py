"""Evaluates trained agents by running games against the random opponent and computing win rate, draw rate, and loss rate metrics across evaluation games."""
from scipy import stats
import numpy as np
from parameters import SEED_BASE, N_EVAL_GAMES
from tic_tac_toe import TicTacToeEnv, RandomOpponent, AGENT_MARK, OPPONENT_MARK, N_CELLS
from typing import Callable

def evaluate_agent(env: TicTacToeEnv, policy_fn: Callable[[tuple[int, ...], list[int]], int], opponent: RandomOpponent, n_games: int=N_EVAL_GAMES, seed: int=SEED_BASE) -> dict[str, float]:
    """Runs n_games complete tic-tac-toe episodes and returns a dict with keys 'win_rate', 'draw_rate', 'loss_rate', each a float in [0.0, 1.0] representing the proportion of games with that outcome. The policy_fn is a two-argument callable accepting (observation: tuple[int, ...], valid_actions: list[int]) and returning an int action, matching the callables produced by QLearningAgent.greedy_policy_fn() and RandomizedQAgent.greedy_policy_fn(). Before each agent move the evaluator calls env.get_valid_actions(observation) to obtain the list of legal actions and passes both the observation and this list to policy_fn. The opponent parameter is accepted for interface consistency but is not called during the game loop; TicTacToeEnv.step() internally selects and executes a random opponent move after each agent action, so both sides play in every episode. A game outcome is determined by the final reward from the environment: +1.0 is a win, -1.0 is a loss, 0.0 is a draw. The environment is reset with the given seed before each game to ensure reproducibility: two calls with the same seed and same policy_fn produce identical results. If n_games is 0, returns all rates as 0.0. Does not modify the environment's internal learning state or the opponent's parameters."""
    if n_games == 0:
        return {'win_rate': 0.0, 'draw_rate': 0.0, 'loss_rate': 0.0}
    wins = 0
    draws = 0
    losses = 0
    for i in range(n_games):
        obs, _ = env.reset(seed=seed + i)
        done = False
        last_reward = 0.0
        while not done:
            valid_actions = env.get_valid_actions(obs)
            action = policy_fn(obs, valid_actions)
            obs, reward, terminated, truncated, _ = env.step(action)
            last_reward = reward
            done = terminated or truncated
        if last_reward == 1.0:
            wins += 1
        elif last_reward == -1.0:
            losses += 1
        else:
            draws += 1
    return {'win_rate': wins / n_games, 'draw_rate': draws / n_games, 'loss_rate': losses / n_games}

def evaluate_batch(results_list: list[dict[str, float]], env: TicTacToeEnv, opponent: RandomOpponent, n_games: int=N_EVAL_GAMES, seed: int=SEED_BASE) -> dict[str, float]:
    """Aggregates a list of per-configuration evaluation result dicts (each produced by evaluate_agent) into summary statistics. Each element of results_list must contain keys 'win_rate', 'draw_rate', 'loss_rate'. Returns a dict with keys 'mean_win_rate', 'std_win_rate', 'mean_draw_rate', 'std_draw_rate', 'mean_loss_rate', 'std_loss_rate', each a float. Standard deviations use the population formula (ddof=0). If results_list is empty, all values are 0.0. The env, opponent, n_games, and seed parameters are accepted for interface consistency but are not used in aggregation; they exist so callers can pass them uniformly alongside evaluate_agent results without branching logic."""
    import numpy as np
    if not results_list:
        return {'mean_win_rate': 0.0, 'std_win_rate': 0.0, 'mean_draw_rate': 0.0, 'std_draw_rate': 0.0, 'mean_loss_rate': 0.0, 'std_loss_rate': 0.0}
    win_rates = [r['win_rate'] for r in results_list]
    draw_rates = [r['draw_rate'] for r in results_list]
    loss_rates = [r['loss_rate'] for r in results_list]
    return {'mean_win_rate': float(np.mean(win_rates)), 'std_win_rate': float(np.std(win_rates, ddof=0)), 'mean_draw_rate': float(np.mean(draw_rates)), 'std_draw_rate': float(np.std(draw_rates, ddof=0)), 'mean_loss_rate': float(np.mean(loss_rates)), 'std_loss_rate': float(np.std(loss_rates, ddof=0))}
ALPHA_DEFAULT: float = 0.05
SMALL_SAMPLE_THRESHOLD: int = 30

def statistical_comparison(config_seed_rates: dict[str, list[float]], alpha: float=ALPHA_DEFAULT) -> dict[str, float | bool]:
    """Performs a two-sample significance test between two groups of per-seed win rates.

    Uses Mann-Whitney U test when either group has fewer than _SMALL_SAMPLE_THRESHOLD
    observations, otherwise Welch's t-test. Returns a dict with key 'test_statistic'
    (the U statistic or t statistic depending on the test used), 'p_value', 'significant'
    flag, and 'effect_size' (Cohen's d).
    """
    keys = list(config_seed_rates.keys())
    if len(keys) != 2:
        raise ValueError('config_seed_rates must have exactly two keys')
    group1 = np.array(config_seed_rates[keys[0]], dtype=float)
    group2 = np.array(config_seed_rates[keys[1]], dtype=float)
    if len(group1) == 0 or len(group2) == 0:
        return {'test_statistic': 0.0, 'p_value': 1.0, 'significant': False, 'effect_size': 0.0}
    var1 = np.var(group1, ddof=1) if len(group1) > 1 else 0.0
    var2 = np.var(group2, ddof=1) if len(group2) > 1 else 0.0
    total_var = var1 + var2
    mean_diff = np.mean(group1) - np.mean(group2)
    if total_var == 0.0:
        if mean_diff == 0.0:
            p_value = 1.0
            test_stat = 0.0
            effect_size = 0.0
        else:
            test_stat = float('inf') if mean_diff > 0 else float('-inf')
            p_value = 0.0
            effect_size = float('inf') if mean_diff > 0 else float('-inf')
        return {'test_statistic': float(test_stat), 'p_value': float(p_value), 'significant': bool(p_value < alpha), 'effect_size': float(effect_size)}
    if len(group1) < _SMALL_SAMPLE_THRESHOLD or len(group2) < _SMALL_SAMPLE_THRESHOLD:
        result = stats.mannwhitneyu(group1, group2, alternative='two-sided')
        test_stat = float(result.statistic)
        p_value = float(result.pvalue)
    else:
        result = stats.ttest_ind(group1, group2, equal_var=False)
        test_stat = float(result.statistic)
        p_value = float(result.pvalue)
    n1 = len(group1)
    n2 = len(group2)
    pooled_std = np.sqrt(((n1 - 1) * var1 + (n2 - 1) * var2) / (n1 + n2 - 2))
    if pooled_std > 0:
        effect_size = float(mean_diff / pooled_std)
    else:
        effect_size = 0.0
    return {'test_statistic': test_stat, 'p_value': p_value, 'significant': bool(p_value < alpha), 'effect_size': effect_size}
_SMALL_SAMPLE_THRESHOLD: int = 30
