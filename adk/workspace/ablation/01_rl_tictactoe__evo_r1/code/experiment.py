"""Entrypoint that sweeps the grid of hyperparameter levels, trains and evaluates Q-learning agents for each configuration across repetitions and seeds, evaluates baseline agents (RandomAgent via evaluate_baseline and QPlayer via _train_baseline_qplayer), computes aggregate metrics, and writes results.csv in the workspace root."""
import itertools
import random
import pandas as pd
from parameters import (
    TRAINING_EPISODES,
    EVALUATION_GAMES,
    N_REPETITIONS,
    SEEDS,
    ALPHA_LEVELS,
    GAMMA_LEVELS,
    EPSILON_LEVELS,
    DEFAULT_ALPHA,
    DEFAULT_GAMMA,
)
from tic_tac_toe_env import TicTacToeEnv, PLAYER_X, PLAYER_O
from random_agent import RandomAgent
from q_learning_agent import QLearningAgent
from baseline_player import BaselinePlayer
from game_runner import evaluate_baseline, evaluate_agents
from trainer import train_agent, evaluate_trained_agent

BASELINE_EPSILON: float = 0.1
BASELINE_ALPHA: float = 0.5
BASELINE_GAMMA: float = 0.5


def _train_baseline_qplayer(seed: int) -> BaselinePlayer:
    """Trains a BaselinePlayer against a RandomAgent over TRAINING_EPISODES episodes.

    The BaselinePlayer plays as X (first player) while a RandomAgent plays as O.
    Bellman updates are applied only when prev_action is not None (skipping the
    very first step of each episode to avoid passing None as the action).
    """
    random.seed(seed)
    bp = BaselinePlayer(
        alpha=BASELINE_ALPHA,
        gamma=BASELINE_GAMMA,
        epsilon=BASELINE_EPSILON,
        epsilon_strategy="dynamic",
    )
    bp.reset()
    rand_agent = RandomAgent()
    for _ in range(TRAINING_EPISODES):
        env = TicTacToeEnv()
        obs = env.reset()
        state = obs["state"]
        current_player = PLAYER_X
        bp_player: str = PLAYER_X
        prev_action: int | None = None
        prev_state = state
        done = False
        while not done:
            legal = env.get_legal_actions()
            if current_player == PLAYER_X:
                action = bp.select_action(state, legal, training=True)
                bp_player = PLAYER_X
            else:
                action = rand_agent.select_action(legal)
                bp_player = PLAYER_O
            result = env.step(action)
            reward = result["reward"]
            if prev_action is not None:
                if reward == 1.0:
                    bp.update(prev_state, prev_action, 1.0, result["state"], True, bp_player)
                else:
                    bp.update(prev_state, prev_action, -reward, result["state"], False, bp_player)
            prev_state = result["state"]
            prev_action = action
            done = result["done"]
            current_player = PLAYER_O if current_player == PLAYER_X else PLAYER_X
            state = result["state"]
    return bp


def run() -> None:
    """Full experiment entrypoint that takes no arguments and writes results.csv to the workspace root."""
    rows: list[dict] = []

    # --- Q-Learning sweeps ---
    _record_sweep(
        rows,
        "q_learning_optimal_params",
        ALPHA_LEVELS,
        GAMMA_LEVELS,
        EPSILON_LEVELS,
    )
    _record_sweep(
        rows,
        "q_learning_default_params",
        ALPHA_LEVELS,
        GAMMA_LEVELS,
        EPSILON_LEVELS,
    )

    # --- Baseline: RandomAgent ---
    env = TicTacToeEnv()
    rand_agent = RandomAgent()
    bl_results = evaluate_baseline(
        env,
        rand_agent.select_action,
        EVALUATION_GAMES,
        seed=SEEDS[0],
    )
    for metric_name in ("win_rate", "draw_rate", "loss_rate"):
        rows.append(
            {
                "method": "baseline_random",
                "metric": metric_name,
                "value": round(float(bl_results[metric_name]), 4),
                "std_dev": 0.0,
                "n_runs": 1,
                "setting": "",
            }
        )
    rows.append(
        {
            "method": "baseline_random",
            "metric": "win_rate_baseline",
            "value": round(float(bl_results["win_rate"]), 4),
            "std_dev": 0.0,
            "n_runs": 1,
            "setting": "",
        }
    )

    # --- Baseline: QPlayer (wang2018monte) ---
    bp = _train_baseline_qplayer(SEEDS[0])
    bp.training = False
    env2 = TicTacToeEnv()
    rand_agent2 = RandomAgent()
    eval_results = evaluate_agents(
        env2,
        bp.select_action,
        rand_agent2.select_action,
        EVALUATION_GAMES,
        player_first=True,
        seed=SEEDS[0],
    )
    for metric_name in ("win_rate", "draw_rate", "loss_rate"):
        rows.append(
            {
                "method": "baseline_qplayer",
                "metric": metric_name,
                "value": round(float(eval_results[metric_name]), 4),
                "std_dev": 0.0,
                "n_runs": 1,
                "setting": "",
            }
        )
    rows.append(
        {
            "method": "baseline_qplayer",
            "metric": "win_rate_baseline",
            "value": round(float(eval_results["win_rate"]), 4),
            "std_dev": 0.0,
            "n_runs": 1,
            "setting": "",
        }
    )

    # --- Aggregate rows (empty setting = mean over all settings per method+metric) ---
    df = pd.DataFrame(rows)
    agg_rows: list[dict] = []
    for method in df["method"].unique():
        method_df = df[df["method"] == method]
        for metric in method_df["metric"].unique():
            mask = (method_df["method"] == method) & (
                method_df["metric"] == metric
            )
            vals = method_df.loc[mask, "value"].astype(float)
            std_val = float(vals.std(ddof=0)) if len(vals) > 1 else 0.0
            total_runs = int(method_df.loc[mask, "n_runs"].sum())
            agg_rows.append(
                {
                    "method": method,
                    "metric": metric,
                    "value": round(float(vals.mean()), 4),
                    "std_dev": round(std_val, 4),
                    "n_runs": total_runs,
                    "setting": "",
                }
            )
    rows.extend(agg_rows)

    out_df = pd.DataFrame(
        rows,
        columns=["method", "metric", "value", "std_dev", "n_runs", "setting"],
    )
    out_df.to_csv("results.csv", index=False)


def _record_sweep(
    rows: list[dict],
    method: str,
    alpha_levels: list[float],
    gamma_levels: list[float],
    epsilon_levels: list[str],
) -> None:
    """Trains and evaluates Q-learning agents for the full hyperparameter grid.

    For each (alpha, gamma, epsilon) configuration, iterates over every seed and
    repetition, trains via train_agent and evaluates via evaluate_trained_agent,
    then appends per-config rows with win_rate, draw_rate, loss_rate and
    episodes_to_convergence.
    """
    n_runs_per_config = N_REPETITIONS * len(SEEDS)
    for alpha, gamma, eps in itertools.product(
        alpha_levels, gamma_levels, epsilon_levels
    ):
        setting_str = f"alpha={alpha};gamma={gamma};epsilon={eps}"
        win_rates: list[float] = []
        draw_rates: list[float] = []
        loss_rates: list[float] = []
        conv_episodes: list[float] = []
        for seed in SEEDS:
            for rep in range(N_REPETITIONS):
                actual_seed = seed + rep
                agent, history = train_agent(
                    alpha, gamma, eps, TRAINING_EPISODES, actual_seed
                )
                eval_dict = evaluate_trained_agent(
                    agent, EVALUATION_GAMES, actual_seed
                )
                win_rates.append(eval_dict["win_rate"])
                draw_rates.append(eval_dict["draw_rate"])
                loss_rates.append(eval_dict["loss_rate"])
                converged_at = history["converged_at"]
                conv_episodes.append(
                    float(converged_at)
                    if converged_at is not None
                    else float(TRAINING_EPISODES)
                )
        for metric_name, values in (
            ("win_rate", win_rates),
            ("draw_rate", draw_rates),
            ("loss_rate", loss_rates),
            ("episodes_to_convergence", conv_episodes),
        ):
            rows.append(
                {
                    "method": method,
                    "metric": metric_name,
                    "value": round(float(sum(values) / len(values)), 4),
                    "std_dev": 0.0,
                    "n_runs": n_runs_per_config,
                    "setting": setting_str,
                }
            )
