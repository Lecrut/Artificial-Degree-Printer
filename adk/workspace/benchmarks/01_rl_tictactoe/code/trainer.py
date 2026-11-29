"""Orchestrates the training loop, running episodes between the Q-learning agent and the random baseline."""
import params
from qlearner import QLearningAgent
from environment import TicTacToeEnv
from baseline import RandomAgent
N_EPISODES: int = params.N_EPISODES

def run_training(seed: int) -> tuple[list[float], QLearningAgent]:
    """Runs the training loop for a single random seed using `params.N_EPISODES`. It creates a fresh TicTacToeEnv, a fresh RandomAgent opponent, and a fresh QLearningAgent configured with hyperparameters from `params` (BOARD_SIZE, ALPHA, GAMMA). The function initializes the environment's seed to `seed` for reproducibility. It runs `params.N_EPISODES` episodes by alternating turns between the agent and the random opponent until the game ends or reaches a max length. It tracks the cumulative reward obtained by the Q-learning agent in each episode, returning it as a list of floats (one per episode). Finally, it returns the tuple `(episode_rewards, trained_agent)`, where `trained_agent` is the QLearningAgent instance after being updated over all episodes."""
    env: TicTacToeEnv = TicTacToeEnv(board_size=params.BOARD_SIZE)
    opponent: RandomAgent = RandomAgent(board_size=params.BOARD_SIZE)
    agent: QLearningAgent = QLearningAgent(
        board_size=params.BOARD_SIZE,
        alpha=params.ALPHA,
        gamma=params.GAMMA
    )
    
    env.reset(seed=seed)
    
    episode_rewards: list[float] = []
    
    for _ in range(N_EPISODES):
        observation = env.reset()
        current_state: tuple[int, ...] = tuple(observation['observation'].tolist())
        episode_reward: float = 0.0
        done = False
        while not done:
            valid_moves: list[int] = observation.get('info', {}).get('valid_moves', [])
            if env.current_player == 1:
                action: int = agent.act(str(current_state), valid_moves)
                next_observation, reward, done, truncated, info = env.step(action)
                episode_reward += reward
                next_state: tuple[int, ...] = tuple(next_observation['observation'].tolist())
                agent.update(str(current_state), action, reward, str(next_state))
            else:
                action = opponent.act(list(observation['observation']), valid_moves)
                next_observation, reward, done, truncated, info = env.step(action)
            current_state = tuple(next_observation['observation'].tolist())
            observation = next_observation
        episode_rewards.append(episode_reward)
    
    return episode_rewards, agent
