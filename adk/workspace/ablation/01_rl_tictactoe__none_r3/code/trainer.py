"""Training loop that pits the Q-Learning agent against the random opponent for a specified number of episodes and manages epsilon schedule updates per episode."""

import numpy as np

from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
from tic_tac_toe_env import REWARD_WIN, PLAYER_X, PLAYER_O, TicTacToeEnv

DEFAULT_CHECKPOINT_INTERVAL: int = 100


def train_agent(
    env: TicTacToeEnv,
    agent: QLearningAgent,
    opponent: RandomAgent,
    num_episodes: int,
    rng: np.random.Generator,
) -> QLearningAgent:
    """Trains the Q-Learning agent by playing num_episodes complete games against the random opponent.

    Resets the environment and agent state at the start of each episode,
    alternates moves between the learning agent (X, PLAYER_X) and the
    random opponent (O, PLAYER_O), and updates the agent's Q-table after
    every half-move via ``agent.update()``.  Returns the same agent object
    with its Q-table updated in place.  If *num_episodes* is 0 the agent is
    returned unmodified.
    """
    if num_episodes <= 0:
        return agent
    for _ in range(num_episodes):
        state, current_player = env.reset()
        agent.reset_episode(num_episodes)
        terminated = False
        while not terminated:
            if current_player == PLAYER_X:
                action = agent.select_action(state)
            else:
                action = opponent.select_action(state)
            prev_state = state
            state, reward, terminated, current_player = env.step(action)
            agent.update(prev_state, action, reward, state, terminated)
    return agent


def record_training_progress(
    agent: QLearningAgent,
    opponent: RandomAgent,
    env: TicTacToeEnv,
    num_episodes: int,
    checkpoint_interval: int,
    rng: np.random.Generator,
) -> list[dict[str, float | int]]:
    """Trains the agent and records sliding-window win rates at every checkpoint.

    Training mechanics are identical to :func:`train_agent`.  At every
    *checkpoint_interval* episodes (and at the final episode) a snapshot is
    appended containing the episode number (1-indexed), the win rate over the
    most recent *checkpoint_interval* episodes, and the agent's current
    epsilon.  Returns an empty list when *num_episodes* is 0.
    """
    if num_episodes <= 0:
        return []
    progress: list[dict[str, float | int]] = []
    win_flags: list[float] = []
    for ep in range(1, num_episodes + 1):
        state, current_player = env.reset()
        agent.reset_episode(num_episodes)
        terminated = False
        reward = 0.0
        while not terminated:
            if current_player == PLAYER_X:
                action = agent.select_action(state)
            else:
                action = opponent.select_action(state)
            prev_state = state
            state, reward, terminated, current_player = env.step(action)
            agent.update(prev_state, action, reward, state, terminated)
        is_win = 1.0 if reward == REWARD_WIN else 0.0
        win_flags.append(is_win)
        if ep % checkpoint_interval == 0 or ep == num_episodes:
            start_idx = max(0, ep - checkpoint_interval)
            window = win_flags[start_idx:ep]
            win_rate = float(sum(window)) / len(window)
            progress.append(
                {
                    "episode": ep,
                    "win_rate": win_rate,
                    "epsilon": agent.current_epsilon,
                }
            )
    return progress
