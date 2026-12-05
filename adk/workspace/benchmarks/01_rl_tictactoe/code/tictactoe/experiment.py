"""Runs the training and evaluation experiment for Q-Learning and Random agents, comparing their performance via win_rate and avg_moves across multiple seeds, and writes the aggregated results to results.csv."""
import random
from tictactoe.game import TicTacToeGame
from tictactoe.baseline import RandomAgent
from tictactoe.agent import QLearningAgent
from tictactoe.parameters import (
    LEARNING_RATE,
    DISCOUNT_FACTOR,
    EXPLORATION_RATE,
    TOTAL_EPISODES,
    EVALUATION_EPISODES,
    NUM_SEEDS,
    SEEDS,
    EPSILON_DECAY,
    EPSILON_MIN,
    NUM_ACTIONS,
)
import pandas as pd


def run_experiment() -> None:
    """Runs the training and evaluation experiment for Q-Learning and Random agents, comparing their performance via win_rate and avg_moves across multiple seeds, and writes the aggregated results to results.csv."""
    all_results = {
        'q_learning': {'win_rate': [], 'avg_moves': []},
        'random': {'win_rate': [], 'avg_moves': []},
    }
    for seed in SEEDS:
        random.seed(seed)
        agent = QLearningAgent()
        game = TicTacToeGame()
        for _ in range(TOTAL_EPISODES):
            game.reset()
            while not game.is_terminal():
                if game.get_player() == 1:
                    state = game.state_hash()
                    legal_moves = game.legal_moves()
                    action = agent.choose_action(state, legal_moves)
                    move, reward, done, terminated, info = game.step(action)
                    next_state = game.state_hash()
                    agent.update(state, action, reward, next_state, done)
                    agent.decay_epsilon()
                else:
                    opponent = RandomAgent()
                    action = opponent.choose_action(game)
                    game.step(action)
        
        eval_epsilon = EPSILON_MIN
        if agent.epsilon() > eval_epsilon:
            agent.epsilon = eval_epsilon

        eval_game = TicTacToeGame()
        q_wins = 0
        q_moves_list = []
        random_wins = 0
        random_moves_list = []

        for _ in range(EVALUATION_EPISODES):
            eval_game.reset()
            moves = 0
            while not eval_game.is_terminal():
                if eval_game.get_player() == 1:
                    state = eval_game.state_hash()
                    legal_moves = eval_game.legal_moves()
                    action = agent.choose_action(state, legal_moves)
                    eval_game.step(action)
                    moves += 1
                else:
                    opponent = RandomAgent()
                    action = opponent.choose_action(eval_game)
                    eval_game.step(action)
                    moves += 1
            winner = eval_game.get_winner()
            if winner == 1:
                q_wins += 1
            q_moves_list.append(moves)

            eval_game.reset()
            moves = 0
            random_agent1 = RandomAgent()
            random_agent2 = RandomAgent()
            while not eval_game.is_terminal():
                if eval_game.get_player() == 1:
                    action = random_agent1.choose_action(eval_game)
                    eval_game.step(action)
                    moves += 1
                else:
                    action = random_agent2.choose_action(eval_game)
                    eval_game.step(action)
                    moves += 1
            winner = eval_game.get_winner()
            if winner == 1:
                random_wins += 1
            random_moves_list.append(moves)

        all_results['q_learning']['win_rate'].append(q_wins / EVALUATION_EPISODES)
        all_results['q_learning']['avg_moves'].append(sum(q_moves_list) / EVALUATION_EPISODES)
        all_results['random']['win_rate'].append(random_wins / EVALUATION_EPISODES)
        all_results['random']['avg_moves'].append(sum(random_moves_list) / EVALUATION_EPISODES)

    rows = []
    for method in ['q_learning', 'random']:
        for metric in ['win_rate', 'avg_moves']:
            values = all_results[method][metric]
            mean_val = sum(values) / len(values) if values else 0.0
            if len(values) > 1:
                variance = sum(((x - mean_val) ** 2 for x in values)) / (len(values) - 1)
                std_val = variance ** 0.5
            else:
                std_val = 0.0
            rows.append({
                'method': method,
                'metric': metric,
                'value': mean_val,
                'std_dev': std_val,
                'n_runs': len(values),
                'setting': '',
            })
    
    df = pd.DataFrame(rows)
    df.to_csv('results.csv', index=False)