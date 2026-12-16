"""Combines the tic-tac-toe environment, the Q-Learning agent and the random agent into a single training-and-evaluation run, returning per-episode training metrics and aggregate test metrics for one hyperparameter configuration and random seed."""
from academic_blueprint.parameters import TRAINING_EPISODES, TEST_EPISODES
import numpy as np
from tic_tac_toe_env import WIN_REWARD, LOSS_REWARD, TicTacToeEnv
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
TRAIN_REPORT_INTERVAL: int = 100
TRAIN_WINDOW: int = 50

def run_single_experiment(n_states: int, n_actions: int, alpha: float, gamma: float, epsilon: float, seed: int) -> dict:
    """Trains a Q-Learning agent (always as player X) against a random opponent (player O) for TRAINING_EPISODES episodes, then evaluates the trained greedy policy against the random opponent for TEST_EPISODES episodes."""
    rng = np.random.default_rng(seed)
    env = TicTacToeEnv()
    agent = QLearningAgent(n_states, n_actions, alpha, gamma, epsilon, rng)
    opponent = RandomAgent(rng)
    outcomes: list[str] = []
    cumulative_reward: float = 0.0
    train_results: list[dict] = []
    for episode in range(1, TRAINING_EPISODES + 1):
        state, _ = env.reset()
        episode_reward: float = 0.0
        terminal_reward: float | None = None
        done = False
        while not done:
            action = agent.select_action(state)
            next_state, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
            agent.update(state, action, reward, next_state, done)
            episode_reward += reward
            if done:
                terminal_reward = reward
            if not done:
                opp_action = opponent.select_action(next_state)
                state, opp_reward, term, trunc, _ = env.step(opp_action)
                done = term or trunc
                episode_reward += opp_reward
                if done:
                    terminal_reward = opp_reward
        if terminal_reward is not None and terminal_reward == WIN_REWARD:
            outcome = 'win'
        elif terminal_reward is not None and terminal_reward == LOSS_REWARD:
            outcome = 'loss'
        else:
            outcome = 'draw'
        outcomes.append(outcome)
        cumulative_reward += episode_reward
        if episode % TRAIN_REPORT_INTERVAL == 0 or episode == TRAINING_EPISODES:
            window_start = max(0, len(outcomes) - TRAIN_WINDOW)
            window = outcomes[window_start:]
            w_size = len(window)
            train_results.append({'episode': episode, 'window_win_rate': sum((1 for o in window if o == 'win')) / w_size, 'window_loss_rate': sum((1 for o in window if o == 'loss')) / w_size, 'window_draw_rate': sum((1 for o in window if o == 'draw')) / w_size, 'cumulative_reward': cumulative_reward})
    test_wins: int = 0
    test_losses: int = 0
    test_draws: int = 0
    test_episode_rewards: list[float] = []
    agent.epsilon = 0.0
    for _ in range(TEST_EPISODES):
        state, _ = env.reset()
        episode_reward: float = 0.0
        terminal_reward: float | None = None
        done = False
        while not done:
            action = agent.select_action(state)
            board = _decode_state(state)
            if board[action] != 0:
                action = board.index(0)
            next_state, reward, terminated, truncated, info = env.step(action)
            done = terminated or truncated
            episode_reward += reward
            if done:
                terminal_reward = reward
            if not done:
                opp_action = opponent.select_action(next_state)
                state, opp_reward, term, trunc, _ = env.step(opp_action)
                done = term or trunc
                episode_reward += opp_reward
                if done:
                    terminal_reward = opp_reward
        test_episode_rewards.append(episode_reward)
        if terminal_reward is not None and terminal_reward == WIN_REWARD:
            test_wins += 1
        elif terminal_reward is not None and terminal_reward == LOSS_REWARD:
            test_losses += 1
        else:
            test_draws += 1
    total_test = TEST_EPISODES
    test_results: dict = {'win_rate': test_wins / total_test, 'draw_rate': test_draws / total_test, 'loss_rate': test_losses / total_test, 'avg_reward': float(np.mean(test_episode_rewards)), 'n_episodes': TEST_EPISODES}
    return {'train_results': train_results, 'test_results': test_results}

def _decode_state(state: int) -> list[int]:
    """Decodes an encoded board state index into a list of 9 cell values (0=empty, 1=X, 2=O)."""
    digits: list[int] = []
    s = state
    for _ in range(9):
        digits.append(s % 3)
        s //= 3
    return digits[::-1]
