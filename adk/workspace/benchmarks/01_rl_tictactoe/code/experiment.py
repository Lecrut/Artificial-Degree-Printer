"""Entrypoint that orchestrates repeated train-then-evaluate runs across all configured seeds, aggregates win_rate, draw_rate, and loss_rate metrics for the q_learning agent and a uniform-random baseline, and writes results.csv to the workspace root."""
import numpy as np
import pandas as pd
from parameters import SEEDS, EVAL_EPISODES, N_REPEATS
from trainer import train_agent
from evaluator import evaluate
from random_agent import RandomAgent
from game import PLAYER_X, PLAYER_O, EMPTY, ALL_WINNING_LINES


def _check_winner(state: int) -> str | None:
    """Returns 'X', 'O', or 'draw' if the board state has a winner or is full, else None."""
    board = [(state // (3 ** i)) % 3 for i in range(9)]
    for line in ALL_WINNING_LINES:
        if board[line[0]] != EMPTY and board[line[0]] == board[line[1]] == board[line[2]]:
            return 'X' if board[line[0]] == PLAYER_X else 'O'
    if all(cell != EMPTY for cell in board):
        return 'draw'
    return None


def run_experiment() -> None:
    """Orchestrates the full experiment: for each seed in SEEDS, trains a Q-Learning agent, evaluates it, and evaluates a random baseline, then writes aggregated results to results.csv."""
    rows: list[dict[str, str | float | int]] = []

    for seed in SEEDS:
        # Q-Learning: train then evaluate
        q_table, _converged_episode = train_agent(seed)
        ql_metrics = evaluate(q_table, seed)
        for metric in ('win_rate', 'draw_rate', 'loss_rate'):
            rows.append({
                'method': 'q_learning',
                'metric': metric,
                'value': float(ql_metrics[metric]),
                'std_dev': '',
                'n_runs': '',
                'setting': f'seed={seed}',
            })

        # Random baseline: X-agent vs O-agent, both random
        rng_x = np.random.default_rng(seed)
        rng_o = np.random.default_rng(seed + 1000000)
        agent_x = RandomAgent(rng=rng_x)
        agent_o = RandomAgent(rng=rng_o)

        wins = 0
        draws = 0
        losses = 0

        for _ in range(EVAL_EPISODES):
            state = 0  # all cells EMPTY (base-3 encoding: all digits 0)
            current_player = PLAYER_X
            outcome: str | None = None

            while outcome is None:
                if current_player == PLAYER_X:
                    action = agent_x.select_action(state)
                else:
                    action = agent_o.select_action(state)

                board = [(state // (3 ** i)) % 3 for i in range(9)]
                board[action] = current_player
                state = sum(board[i] * (3 ** i) for i in range(9))

                outcome = _check_winner(state)
                if outcome is not None:
                    break

                current_player = PLAYER_O if current_player == PLAYER_X else PLAYER_X

            if outcome == 'X':
                wins += 1
            elif outcome == 'O':
                losses += 1
            else:
                draws += 1

        total = EVAL_EPISODES
        rand_metrics = {
            'win_rate': wins / total,
            'draw_rate': draws / total,
            'loss_rate': losses / total,
        }
        for metric in ('win_rate', 'draw_rate', 'loss_rate'):
            rows.append({
                'method': 'random',
                'metric': metric,
                'value': float(rand_metrics[metric]),
                'std_dev': '',
                'n_runs': '',
                'setting': f'seed={seed}',
            })

    # Per-seed rows
    df_per_seed = pd.DataFrame(rows)

    # Aggregate rows: mean, std (ddof=1, 0.0 for single seed), n_runs
    agg_rows: list[dict[str, str | float | int]] = []
    for method in ('q_learning', 'random'):
        for metric in ('win_rate', 'draw_rate', 'loss_rate'):
            mask = (df_per_seed['method'] == method) & (df_per_seed['metric'] == metric)
            values = df_per_seed.loc[mask, 'value'].astype(float).values
            mean_val = float(np.mean(values))
            std_val = float(np.std(values, ddof=1)) if len(values) > 1 else 0.0
            agg_rows.append({
                'method': method,
                'metric': metric,
                'value': mean_val,
                'std_dev': std_val,
                'n_runs': N_REPEATS,
                'setting': '',
            })

    df_agg = pd.DataFrame(agg_rows)
    df = pd.concat([df_per_seed, df_agg], ignore_index=True)
    df.to_csv('results.csv', index=False)
