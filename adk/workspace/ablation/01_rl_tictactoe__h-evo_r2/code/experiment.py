"""Entrypoint that sweeps hyperparameter levels across multiple seeds for Q-Learning and Random methods, collects metrics (win_rate, avg_reward, convergence_episode, q_table_size), and writes results.csv in the workspace root."""
import numpy as np
import pandas as pd
from parameters import ALPHA_LEVELS
from parameters import GAMMA_LEVELS
from parameters import EPSILON_LEVELS
from parameters import TRAIN_EPISODES
from parameters import EVAL_EPISODES
from parameters import NUM_SEEDS
from parameters import SMOKE_OVERRIDES
from parameters import LABELS
from tic_tac_toe import TicTacToeEnv, random_policy, REWARD_WIN
from q_learning_agent import QLearningAgent
from trainer import train_agent
DEFAULT_ALPHA: float = 0.1
DEFAULT_GAMMA: float = 0.99
DEFAULT_EPSILON: float = 0.1
SEED_BASE: int = 42
SEED_OFFSET: int = 10000
SMOKE: bool = False
_CONVERGENCE_WINDOW: int = 50
_CONVERGENCE_THRESHOLD: float = 0.0
_MISSING_Q_DEFAULT: float = 0.0

def _evaluate_greedy(alpha: float, gamma: float, epsilon: float, train_episodes: int, eval_episodes: int, train_seed: int, eval_seed: int) -> tuple[float, float, int, int]:
    """Trains via train_agent (which returns a trained agent's q_table), then evaluates greedy policy for eval_episodes.
    Returns (win_rate, avg_reward, convergence_episode, q_table_size)."""
    episode_records = train_agent(alpha, gamma, epsilon, train_episodes, train_seed)
    train_rng = np.random.default_rng(train_seed)
    agent = QLearningAgent(alpha, gamma, epsilon)
    env = TicTacToeEnv()
    for _ in range(train_episodes):
        state, _ = env.reset(seed=train_seed)
        done = False
        while not done:
            legal = env.legal_actions()
            if not legal:
                break
            action = agent.select_action(state, epsilon)
            if action not in legal:
                action = legal[0]
            next_state, reward, terminated, truncated = env.step(action)
            done = terminated or truncated
            agent.update(state, action, reward, next_state, done)
            state = next_state
    q_table_size = len(agent.get_q_table())
    if eval_episodes == 0:
        return (0.0, 0.0, 0, q_table_size)
    eval_env = TicTacToeEnv()
    eval_rng = np.random.default_rng(eval_seed)
    terminal_rewards: list[float] = []
    for offset in range(eval_episodes):
        state, _ = eval_env.reset(seed=eval_seed + offset)
        done = False
        reward = 0.0
        while not done:
            legal = eval_env.legal_actions()
            if not legal:
                break
            q_table = agent.get_q_table()
            q_vals = q_table.get(state, {})
            best_action = min(legal, key=lambda a: (-q_vals.get(a, _MISSING_Q_DEFAULT), a))
            next_state, reward, terminated, truncated = eval_env.step(best_action)
            done = terminated or truncated
            state = next_state
        terminal_rewards.append(reward)
    win_rate = float(sum((1 for r in terminal_rewards if r == REWARD_WIN))) / eval_episodes
    avg_reward = float(np.mean(terminal_rewards))
    convergence_episode = _compute_convergence(terminal_rewards)
    return (win_rate, avg_reward, convergence_episode, q_table_size)

def _evaluate_random(eval_episodes: int, seed: int) -> tuple[float, float, int]:
    """Plays eval_episodes episodes of TicTacToe where both sides select via random_policy with a seeded Generator.
    Returns (win_rate, avg_reward, convergence_episode)."""
    if eval_episodes == 0:
        return (0.0, 0.0, 0)
    rng = np.random.default_rng(seed)
    env = TicTacToeEnv()
    terminal_rewards: list[float] = []
    for _ in range(eval_episodes):
        env.reset()
        done = False
        reward = 0.0
        while not done:
            legal = env.legal_actions()
            if not legal:
                break
            action = random_policy(legal, rng)
            _, reward, terminated, truncated = env.step(action)
            done = terminated or truncated
        terminal_rewards.append(reward)
    win_rate = float(sum((1 for r in terminal_rewards if r == REWARD_WIN))) / eval_episodes
    avg_reward = float(np.mean(terminal_rewards))
    convergence_episode = _compute_convergence(terminal_rewards)
    return (win_rate, avg_reward, convergence_episode)

def _compute_convergence(rewards: list[float]) -> int:
    """Computes the first 1-indexed episode where rolling mean first sustains threshold."""
    n = len(rewards)
    if n == 0:
        return 0
    rolling_means: list[float] = []
    for i in range(n):
        window_start = max(0, i - _CONVERGENCE_WINDOW + 1)
        window = rewards[window_start:i + 1]
        rolling_means.append(float(np.mean(window)))
    for i in range(n):
        if rolling_means[i] >= _CONVERGENCE_THRESHOLD:
            if all((rm >= _CONVERGENCE_THRESHOLD for rm in rolling_means[i:])):
                return i + 1
    return n

def _run_sweep(smoke: bool) -> pd.DataFrame:
    """Performs the full hyperparameter sweep and baseline evaluation.
    Returns a tidy DataFrame."""
    if smoke:
        train_eps = int(SMOKE_OVERRIDES['TRAIN_EPISODES'])
        eval_eps = int(SMOKE_OVERRIDES['EVAL_EPISODES'])
        n_seeds = int(SMOKE_OVERRIDES['NUM_SEEDS'])
    else:
        train_eps = TRAIN_EPISODES
        eval_eps = EVAL_EPISODES
        n_seeds = NUM_SEEDS
    configs: list[dict[str, float]] = [{'alpha': DEFAULT_ALPHA, 'gamma': DEFAULT_GAMMA, 'epsilon': DEFAULT_EPSILON}]
    for level in ALPHA_LEVELS:
        configs.append({'alpha': level, 'gamma': DEFAULT_GAMMA, 'epsilon': DEFAULT_EPSILON})
    for level in GAMMA_LEVELS:
        configs.append({'alpha': DEFAULT_ALPHA, 'gamma': level, 'epsilon': DEFAULT_EPSILON})
    for level in EPSILON_LEVELS:
        configs.append({'alpha': DEFAULT_ALPHA, 'gamma': DEFAULT_GAMMA, 'epsilon': level})
    settings_list: list[str] = ['alpha={};epsilon={};gamma={}'.format(cfg['alpha'], cfg['epsilon'], cfg['gamma']) for cfg in configs]
    metrics = ['win_rate', 'avg_reward', 'convergence_episode', 'q_table_size']
    rows: list[dict[str, object]] = []
    for cfg_idx, cfg in enumerate(configs):
        setting = settings_list[cfg_idx]
        all_win_rates: list[float] = []
        all_avg_rewards: list[float] = []
        all_conv_episodes: list[int] = []
        all_q_sizes: list[int] = []
        for seed in range(n_seeds):
            train_seed = SEED_BASE + seed
            eval_seed = SEED_BASE + seed + SEED_OFFSET
            wr, ar, ce, qs = _evaluate_greedy(cfg['alpha'], cfg['gamma'], cfg['epsilon'], train_eps, eval_eps, train_seed, eval_seed)
            all_win_rates.append(wr)
            all_avg_rewards.append(ar)
            all_conv_episodes.append(ce)
            all_q_sizes.append(qs)
        for metric_name, values in [('win_rate', all_win_rates), ('avg_reward', all_avg_rewards), ('convergence_episode', all_conv_episodes), ('q_table_size', all_q_sizes)]:
            rows.append({'method': 'q_learning', 'metric': metric_name, 'value': float(np.mean(values)), 'std_dev': float(np.std(values, ddof=1)), 'n_runs': n_seeds, 'setting': setting})
    all_random_win_rates: list[float] = []
    for seed in range(n_seeds):
        eval_seed = SEED_BASE + seed + SEED_OFFSET
        wr, _, _ = _evaluate_random(eval_eps, eval_seed)
        all_random_win_rates.append(wr)
    rows.append({'method': 'random', 'metric': 'win_rate', 'value': float(np.mean(all_random_win_rates)), 'std_dev': float(np.std(all_random_win_rates, ddof=1)), 'n_runs': n_seeds, 'setting': ''})
    df = pd.DataFrame(rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    agg_rows: list[dict[str, object]] = []
    mask_q_wr = (df['method'] == 'q_learning') & (df['metric'] == 'win_rate')
    vals_q_wr = df.loc[mask_q_wr, 'value'].tolist()
    agg_rows.append({'method': 'q_learning', 'metric': 'win_rate', 'value': float(np.mean(vals_q_wr)), 'std_dev': float(np.std(vals_q_wr, ddof=1)), 'n_runs': int(df.loc[mask_q_wr, 'n_runs'].sum()), 'setting': ''})
    mask_r_wr = (df['method'] == 'random') & (df['metric'] == 'win_rate')
    vals_r_wr = df.loc[mask_r_wr, 'value'].tolist()
    agg_rows.append({'method': 'random', 'metric': 'win_rate', 'value': float(np.mean(vals_r_wr)), 'std_dev': float(np.std(vals_r_wr, ddof=1)), 'n_runs': int(df.loc[mask_r_wr, 'n_runs'].sum()), 'setting': ''})
    df_agg = pd.DataFrame(agg_rows, columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df = pd.concat([df_agg, df], ignore_index=True)
    return df

def run() -> None:
    """Entrypoint for the full experiment. Calls _run_sweep and writes results.csv."""
    df = _run_sweep(SMOKE)
    df.to_csv('results.csv', index=False)
