import pytest
import numpy as np
from src.ttt_env import TicTacToeEnv


class TestTicTacToeEnv:
    def test_initialization_attributes(self):
        """Test that state_size and action_size are initialized correctly."""
        env = TicTacToeEnv()
        assert hasattr(env, 'state_size')
        assert hasattr(env, 'action_size')
        assert env.action_size == 9
        assert env.state_size > 0

    def test_reset_returns_valid_state(self):
        """Test that reset returns a valid state index and info dict."""
        env = TicTacToeEnv()
        state, info = env.reset(seed=42)
        
        # State should be an integer index within the state space
        assert isinstance(state, int)
        assert 0 <= state < env.state_size
        
        # Info should be a dictionary
        assert isinstance(info, dict)

    def test_reset_determinism_with_seed(self):
        """Test that reset with the same seed produces the same initial state."""
        env = TicTacToeEnv()
        state1, _ = env.reset(seed=123)
        state2, _ = env.reset(seed=123)
        assert state1 == state2

    def test_step_invalid_move_penalty(self):
        """Test that an invalid move (occupied cell) results in a penalty and done."""
        env = TicTacToeEnv()
        env.reset(seed=0)
        
        # First move is always valid (empty board)
        state, reward, terminated, truncated, info = env.step(0)
        
        # Now cell 0 is occupied by X. Playing 0 again should be invalid.
        state2, reward2, terminated2, truncated2, info2 = env.step(0)
        
        assert terminated2 is True
        assert reward2 == -1.0

    def test_step_win_sequence(self):
        """Test that a game terminates and returns a valid reward."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        
        # Run a game to termination using a fixed sequence of valid-looking moves
        # Note: Moves might become invalid if O takes them, but the environment handles it.
        # We just need to check that it terminates and returns a valid reward.
        
        moves = 0
        done = False
        last_reward = 0.0
        
        # Use a simple strategy: try moves 0-8 in order, skipping invalid ones if needed.
        # But step returns penalty if invalid. Let's just run until done.
        for action in range(9):
            state, reward, terminated, truncated, info = env.step(action)
            moves += 1
            last_reward = reward
            if terminated or truncated:
                done = True
                break
            
            # If not done, the game is ongoing. We continue.
            # Since X plays and O plays, the board fills up. Max 9 steps for X?
            # Actually, X plays, O plays. If X makes 5 moves, game is over.
            # So loop for max 5-6 steps is enough. But 9 is safe.

        assert done, "Game did not terminate within max moves"
        assert last_reward in [-1.0, 0.0, 1.0]

    def test_step_returns_correct_types(self):
        env = TicTacToeEnv()
        env.reset(seed=0)
        state, reward, terminated, truncated, info = env.step(0)
        
        assert isinstance(state, int)
        assert isinstance(reward, float)
        assert isinstance(terminated, bool)
        assert isinstance(truncated, bool)
        assert isinstance(info, dict)
