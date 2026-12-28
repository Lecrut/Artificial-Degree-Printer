"""Procedura treningowa prowadząca rozgrywkę agenta Q-Learning (X) przeciwko losowemu graczowi (O), aktualizująca Q-table i zwracająca historię nagród terminalnych z każdego epizodu."""
import gymnasium as gym
import numpy as np
from game import TicTacToeEnv, EMPTY
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent

def train_agent(env: TicTacToeEnv, agent: QLearningAgent, opponent: RandomAgent, n_episodes: int, seed: int) -> list[float]:
    """Prowadzi n_episodes epizodów gry w kółko i krzyżyk, w których agent Q-Learning gra jako X,
    a losowy gracz O wykonuje ruchy wewnętrznie przez środowisko step.

    Środowisko TicTacToeEnv automatycznie wykonuje losowy ruch gracza O wewnętrznie
    w method step (używając _random_opponent_move). Parametr opponent (RandomAgent)
    jest akceptowany dla zgodności interfejsu modułowego, ale nie jest wywoływany,
    ponieważ obsługa tury gracza O jest zrealizowana przez środowisko.

    Jeśli agent wybrał akcję na zajętym polu, akcja jest pomijana (agent traci turę)
    i wykonywany jest ruch gracza O przez środowisko.

    Args:
        env: Środowisko gry TicTacToeEnv.
        agent: Agent Q-Learning grający jako X.
        opponent: Losowy gracz O (zachowany dla zgodności interfejsu; ruchy O
            realizowane są wewnętrznie przez env.step).
        n_episodes: Liczba epizodów treningowych.
        seed: Ziarno losowe dla powtarzalności.

    Returns:
        Lista nagród terminalnych (długość n_episodes): 1.0 wygrana X,
        0.5 remis, 0.0 przegrana X.
    """
    del opponent
    rewards: list[float] = []
    for episode in range(n_episodes):
        obs, _ = env.reset(seed=seed + episode)
        state: tuple[int, ...] = tuple(obs.flatten())
        done = False
        reward: float = 0.0
        while not done:
            action = agent.select_action(state, training=True)
            row, col = (action // 3, action % 3)
            if env.board[row, col] != EMPTY:
                obs, reward, terminated, truncated, _ = env.step(action)
            else:
                obs, reward, terminated, truncated, _ = env.step(action)
            done = terminated or truncated
            next_state: tuple[int, ...] = tuple(obs.flatten())
            agent.update(state, action, reward, next_state, done)
            state = next_state
        rewards.append(reward)
    return rewards
