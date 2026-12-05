import random
import pytest
from tictactoe.baseline import RandomAgent
from tictactoe.game import TicTacToeGame


def test_choose_action_returns_legal_move():
    """Test that choose_action returns a valid legal move from the current game state."""
    game = TicTacToeGame()
    game.reset()
    agent = RandomAgent()
    
    legal = game.legal_moves()
    assert legal, "Game should have legal moves immediately after reset"
    
    move = agent.choose_action(game)
    assert isinstance(move, int)
    assert 0 <= move <= 8
    assert move in legal


def test_choose_action_on_terminal_game_returns_minus_one():
    """Test that choose_action returns -1 when the game is terminal and no moves are legal."""
    game = TicTacToeGame()
    game.reset()
    
    # Play a sequence of moves to fill the board or end the game (e.g., X wins with 0, 4, 8)
    moves = [0, 0, 4, 1, 8]
    for move in moves:
        if game.is_terminal():
            break
        legal = game.legal_moves()
        if move in legal:
            game.step(move)
        else:
            # Fallback to first legal move to ensure progress
            if legal:
                game.step(legal[0])

    # Ensure we are in a terminal state
    assert game.is_terminal(), "Game should be terminal after playing winning moves"
    
    agent = RandomAgent()
    move = agent.choose_action(game)
    assert move == -1


def test_choose_action_uniform_distribution_rough_check():
    """Test that choose_action samples from legal moves (basic sanity check for randomness)."""
    results = []
    for _ in range(100):
        game = TicTacToeGame()
        game.reset()
        agent = RandomAgent()
        move = agent.choose_action(game)
        results.append(move)

    # With 9 possible moves and 100 samples, it's extremely unlikely to get only one unique move
    # (Probability of same move 100 times is (1/9)^100) if the agent is truly random.
    assert len(set(results)) > 1
