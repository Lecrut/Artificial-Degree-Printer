"""Orchestrate the training and evaluation loops: run episodes between the Q-Learning agent and the random opponent, log per-episode statistics, and trigger periodic evaluation."""
import numpy as np
from parameters import LEARNING_RATE, EVALUATION_INTERVAL, EVAL_EPISODES, WIN_REWARD, LOSS_REWARD, DRAW_REWARD, BASELINE_SEED_OFFSET
from game import TicTacToeEnv, N_STATES, N_ACTIONS
from ql_agent import QLearningAgent
from random_agent import RandomAgent
TRAINING_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate', 'mean_episode_length']
EVALUATION_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate', 'mean_episode_length', 'convergence_episode']

def train_agent(seed: int, episodes: int, learning_rate: float=LEARNING_RATE) -> dict:
    """Run a complete training loop for the Q-Learning agent over the given number of episodes.

    Creates a TicTacToeEnv and a QLearningAgent.  For each episode the agent
    interacts with the environment, updates its Q-table, and decays epsilon.
    Periodic evaluation is triggered every EVALUATION_INTERVAL episodes (and
    at the final episode).  Seeds the environment with a deterministic
    per-episode seed so that two calls with the same arguments produce
    identical results.

    Returns a dict with keys: 'training_history', 'evaluation_history',
    'final_win_rate', 'final_draw_rate', 'final_loss_rate', 'agent'.
    """
    env = TicTacToeEnv()
    agent = QLearningAgent(N_STATES, N_ACTIONS, learning_rate=learning_rate)
    training_history: list[dict] = []
    evaluation_history: list[dict] = []
    for episode in range(episodes):
        obs, info = env.reset(seed=int(seed) + episode)
        done = False
        episode_length = 0
        while not done:
            legal_actions = info['legal_actions']
            action = agent.select_action(obs, legal_actions)
            next_obs, reward, terminated, truncated, info = env.step(action)
            agent.update(obs, action, reward, next_obs, terminated or truncated)
            obs = next_obs
            done = terminated or truncated
            episode_length += 1
        agent.decay_epsilon()
        if info.get('player_won', False):
            outcome = WIN_REWARD
        elif info.get('is_draw', False):
            outcome = DRAW_REWARD
        else:
            outcome = LOSS_REWARD
        training_history.append({'episode': episode, 'outcome': outcome, 'episode_length': episode_length})
        if (episode + 1) % EVALUATION_INTERVAL == 0 or episode == episodes - 1:
            eval_result = evaluate_agent(agent, env, EVAL_EPISODES, int(seed))
            evaluation_history.append({'episode': episode, 'win_rate': eval_result['win_rate'], 'draw_rate': eval_result['draw_rate'], 'loss_rate': eval_result['loss_rate'], 'mean_episode_length': eval_result['mean_episode_length'], 'convergence_episode': eval_result['convergence_episode']})
    last_eval = evaluation_history[-1]
    return {'training_history': training_history, 'evaluation_history': evaluation_history, 'final_win_rate': last_eval['win_rate'], 'final_draw_rate': last_eval['draw_rate'], 'final_loss_rate': last_eval['loss_rate'], 'agent': agent}

def evaluate_agent(agent: object, env: TicTacToeEnv, n_episodes: int, seed: int) -> dict:
    """Evaluate a Q-Learning agent's current greedy policy over a number of independent episodes.

    Uses the agent's select_action method (canonical policy interface) with
    epsilon temporarily set to zero so that only the highest-Q-value action
    is chosen (no random exploration).  The environment is seeded per episode
    with seed + ep so that opponent moves are deterministic.

    Returns a dict with keys: 'win_rate', 'draw_rate', 'loss_rate',
    'mean_episode_length', 'convergence_episode'.
    """
    wins = 0
    draws = 0
    losses = 0
    total_length = 0
    outcomes: list[float] = []
    saved_epsilon = agent.epsilon
    agent.epsilon = 0.0
    for ep in range(n_episodes):
        obs, info = env.reset(seed=int(seed) + ep)
        done = False
        episode_length = 0
        while not done:
            legal_actions = info['legal_actions']
            action = agent.select_action(obs, legal_actions)
            next_obs, reward, terminated, truncated, info = env.step(action)
            obs = next_obs
            done = terminated or truncated
            episode_length += 1
        if info.get('player_won', False):
            wins += 1
            outcomes.append(1.0)
        elif info.get('is_draw', False):
            draws += 1
            outcomes.append(0.0)
        else:
            losses += 1
            outcomes.append(-1.0)
        total_length += episode_length
    agent.epsilon = saved_epsilon
    convergence_episode: int | None = None
    if n_episodes > 0:
        streak_start = n_episodes
        for i in range(n_episodes - 1, -1, -1):
            if outcomes[i] >= 0.0:
                streak_start = i
            else:
                break
        if streak_start < n_episodes:
            convergence_episode = streak_start
    inv_n = 1.0 / n_episodes if n_episodes > 0 else 0.0
    return {'win_rate': wins * inv_n, 'draw_rate': draws * inv_n, 'loss_rate': losses * inv_n, 'mean_episode_length': total_length * inv_n, 'convergence_episode': convergence_episode}
