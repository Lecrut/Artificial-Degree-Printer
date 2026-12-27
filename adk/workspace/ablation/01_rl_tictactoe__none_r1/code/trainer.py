"""Orchestrate the training loop and evaluation for the Q-Learning agent: run episodes against a random opponent, update the Q-table, record training progress per episode block, and evaluate the trained agent's performance."""
import numpy as np
from parameters import TRAINING_EPISODES, EPISODE_BLOCK_SIZE
from game import TicTacToeGame
from random_agent import RandomAgent
from qlearning_agent import QLearningAgent

USE_SYMMETRY: bool = True

def train_agent(seed: int, epsilon_strategy: str) -> tuple[QLearningAgent, list[dict]]:
    """Train a QLearningAgent for TRAINING_EPISODES episodes against a RandomAgent opponent. The QLearningAgent plays as player 'X' (moves first), the RandomAgent plays as 'O'. At the start of each episode, reset the game and call agent.set_episode(episode) to advance the exploration schedule. During each episode, both agents alternate selecting actions: before each player's turn the trainer calls agent.set_current_state(game.state_key()) for the Q-learning agent (and game.state_key() is recorded for the opponent's turn context); the selected action is applied via game.step(). After the Q-learning agent's move, call agent.update(state_key, action, reward, next_state_key, next_legal_actions) to perform the Bellman update using the reward and state information from the game step. The Q-learning agent's update is called after every player-X move; the opponent's move uses game.step() without any Q-learning update. Two calls with the same seed and epsilon_strategy produce identical results (fully deterministic given the seed). The returned tuple is (agent, history) where agent is the fully trained QLearningAgent with a populated Q-table, and history is a list of dicts, one per episode block of size EPISODE_BLOCK_SIZE. Each dict has keys: 'block' (int, 0-based block index), 'start_episode' (int, first episode in block), 'end_episode' (int, last episode in block inclusive), 'win_rate' (float in [0, 1]), 'draw_rate' (float in [0, 1]), 'loss_rate' (float in [0, 1]), computed from the outcomes of all episodes in that block. If TRAINING_EPISODES is not evenly divisible by EPISODE_BLOCK_SIZE, the last block contains the remaining episodes. The history list has len(history) == ceil(TRAINING_EPISODES / EPISODE_BLOCK_SIZE) entries. The game uses USE_SYMMETRY=True for state canonicalisation. Returns (QLearningAgent, list[dict])."""
    rng = np.random.default_rng(seed)
    agent = QLearningAgent(epsilon_strategy, total_episodes=TRAINING_EPISODES)
    opponent = RandomAgent()
    game = TicTacToeGame(use_symmetry=USE_SYMMETRY)
    all_outcomes: list[str] = []
    for episode in range(TRAINING_EPISODES):
        game.reset()
        agent.set_episode(episode)
        while not game.is_terminal():
            if game.current_turn == game.player_symbol:
                state_key = game.state_key()
                agent.set_current_state(state_key)
                legal = game.legal_actions()
                action = agent.select_action(legal, rng)
                terminal, reward, player_won = game.step(action)
                next_state_key = game.state_key()
                next_legal = game.legal_actions()
                agent.update(state_key, action, reward, next_state_key, next_legal)
            else:
                legal = game.legal_actions()
                action = opponent.select_action(legal, rng)
                game.step(action)
        winner = _determine_winner(game)
        if winner == game.player_symbol:
            all_outcomes.append('win')
        elif winner == game.opponent_symbol:
            all_outcomes.append('loss')
        else:
            all_outcomes.append('draw')
    history: list[dict] = []
    n_blocks = -(-TRAINING_EPISODES // EPISODE_BLOCK_SIZE)
    for block_idx in range(n_blocks):
        start = block_idx * EPISODE_BLOCK_SIZE
        end = min(start + EPISODE_BLOCK_SIZE, TRAINING_EPISODES)
        block_outcomes = all_outcomes[start:end]
        n = len(block_outcomes)
        wins = block_outcomes.count('win')
        draws = block_outcomes.count('draw')
        losses = block_outcomes.count('loss')
        history.append({'block': block_idx, 'start_episode': start, 'end_episode': end - 1, 'win_rate': wins / n, 'draw_rate': draws / n, 'loss_rate': losses / n})
    return (agent, history)

def evaluate_agent(agent: QLearningAgent, n_episodes: int, seed: int) -> tuple[float, float, float]:
    """Evaluate the trained agent over n_episodes games against a fresh RandomAgent opponent, using only greedy (exploitation) action selection. A new game and agent copies are not made; the same agent instance is reused. For each episode: reset the game, then run the episode with both agents alternating. For the Q-learning agent, set its current state via set_current_state before each select_action call; epsilon is forced to 0 (pure greedy) by directly computing the greedy action from the agent's Q-table without monkey-patching or accessing private attributes. The opponent is a RandomAgent. After each episode, classify the outcome: win if the agent (X) won, draw if the board is full with no winner, loss otherwise. Two calls with the same seed, agent state, and n_episodes return the same result. Returns a tuple (win_rate, draw_rate, loss_rate), each a float in [0, 1] such that win_rate + draw_rate + loss_rate == 1.0 (up to floating-point rounding). If n_episodes is 0, returns (0.0, 0.0, 0.0). The game uses USE_SYMMETRY=True for state canonicalisation."""
    if n_episodes == 0:
        return (0.0, 0.0, 0.0)
    rng = np.random.default_rng(seed)
    opponent = RandomAgent()
    game = TicTacToeGame(use_symmetry=USE_SYMMETRY)
    wins: int = 0
    draws: int = 0
    losses: int = 0
    for _ in range(n_episodes):
        game.reset()
        while not game.is_terminal():
            if game.current_turn == game.player_symbol:
                state_key = game.state_key()
                agent.set_current_state(state_key)
                legal = game.legal_actions()
                q_table = agent.q_table()
                current_q = q_table.get(state_key, {})
                if current_q:
                    action = max(legal, key=lambda a: current_q.get(a, 0.0))
                else:
                    action = legal[0]
                game.step(action)
            else:
                legal = game.legal_actions()
                action = opponent.select_action(legal, rng)
                game.step(action)
        winner = _determine_winner(game)
        if winner == game.player_symbol:
            wins += 1
        elif winner == game.opponent_symbol:
            losses += 1
        else:
            draws += 1
    win_rate: float = wins / n_episodes
    draw_rate: float = draws / n_episodes
    loss_rate: float = losses / n_episodes
    return (win_rate, draw_rate, loss_rate)

def _determine_winner(game: TicTacToeGame) -> str:
    """Return the winning symbol ('X' or 'O') or '' if no winner exists on the board."""
    rows = [[game.board[r * 3 + c] for c in range(3)] for r in range(3)]
    for row in rows:
        if row[0] != '.' and row[0] == row[1] == row[2]:
            return row[0]
    for c in range(3):
        if rows[0][c] != '.' and rows[0][c] == rows[1][c] == rows[2][c]:
            return rows[0][c]
    if rows[0][0] != '.' and rows[0][0] == rows[1][1] == rows[2][2]:
        return rows[0][0]
    if rows[0][2] != '.' and rows[0][2] == rows[1][1] == rows[2][0]:
        return rows[0][2]
    return ''
