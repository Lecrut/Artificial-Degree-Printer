"""Executes the training loop for a given hyperparameter configuration, trains a Q-learning agent against a random opponent with convergence tracking, and evaluates the trained agent in evaluation mode."""
import random
from tic_tac_toe_env import TicTacToeEnv
from random_agent import RandomAgent
from q_learning_agent import QLearningAgent
from game_runner import evaluate_agents

CONVERGENCE_WINDOW: int = 500
CONVERGENCE_THRESHOLD: float = 0.5


def train_agent(
    alpha: float,
    gamma: float,
    epsilon_strategy: str,
    training_episodes: int,
    seed: int,
) -> tuple[QLearningAgent, dict]:
    """Trains a QLearningAgent for *training_episodes* episodes against a RandomAgent opponent and returns the trained agent with training history."""
    agent = QLearningAgent(
        alpha=alpha, gamma=gamma,
        epsilon_strategy=epsilon_strategy,
        training_episodes=training_episodes,
    )
    agent.reset()
    if training_episodes == 0:
        return (agent, {
            'training_history': [],
            'converged_at': None,
            'episodes': 0,
        })
    random.seed(seed)
    env = TicTacToeEnv()
    opponent = RandomAgent()
    training_history: list[float] = []
    episode_results: list[float] = []
    for _ in range(training_episodes):
        env_data = env.reset()
        current_player = 'X'
        state = env_data['state']
        legal_actions = env_data['legal_actions']
        done = False
        while not done:
            if current_player == 'X':
                action = agent.select_action(state, legal_actions, True)
                result = env.step(action)
                next_state = result['state']
                reward = result['reward']
                agent.update(state, action, reward, next_state, result['done'])
                done = result['done']
                if not done:
                    current_player = 'O'
                    state = next_state
                    legal_actions = result['legal_actions']
            else:
                action = opponent.select_action(legal_actions)
                result = env.step(action)
                done = result['done']
                if not done:
                    current_player = 'X'
                    state = result['state']
                    legal_actions = result['legal_actions']
        win_value = 0.0
        for i in range(len(state)):
            if state[i] == 'X':
                if win_value == -1.0:
                    break
                win_value = 1.0
            elif state[i] == 'O':
                if win_value == 1.0:
                    break
                win_value = -1.0
        agent.increment_episode()
        episode_results.append(win_value)
        window = episode_results[-CONVERGENCE_WINDOW:]
        win_rate = sum(1 for w in window if w > 0.0) / len(window)
        training_history.append(win_rate)
    converged_at = _find_convergence(training_history)
    return (
        agent,
        {
            'training_history': training_history,
            'converged_at': converged_at,
            'episodes': training_episodes,
        },
    )


def evaluate_trained_agent(
    agent: QLearningAgent,
    evaluation_games: int,
    seed: int,
) -> dict:
    """Evaluates a trained QLearningAgent against a RandomAgent opponent over *evaluation_games* games and returns outcome statistics."""
    if evaluation_games == 0:
        return {
            'win_rate': 0.0, 'draw_rate': 0.0, 'loss_rate': 0.0,
            'n_games': 0, 'wins': 0, 'draws': 0, 'losses': 0,
        }
    env = TicTacToeEnv()
    opponent = RandomAgent()
    random.seed(seed)
    return evaluate_agents(
        env, agent.select_action, opponent.select_action,
        evaluation_games, True, seed,
    )


def _find_convergence(training_history: list[float]) -> int | None:
    """Finds the first episode index where the rolling win rate first sustainedly exceeds CONVERGENCE_THRESHOLD. Returns None if the criterion is never met."""
    if not training_history:
        return None
    min_threshold = CONVERGENCE_THRESHOLD - 0.05
    for i in range(len(training_history)):
        if training_history[i] > CONVERGENCE_THRESHOLD:
            is_violated = False
            for j in range(i + 1, len(training_history)):
                if training_history[j] < min_threshold:
                    is_violated = True
                    break
            if not is_violated:
                return i
    return None
