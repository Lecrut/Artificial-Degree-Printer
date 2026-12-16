"""Evaluates trained agents by running games against the random opponent and computing win rate, draw rate, and loss rate metrics across evaluation games."""
from parameters import SEED_BASE, N_EVAL_GAMES
from tic_tac_toe import TicTacToeEnv, RandomOpponent, AGENT_MARK, OPPONENT_MARK, N_CELLS
from typing import Callable

def evaluate_agent(env: TicTacToeEnv, policy_fn: Callable[[tuple[int, ...], list[int]], int], opponent: RandomOpponent, n_games: int=N_EVAL_GAMES, seed: int=SEED_BASE) -> dict[str, float]:
    """Runs n_games complete tic-tac-toe episodes and returns a dict with keys 'win_rate', 'draw_rate', 'loss_rate', each a float in [0.0, 1.0] representing the proportion of games with that outcome. The policy_fn is a two-argument callable accepting (observation: tuple[int, ...], valid_actions: list[int]) and returning an int action, matching the callables produced by QLearningAgent.greedy_policy_fn() and RandomizedQAgent.greedy_policy_fn(). Before each agent move the evaluator calls env.get_valid_actions(observation) to obtain the list of legal actions and passes both the observation and this list to policy_fn. A game outcome is determined by the final reward from the environment: +1.0 is a win, -1.0 is a loss, 0.0 is a draw. The environment is reset with the given seed before each game to ensure reproducibility: two calls with the same seed and same policy_fn produce identical results. If n_games is 0, returns all rates as 0.0. Does not modify the environment's internal learning state or the opponent's parameters."""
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
