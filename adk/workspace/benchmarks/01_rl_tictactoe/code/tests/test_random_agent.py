import numpy as np
import pytest
from collections import Counter

from random_agent import RandomAgent


def test_init_stores_rng():
    """Constructor accepts a numpy Generator and creates the agent."""
    rng = np.random.default_rng(42)
    agent = RandomAgent(rng)
    assert agent is not None


def test_select_action_returns_int():
    """select_action returns an integer in [0, 8]."""
    rng = np.random.default_rng(0)
    agent = RandomAgent(rng)
    action = agent.select_action(0)
    assert isinstance(action, int)
    assert 0 <= action <= 8


def test_select_action_in_valid_range():
    """Multiple calls return actions all in [0, 8]."""
    rng = np.random.default_rng(1)
    agent = RandomAgent(rng)
    for _ in range(50):
        action = agent.select_action(2)
        assert isinstance(action, int)
        assert 0 <= action <= 8


def test_deterministic_with_same_seed():
    """Two agents with identically-seeded generators produce the same action sequence."""
    rng1 = np.random.default_rng(123)
    rng2 = np.random.default_rng(123)
    agent1 = RandomAgent(rng1)
    agent2 = RandomAgent(rng2)
    states = [0, 1, 2, 3, 4, 5]
    actions1 = [agent1.select_action(s) for s in states]
    actions2 = [agent2.select_action(s) for s in states]
    assert actions1 == actions2


def test_different_seeds_different_actions():
    """Two agents with different seeds produce different action sequences (positive test)."""
    rng1 = np.random.default_rng(42)
    rng2 = np.random.default_rng(999)
    agent1 = RandomAgent(rng1)
    agent2 = RandomAgent(rng2)
    states = list(range(10))
    actions1 = [agent1.select_action(s) for s in states]
    actions2 = [agent2.select_action(s) for s in states]
    assert actions1 != actions2


def test_select_action_uses_valid_cells():
    """Returned action corresponds to an unoccupied cell (positive test verifying correctness).

    For the empty board (state encoding with all cells free), any action 0-8 is valid.
    For a board where some cells are occupied, the returned action must be an unoccupied cell.
    We test by calling select_action many times on the empty board and verifying
    the distribution covers multiple cells (not stuck on one).
    """
    rng = np.random.default_rng(7)
    agent = RandomAgent(rng)
    # Empty board: all 9 cells free, so every action 0-8 is valid
    actions = [agent.select_action(0) for _ in range(500)]
    unique = set(actions)
    # With 500 draws from 9 options, we should see at least 5 distinct actions
    assert len(unique) >= 5, (
        f"Expected diverse actions from empty board, got only {unique}"
    )


def test_select_action_non_terminal_states():
    """select_action works for various non-terminal board states with occupied cells."""
    rng = np.random.default_rng(55)
    agent = RandomAgent(rng)

    def _decode_base3(state, n=9):
        """Decode integer state to list of cell values in base-3."""
        cells = []
        s = state
        for _ in range(n):
            cells.append(s % 3)
            s //= 3
        return cells

    # State with cells 0,1,2 occupied by player 1 (digits 1 in base-3)
    # Board: [1,1,1,0,0,0,0,0,0] -> 6 free cells (indices 3-8)
    state1 = 1 + 3 + 9  # = 13
    cells1 = _decode_base3(state1)
    assert cells1 == [1, 1, 1, 0, 0, 0, 0, 0, 0]
    empty_cells1 = [i for i, v in enumerate(cells1) if v == 0]
    assert len(empty_cells1) == 6
    for _ in range(100):
        action = agent.select_action(state1)
        assert action in empty_cells1, (
            f"Action {action} not in valid cells {empty_cells1} for state {state1}"
        )

    # State with cells 3,4 occupied by player 2 (digits 2 in base-3)
    # Board: [0,0,0,2,2,0,0,0,0] -> 7 free cells (indices 0,1,2,5,6,7,8)
    state2 = 2 * (3**3) + 2 * (3**4)  # = 54 + 162 = 216
    cells2 = _decode_base3(state2)
    assert cells2 == [0, 0, 0, 2, 2, 0, 0, 0, 0]
    empty_cells2 = [i for i, v in enumerate(cells2) if v == 0]
    assert len(empty_cells2) == 7
    for _ in range(100):
        action = agent.select_action(state2)
        assert action in empty_cells2, (
            f"Action {action} not in valid cells {empty_cells2} for state {state2}"
        )

    # State with mixed players: cells 0,4 occupied by 1 and 2
    # Board: [1,0,0,0,2,0,0,0,0] -> 7 free cells (indices 1,2,3,5,6,7,8)
    state3 = 1 + 2 * (3**4)  # = 1 + 162 = 163
    cells3 = _decode_base3(state3)
    assert cells3 == [1, 0, 0, 0, 2, 0, 0, 0, 0]
    empty_cells3 = [i for i, v in enumerate(cells3) if v == 0]
    assert len(empty_cells3) == 7
    for _ in range(100):
        action = agent.select_action(state3)
        assert action in empty_cells3, (
            f"Action {action} not in valid cells {empty_cells3} for state {state3}"
        )

    # State with 4 cells occupied: 0,1,2,3
    # Board: [1,2,1,2,0,0,0,0,0] -> 5 free cells (indices 4-8)
    state4 = 1 + 2 * 3 + 1 * (3**2) + 2 * (3**3)  # = 1 + 6 + 9 + 54 = 70
    cells4 = _decode_base3(state4)
    assert cells4 == [1, 2, 1, 2, 0, 0, 0, 0, 0]
    empty_cells4 = [i for i, v in enumerate(cells4) if v == 0]
    assert len(empty_cells4) == 5
    for _ in range(100):
        action = agent.select_action(state4)
        assert action in empty_cells4, (
            f"Action {action} not in valid cells {empty_cells4} for state {state4}"
        )
