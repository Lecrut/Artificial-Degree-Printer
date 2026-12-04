"""Orkiestruje proces uczenia agenta Q-Learning w grze kółko i krzyżyk, koordynując interakcję agenta uczącego z agentem losowym w środowisku TicTacToeEnvironment."""
from ttt_environment import TicTacToeEnvironment
from q_learning_agent import QLearningAgent
from random_agent import RandomAgent
from parameters import ALPHA, GAMMA, EPSILON_START, EPSILON_END, N_CELLS

def run_training(episodes: int, seed: int) -> list[float]:
    """Uruchamia procedurę treningu agenta Q-Learning przez zadaną liczbę epizodów. Inicjalizuje środowisko TicTacToeEnvironment, agenta QLearningAgent (z parametrami ALPHA, GAMMA, początkowym EPSILON_START) oraz agenta losowego RandomAgent z zadanym seedem. W każdym epizodzie symulowana jest pełna partia: agent Q-Learning wykonuje ruch (gracz 1), a następnie agent losowy wykonuje ruch (gracz 2) przez wywołanie TicTacToeEnvironment.step(action, opponent_action). Epsilon jest liniowo zmniejszany od EPSILON_START do EPSILON_END na przestrzeni wszystkich epizodów. Zwraca listę floats o długości episodes, gdzie i-ty element to sumaryczna nagroda (reward) otrzymana przez agenta Q-Learning w i-tym epizodzie. Wartości wynoszą 1.0 (wygrana agenta), -1.0 (przegrana agenta) lub 0.0 (remis/nieterminacja w standardowym TTT). Funkcja jest deterministyczna dla zadanych parametrów i seed."""
    env = TicTacToeEnvironment()
    agent = QLearningAgent(N_CELLS, N_CELLS, ALPHA, GAMMA, EPSILON_START)
    random_agent = RandomAgent(seed=seed)
    rewards: list[float] = []
    for ep in range(episodes):
        state, info = env.reset()
        total_reward: float = 0.0
        done: bool = False
        epsilon: float = EPSILON_START + (EPSILON_END - EPSILON_START) * (ep / max(episodes - 1, 1))
        while not done:
            valid_actions = env.valid_actions()
            if not valid_actions:
                break
            action = agent.select_action(state, epsilon)
            opp_valid_actions = env.valid_actions()
            opponent_action = random_agent.select_action(opp_valid_actions)
            next_state, reward, done, _ = env.step(action, opponent_action)
            agent.learn(state, action, reward, next_state, done)
            total_reward += reward
            state = next_state
        rewards.append(total_reward)
    return rewards
