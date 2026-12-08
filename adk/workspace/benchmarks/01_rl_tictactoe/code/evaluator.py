"""Evaluates the performance of Q-Learning and baseline agents in the Tic-Tac-Toe environment, calculating win rate, average reward, and convergence metrics."""
import random
from environment import TicTacToeEnv
from agent import QLearningAgent
from baseline import RandomPolicy
from game import get_valid_moves, is_terminal, apply_move, check_winner
from config import NUM_SEEDS, SEEDS, EXPLORATION_RATE_MIN

def evaluate_agent(seed: int, num_episodes: int) -> dict[str, float]:
    """Simulates a number of full games where a QLearningAgent (initialized internally with epsilon set to EXPLORATION_RATE_MIN for greedy exploitation) plays against a RandomPolicy opponent. The agent always plays as X. Returns a dictionary with the following keys: 'win_rate' (float, fraction of games won by the agent), 'average_reward' (float, average sum of rewards received by the agent per game), and 'convergence_step' (float, estimated number of episodes required to reach 95% of the final performance, approximated as 0.0 if no improvement is observed). The provided seed is used to initialize the random generator for the baseline opponent's behavior to ensure reproducibility."""
    agent = QLearningAgent(epsilon=EXPLORATION_RATE_MIN)
    opponent = RandomPolicy(seed=seed)
    env = TicTacToeEnv()
    total_reward = 0.0
    wins = 0
    rewards_history: list[float] = []
    for _ in range(num_episodes):
        state = env.reset()
        episode_reward = 0.0
        while not is_terminal(state):
            action_x = agent.get_action(state, EXPLORATION_RATE_MIN)
            next_state, reward, terminated, _, info = env.step(action_x)
            episode_reward += reward
            agent.update(state, action_x, reward, next_state, int(terminated))
            if terminated:
                break
            valid_moves = get_valid_moves(next_state)
            if not valid_moves:
                break
            action_o = opponent.get_action(valid_moves)
            state_after_o = apply_move(next_state, action_o)
            result = check_winner(state_after_o)
            if is_terminal(state_after_o):
                state = state_after_o
                break
            else:
                state = state_after_o
        final_winner = check_winner(state)
        if final_winner == 'X':
            wins += 1
        total_reward += episode_reward
        rewards_history.append(episode_reward)
    win_rate = wins / num_episodes if num_episodes > 0 else 0.0
    average_reward = total_reward / num_episodes if num_episodes > 0 else 0.0
    if num_episodes > 0 and average_reward != 0.0:
        target_performance = 0.95 * average_reward
        convergence_step = float(num_episodes)
        suffix_sum = sum(rewards_history)
        for i in range(num_episodes):
            if suffix_sum / (num_episodes - i) >= target_performance:
                convergence_step = float(i + 1)
                break
            suffix_sum -= rewards_history[i]
    else:
        convergence_step = 0.0
    return {'win_rate': win_rate, 'average_reward': average_reward, 'convergence_step': convergence_step}

def evaluate_baseline(num_episodes: int) -> dict[str, float]:
    """Simulates a number of full games where a RandomPolicy agent plays as X against another RandomPolicy agent playing as O. Returns a dictionary with the same keys and semantics as evaluate_agent: 'win_rate', 'average_reward', and 'convergence_step'."""
    player_x = RandomPolicy(seed=SEEDS[0])
    player_o = RandomPolicy(seed=SEEDS[1])
    env = TicTacToeEnv()
    total_reward = 0.0
    wins = 0
    rewards_history: list[float] = []
    for _ in range(num_episodes):
        state = env.reset(seed=SEEDS[0])
        episode_reward = 0.0
        while not is_terminal(state):
            valid_moves = get_valid_moves(state)
            if not valid_moves:
                break
            action_x = player_x.get_action(valid_moves)
            next_state, reward, terminated, _, info = env.step(action_x)
            episode_reward += reward
            if terminated:
                state = next_state
                break
            valid_moves_o = get_valid_moves(next_state)
            if not valid_moves_o:
                state = next_state
                break
            action_o = player_o.get_action(valid_moves_o)
            state_after_o = apply_move(next_state, action_o)
            if is_terminal(state_after_o):
                state = state_after_o
            else:
                state = state_after_o
        final_winner = check_winner(state)
        if final_winner == 'X':
            wins += 1
        total_reward += episode_reward
        rewards_history.append(episode_reward)
    win_rate = wins / num_episodes if num_episodes > 0 else 0.0
    average_reward = total_reward / num_episodes if num_episodes > 0 else 0.0
    if num_episodes > 0 and average_reward != 0.0:
        target_performance = 0.95 * average_reward
        convergence_step = float(num_episodes)
        suffix_sum = sum(rewards_history)
        for i in range(num_episodes):
            if suffix_sum / (num_episodes - i) >= target_performance:
                convergence_step = float(i + 1)
                break
            suffix_sum -= rewards_history[i]
    else:
        convergence_step = 0.0
    return {'win_rate': win_rate, 'average_reward': average_reward, 'convergence_step': convergence_step}
