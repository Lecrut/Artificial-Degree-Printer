"""Orkiestracja procesu trenowania agenta Q-Learning oraz zbieranie danych treningowych dla analizy statystycznej."""
import random
from agent import QLearningAgent
from config import EXPLORATION_RATE_DECAY, EXPLORATION_RATE_INITIAL, EXPLORATION_RATE_MIN, NUM_TRAINING_EPISODES, SEEDS
from environment import TicTacToeEnv

def train_agent(seed: int) -> dict:
    """Uruchamia proces treningowy agenta Q-Learning dla podanego seeda.

    Zwraca słownik zawierający:
    - 'training_rewards': lista float ze średnią nagrodą za krok w każdym epizodzie
    - 'win_counts': lista int z liczbą zwycięstw za każdy epizod
    - 'convergence_step': int, indeks epizodu, w którym agent osiągnął stabilny wysoki poziom wygrywania

    Funkcja jest deterministyczna dla danego seeda.
    """
    from config import REWARD_WIN
    _CONVERGENCE_WINDOW_SIZE = 100
    _CONVERGENCE_THRESHOLD = 0.9
    rng = random.Random(seed)
    env = TicTacToeEnv()
    agent = QLearningAgent(epsilon=EXPLORATION_RATE_INITIAL)
    training_rewards: list[float] = []
    win_counts: list[int] = []
    convergence_step: int = NUM_TRAINING_EPISODES
    epsilon = EXPLORATION_RATE_INITIAL
    for episode in range(NUM_TRAINING_EPISODES):
        state = env.reset(seed=rng.randint(0, 2 ** 31 - 1))
        episode_reward = 0.0
        step_count = 0
        wins = 0
        while True:
            action = agent.get_action(state, epsilon)
            next_state, reward, terminated, truncated, info = env.step(action)
            agent.update(state, action, reward, next_state, 1 if terminated or truncated else 0)
            episode_reward += reward
            step_count += 1
            state = next_state
            if reward == REWARD_WIN:
                wins += 1
            if terminated or truncated:
                break
        training_rewards.append(episode_reward / step_count)
        win_counts.append(wins)
        if epsilon > EXPLORATION_RATE_MIN:
            epsilon = max(epsilon * EXPLORATION_RATE_DECAY, EXPLORATION_RATE_MIN)
        if episode >= _CONVERGENCE_WINDOW_SIZE and convergence_step == NUM_TRAINING_EPISODES:
            recent_wins = win_counts[-_CONVERGENCE_WINDOW_SIZE:]
            recent_wins_rate = sum((1 for w in recent_wins if w > 0)) / _CONVERGENCE_WINDOW_SIZE
            if recent_wins_rate >= _CONVERGENCE_THRESHOLD:
                convergence_step = episode - _CONVERGENCE_WINDOW_SIZE + 1
    return {'training_rewards': training_rewards, 'win_counts': win_counts, 'convergence_step': convergence_step}
