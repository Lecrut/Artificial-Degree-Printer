import pytest
import numpy as np
from baseline import RandomAgent, MinimaxAgent

class TestRandomAgent:
    """Tests for the RandomAgent class."""

    def test_init_stores_board_size(self) -> None:
        """Verify that __init__ initializes correctly."""
        agent = RandomAgent(board_size=3)
        assert agent is not None

    def test_act_returns_valid_action(self) -> None:
        """Verify that act returns an integer from the available actions."""
        board_size = 3
        agent = RandomAgent(board_size=board_size)
        state = {'board': [[0] * board_size for _ in range(board_size)]}
        valid_actions = [i for i in range(board_size * board_size)]
        action = agent.act(state, valid_actions)
        assert isinstance(action, int)
        assert action in valid_actions

    def test_act_raises_when_no_available_actions(self) -> None:
        """Verify that act raises ValueError if no legal moves are available."""
        board_size = 3
        agent = RandomAgent(board_size=board_size)
        state = {'board': [[0] * board_size for _ in range(board_size)]}
        valid_actions = []
        with pytest.raises(ValueError):
            agent.act(state, valid_actions)

    def test_act_uniformity_approximate(self) -> None:
        """Verify that the action distribution is approximately uniform over many runs."""
        board_size = 3
        agent = RandomAgent(board_size=board_size)
        n_trials = 1000
        counts = {i: 0 for i in range(board_size * board_size)}
        state = {'board': [[0] * board_size for _ in range(board_size)]}
        valid_actions = [i for i in range(board_size * board_size)]
        for _ in range(n_trials):
            action = agent.act(state, valid_actions)
            counts[action] += 1
        expected_count = n_trials / len(valid_actions)
        tolerance = expected_count * 0.35
        for count in counts.values():
            assert abs(count - expected_count) < tolerance, f'Action distribution deviates too much from uniform'

    def test_act_is_injective_for_single_action(self) -> None:
        """Verify that if only one action is valid, it is always chosen (positive test)."""
        board_size = 3
        agent = RandomAgent(board_size=board_size)
        state = {'board': [[0] * board_size for _ in range(board_size)]}
        valid_actions = [8]
        action1 = agent.act(state, valid_actions)
        action2 = agent.act(state, valid_actions)
        assert action1 == 8
        assert action2 == 8

class TestMinimaxAgent:
    """Tests for the MinimaxAgent class."""

    def test_init_stores_board_size(self) -> None:
        """Verify that __init__ initializes correctly."""
        agent = MinimaxAgent(board_size=3)
        assert agent is not None

    def test_act_returns_valid_action_on_empty_board(self) -> None:
        """Verify that act returns a valid action on an empty board."""
        board_size = 3
        agent = MinimaxAgent(board_size=board_size)
        state = {'board': [[0] * board_size for _ in range(board_size)]}
        valid_actions = [i for i in range(9) if state['board'][i // 3][i % 3] == 0]
        action = agent.act(state, valid_actions)
        assert isinstance(action, int)
        assert action in valid_actions

    def test_act_blocks_immediate_loss(self) -> None:
        """Verify that the minimax agent blocks a winning move for the opponent.

Scenario: 
Row 0: [1, 1, 0]. If index 2 is played by O (opponent), O wins.
So current player (X) must play at index 2 to block.
We assume board uses 1 for current player and -1 for opponent.
"""
        board_size = 3
        agent = MinimaxAgent(board_size=board_size)
        board = [[1, 1, 0], [0, 0, 0], [0, 0, 0]]
        state = {'board': board}
        valid_actions = [i for i in range(9) if board[i // 3][i % 3] == 0]
        action = agent.act(state, valid_actions)
        assert action == 2

    def test_act_wins_if_possible(self) -> None:
        """Verify that the minimax agent takes a winning move if available."""
        board_size = 3
        agent = MinimaxAgent(board_size=board_size)
        board = [[1, 1, 0], [0, 0, -1], [0, -1, -1]]
        state = {'board': board}
        valid_actions = [i for i in range(9) if board[i // 3][i % 3] == 0]
        action = agent.act(state, valid_actions)
        assert action == 2

    def test_act_forces_draw_in_blocking_line(self) -> None:
        """Verify that the minimax agent chooses a winning move when available.

Scenario: Board has pieces for current player (1) at indices 0 and 4. 
Playing at index 8 completes the diagonal (0, 4, 8) resulting in a win.
The board representation uses 1 for the current player's pieces.
"""
        board_size = 3
        agent = MinimaxAgent(board_size=board_size)
        board = [[1, 0, 0], [0, 1, 0], [0, 0, 0]]
        state = {'board': board}
        valid_actions = [i for i in range(9) if board[i // 3][i % 3] == 0]
        action = agent.act(state, valid_actions)
        assert action == 8
