import numpy as np
import pytest
from environment import TicTacToeEnv
from params import BOARD_SIZE

class TestTicTacToeEnvInit:
    """Tests for TicTacToeEnv.__init__ and board initialization."""

    def test_default_board_size(self):
        """Verify the environment initializes with the default board size from params."""
        env = TicTacToeEnv()
        assert isinstance(env.board, np.ndarray)
        expected_size = BOARD_SIZE ** 2
        assert env.board.size == expected_size
        assert np.array_equal(env.board, np.zeros(expected_size))

    def test_custom_board_size(self):
        """Verify the environment initializes with a custom board size."""
        custom_size = 4
        # Note: If __init__ validates against BOARD_SIZE and raises on mismatch,
        # this test might fail depending on implementation. Assuming permissive init for now.
        env = TicTacToeEnv(board_size=custom_size)
        expected_size = custom_size ** 2
        assert env.board.size == expected_size
        assert np.array_equal(env.board, np.zeros(expected_size))

    def test_board_is_numpy_array(self):
        """Verify board attribute is a numpy array."""
        env = TicTacToeEnv()
        assert isinstance(env.board, np.ndarray)

class TestTicTacToeEnvReset:
    """Tests for TicTacToeEnv.reset()."""

    def test_reset_returns_dict(self):
        """Verify reset returns a dictionary."""
        env = TicTacToeEnv()
        result = env.reset(seed=42)
        assert isinstance(result, dict)

    def test_reset_has_observation_key(self):
        """Verify the returned dict contains 'observation'."""
        env = TicTacToeEnv()
        result = env.reset(seed=42)
        assert 'observation' in result

    def test_reset_clears_board(self):
        """Verify reset clears the board to zeros."""
        env = TicTacToeEnv()
        env.board[:] = 1
        result = env.reset(seed=42)
        assert np.array_equal(result['observation'], np.zeros_like(env.board))
        assert np.array_equal(env.board, np.zeros_like(env.board))

    def test_reset_state_attributes(self):
        """Verify reset sets current_player to 1, done to False, winner to 0."""
        env = TicTacToeEnv()
        env.current_player = -1
        env.done = True
        env.winner = 1
        env.reset(seed=42)
        assert env.current_player == 1
        assert env.done is False
        assert env.winner == 0

    def test_reset_observation_matches_board(self):
        """Verify observation in returned dict matches internal board state."""
        env = TicTacToeEnv()
        result = env.reset(seed=42)
        assert np.array_equal(result['observation'], env.board)

class TestTicTacToeEnvStepValidity:
    """Tests for valid moves and state transitions in step()."""

    def test_step_returns_tuple_of_five(self):
        """Verify step returns a tuple of exactly 5 elements."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        result = env.step(0)
        assert isinstance(result, tuple)
        assert len(result) == 5

    def test_step_returns_correct_types(self):
        """Verify step returns (dict, float, bool, bool, dict)."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        obs, reward, done, truncated, info = env.step(0)
        assert isinstance(obs, dict)
        assert isinstance(reward, float) and np.isfinite(reward)
        assert isinstance(done, bool)
        assert isinstance(truncated, bool)
        assert isinstance(info, dict)

    def test_step_valid_move_updates_board(self):
        """Verify a valid move updates the board."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        initial_player = env.current_player
        obs, _, _, _, _ = env.step(0)
        assert obs['observation'][0] == initial_player

    def test_step_invalid_move_raises(self):
        """Verify an invalid move (filled cell) raises an error."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        env.board[0] = 1
        with pytest.raises(ValueError):
            env.step(0)

    def test_step_switches_player(self):
        """Verify step switches current_player after a valid move."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        initial_player = env.current_player
        obs, _, _, _, _ = env.step(0)
        assert env.current_player != initial_player
        if initial_player == 1:
            assert env.current_player == -1
        else:
            assert env.current_player == 1

class TestTicTacToeEnvWinConditions:
    """Tests for win detection logic."""

    def test_x_wins_top_row(self):
        """Verify X wins on the top row (indices 0, 1, 2)."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        obs1, _, done1, _, _ = env.step(0)
        assert not done1
        obs_o, _, done_o, _, info = env.step(4)
        assert not done_o
        obs_x2, _, done_x2, _, _ = env.step(1)
        assert not done_x2
        obs_o2, _, done_o2, _, info = env.step(8)
        assert not done_o2
        obs_x3, reward, done_final, _, info = env.step(2)
        assert done_final is True
        assert env.winner == 1
        assert reward == 1.0

    def test_o_wins_diagonal(self):
        """Verify O wins on the main diagonal (indices 0, 4, 8).

Scenario: X and O alternate moves. O aims for indices 0, 4, 8.
Since X starts (current_player=1), X takes index 5 first.
Then O takes center (4).
X takes corner (2).
O takes opposite corner (8).
X takes corner (1).
O takes the remaining diagonal corner (0) and wins.

The player who made the winning move receives reward +1.0.
"""
        env = TicTacToeEnv()
        env.reset(seed=42)
        obs1, _, done1, _, _ = env.step(5)
        assert not done1
        obs2, _, done2, _, _ = env.step(4)
        assert not done2
        obs3, _, done3, _, _ = env.step(2)
        assert not done3
        obs4, _, done4, _, _ = env.step(8)
        assert not done4
        obs5, _, done5, _, _ = env.step(1)
        assert not done5
        obs_final, reward_o, done_o, _, info = env.step(0)
        assert done_o is True
        # The player who made the move (O, i.e., -1) wins.
        assert env.winner == -1
        # The winning player gets +1.0. Since current_player becomes O (-1), reward is 1.0.
        assert reward_o == 1.0

    def test_draw_sets_done_no_winner(self):
        """Verify that a full board without a winner results in a draw state."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        # Fill board: 0(X), 1(O), 2(X), 3(O), 4(X), 5(O), 6(X), 7(O), 8(X)
        # Wait, standard play alternates. Let's just fill it step by step.
        env.step(0)  # X
        env.step(1)  # O
        env.step(2)  # X
        env.step(3)  # O
        env.step(4)  # X
        env.step(5)  # O
        env.step(6)  # X
        env.step(7)  # O
        obs_final, reward_f, done_f, _, info_f = env.step(8)  # X fills last
        assert done_f is True
        assert env.winner == 0
        assert reward_f == 0

    def test_get_valid_actions_empty_board(self):
        """Verify get_valid_actions returns all indices on empty board."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        valid = env.get_valid_actions()
        expected = list(range(BOARD_SIZE ** 2))
        assert sorted(valid) == sorted(expected)

    def test_get_valid_actions_blocked_board(self):
        """Verify get_valid_actions returns correct actions on partially filled board."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        env.step(0)
        env.step(1)
        env.step(2)
        valid = env.get_valid_actions()
        expected_indices = list(range(3, BOARD_SIZE ** 2))
        assert sorted(valid) == sorted(expected_indices)

    def test_state_to_key_format(self):
        """Verify state_to_key returns a string of length board_size^2."""
        env = TicTacToeEnv()
        env.reset(seed=42)
        key = env.state_to_key()
        assert isinstance(key, str)
        assert len(key) == BOARD_SIZE ** 2
        expected_key = '0' * BOARD_SIZE ** 2
        assert key == expected_key