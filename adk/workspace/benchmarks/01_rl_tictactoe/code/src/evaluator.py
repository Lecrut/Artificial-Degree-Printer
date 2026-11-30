"""Evaluates trained and baseline agents by simulating matches and calculating success metrics."""
import random
from src.environment import TicTacToeEnvironment
from src.random_agent import RandomAgent
from academic_blueprint.parameters import EVALUATION_EPISODES

def evaluate_agents(agent: object, seed: int) -> dict[str, float]:
    """Evaluates the performance of the provided `agent` by playing `EVALUATION_EPISODES` matches against a random opponent."""
    rng = random.Random(seed)
    wins = 0
    draws = 0
    for _ in range(EVALUATION_EPISODES):
        env = TicTacToeEnvironment()
        env.reset()
        while not env.done:
            valid_actions = env.get_valid_actions()
            if not valid_actions:
                break
            if env.current_player == 1:
                action = agent.choose_action(env.board, valid_actions)
            else:
                action = rng.choice(valid_actions)
            env.step(action)
        winner = env.check_winner()
        if winner == 1:
            wins += 1
        elif winner == -1:
            draws += 1
    win_rate = wins / EVALUATION_EPISODES
    draw_rate = draws / EVALUATION_EPISODES
    return {'win_rate': win_rate, 'draw_rate': draw_rate}
