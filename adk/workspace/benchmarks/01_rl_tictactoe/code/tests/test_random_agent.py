import numpy as np
import pytest
from game import TicTacToeEnv, EMPTY, PLAYER_X, PLAYER_O, N_ACTIONS
from random_agent import RandomAgent, BOARD_SIZE, PLAYER_MARK

def test_board_size_constant():
    """BOARD_SIZE should be 9 for a 3x3 tic-tac-toe board."""
    assert BOARD_SIZE == 9

def test_player_mark_is_player_x():
    """PLAYER_MARK should equal PLAYER_X (1)."""
    assert PLAYER_MARK == PLAYER_X

def test_init_stores_rng():
    """RandomAgent.__init__ stores the given rng as self.rng."""
    rng = np.random.default_rng(42)
    agent = RandomAgent(rng)
    assert agent.rng is rng

def test_init_accepts_generator():
    """RandomAgent accepts a numpy Generator without error."""
    rng = np.random.default_rng(0)
    agent = RandomAgent(rng)
    assert isinstance(agent.rng, np.random.Generator)

def test_select_action_returns_int():
    """select_action returns an integer action."""
    rng = np.random.default_rng(1)
    agent = RandomAgent(rng)
    empty_board = 0
    action = agent.select_action(empty_board)
    assert isinstance(action, (int, np.integer))

def test_select_action_in_valid_range():
    """Returned action is in [0, N_ACTIONS)."""
    rng = np.random.default_rng(2)
    agent = RandomAgent(rng)
    action = agent.select_action(0)
    assert 0 <= action < N_ACTIONS

def test_select_action_only_empty_cells_full_board():
    """On a fully empty board, any action 0-8 is legal."""
    rng = np.random.default_rng(3)
    agent = RandomAgent(rng)
    empty_board = 0
    seen = set()
    for _ in range(500):
        a = agent.select_action(empty_board)
        seen.add(a)
        assert 0 <= a <= 8
    assert len(seen) >= 5

def test_select_action_respects_occupied_cells():
    """select_action never returns an index of a non-empty cell.

    Board: cells 3 and 5 occupied by PLAYER_X, cell 1 occupied by PLAYER_O.
    Remaining legal cells are 0, 2, 4, 6, 7, 8.
    """
    state = 0 * 1 + 2 * 3 + 0 * 9 + 1 * 27 + 0 * 81 + 1 * 243 + 0 * 729 + 0 * 2187 + 0 * 6561
    legal_set = {0, 2, 4, 6, 7, 8}
    rng = np.random.default_rng(7)
    agent = RandomAgent(rng)
    seen = set()
    for _ in range(300):
        a = agent.select_action(state)
        assert a in legal_set, f'Action {a} is not a legal move for state {state}'
        seen.add(a)
    assert len(seen) >= 4

def test_select_action_single_empty_cell():
    """When only one cell is empty, that cell is always returned.

    Cells 0,1,2,3,5,6,7,8 are occupied; only cell 4 is empty.
    """
    state = 1 + 6 + 9 + 54 + 0 + 243 + 1458 + 2187 + 13122
    rng = np.random.default_rng(99)
    agent = RandomAgent(rng)
    for _ in range(50):
        assert agent.select_action(state) == 4

def test_select_action_deterministic_with_same_rng_state():
    """Two agents with identical rng state produce the same action sequence."""
    state = 0
    rng1 = np.random.default_rng(123)
    rng2 = np.random.default_rng(123)
    agent1 = RandomAgent(rng1)
    agent2 = RandomAgent(rng2)
    actions1 = [agent1.select_action(state) for _ in range(20)]
    actions2 = [agent2.select_action(state) for _ in range(20)]
    assert actions1 == actions2

def test_select_action_uses_internal_rng():
    """Agent's rng advances after select_action, so consecutive calls differ
    (with high probability on a mostly empty board)."""
    rng = np.random.default_rng(10)
    agent = RandomAgent(rng)
    state = 0
    seq = [agent.select_action(state) for _ in range(50)]
    assert len(set(seq)) > 1

def test_select_action_non_trivial_distribution():
    """On a fully empty board, actions spread across all 9 cells,
    confirming the agent is not stuck on one position (anomaly detection)."""
    state = 0
    rng = np.random.default_rng(55)
    agent = RandomAgent(rng)
    counts = {}
    n = 1000
    for _ in range(n):
        a = agent.select_action(state)
        counts[a] = counts.get(a, 0) + 1
    assert len(counts) == 9

def test_select_action_does_not_modify_state():
    """select_action has no side effects on the board (caller's state is unchanged)."""
    state = 33
    rng = np.random.default_rng(8)
    agent = RandomAgent(rng)
    _ = agent.select_action(state)
    assert state == 33

def test_select_action_all_occupied_raises():
    """If no cell is empty, the method should raise an error.

    With no legal actions available, an exception is expected rather than
    silently returning an invalid action."""
    full_board_x = sum((1 * 3 ** i for i in range(9)))
    rng = np.random.default_rng(0)
    agent = RandomAgent(rng)
    with pytest.raises(Exception):
        agent.select_action(full_board_x)

def test_agent_used_as_random_opponent_in_env():
    """RandomAgent can be used to play against the environment (integration smoke test)."""
    env = TicTacToeEnv()
    rng = np.random.default_rng(42)
    agent = RandomAgent(rng)
    obs, info = env.reset(seed=42)
    done = False
    steps = 0
    max_steps = 20
    while not done and steps < max_steps:
        legal = env.get_legal_actions()
        if not legal:
            break
        action = agent.select_action(obs)
        assert action in legal, f'Action {action} not in legal actions {legal}'
        obs, reward, terminated, truncated, info = env.step(action)
        done = terminated or truncated
        steps += 1
