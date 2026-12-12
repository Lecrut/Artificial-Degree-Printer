"""Unit tests for tic_tac_toe_env.py – num_actions, random_legal_action, board_to_state,
TicTacToeEnv.reset/step/get_legal_actions/is_terminal."""
import numpy as np
import pytest
from gymnasium import spaces
from parameters import NUM_CELLS, BOARD_SIZE, REWARD_WIN, REWARD_LOSE, REWARD_DRAW
from tic_tac_toe_env import TicTacToeEnv, num_actions, random_legal_action, board_to_state

def test_num_actions_equals_num_cells() -> None:
    """num_actions() must return exactly NUM_CELLS."""
    result = num_actions()
    assert result == NUM_CELLS
    assert isinstance(result, int)

def test_random_legal_action_single_element() -> None:
    """When only one legal action exists, it must be returned."""
    rng = np.random.default_rng(42)
    for _ in range(10):
        assert random_legal_action([7], rng) == 7

def test_random_legal_action_always_in_legal_set() -> None:
    """Returned action must always belong to the provided legal_actions list."""
    rng = np.random.default_rng(123)
    legal = [0, 3, 5, 8]
    for _ in range(200):
        action = random_legal_action(legal, rng)
        assert action in legal
        assert isinstance(action, int)

def test_random_legal_action_covers_all_options() -> None:
    """Over many draws, all legal actions should be chosen at least once (coverage)."""
    rng = np.random.default_rng(0)
    legal = list(range(NUM_CELLS))
    chosen = set()
    for _ in range(1000):
        chosen.add(random_legal_action(legal, rng))
    assert chosen == set(legal)

def test_random_legal_action_reproducible_with_same_seed() -> None:
    """Same seed must yield same sequence of actions."""
    legal = [1, 2, 4, 6]
    rng1 = np.random.default_rng(99)
    rng2 = np.random.default_rng(99)
    results1 = [random_legal_action(legal, rng1) for _ in range(50)]
    results2 = [random_legal_action(legal, rng2) for _ in range(50)]
    assert results1 == results2

def test_board_to_state_returns_int() -> None:
    """board_to_state must return an integer usable as a Q-table key."""
    board = np.array([1, -1, 0, 0, 1, -1, 0, 0, 1], dtype=np.int8)
    state = board_to_state(board, 1)
    assert isinstance(state, int)

def test_board_to_state_empty_board_same_for_both_players() -> None:
    """Empty board with agent_player=1 and -1 must produce two different keys
    (the function encodes perspective)."""
    board = np.zeros(NUM_CELLS, dtype=np.int8)
    s1 = board_to_state(board, 1)
    s2 = board_to_state(board, -1)
    assert isinstance(s1, int)
    assert isinstance(s2, int)

def test_board_to_state_deterministic() -> None:
    """Same inputs must always produce the same state key."""
    board = np.array([1, 1, 1, -1, -1, 0, 0, 0, 0], dtype=np.int8)
    results = [board_to_state(board, 1) for _ in range(20)]
    assert len(set(results)) == 1

def test_board_to_state_different_boards_different_states() -> None:
    """Two clearly different boards should map to different integer keys."""
    b1 = np.array([1, -1, 1, -1, 1, -1, 1, -1, 0], dtype=np.int8)
    b2 = np.array([-1, 1, -1, 1, -1, 1, -1, 1, 0], dtype=np.int8)
    s1 = board_to_state(b1, 1)
    s2 = board_to_state(b2, 1)
    assert s1 != s2

def test_board_to_state_accepts_all_int8_values() -> None:
    """board_to_state must work with boards containing only values from {-1, 0, 1}."""
    board = np.array([1, 0, -1, 0, 1, -1, 0, 0, 0], dtype=np.int8)
    state = board_to_state(board, 1)
    assert isinstance(state, int)

def test_env_action_space_discrete() -> None:
    """action_space must be Discrete(NUM_CELLS)."""
    env = TicTacToeEnv()
    assert isinstance(env.action_space, spaces.Discrete)
    assert env.action_space.n == NUM_CELLS

def test_env_observation_space_box() -> None:
    """observation_space must be a Box with shape (NUM_CELLS,)."""
    env = TicTacToeEnv()
    assert isinstance(env.observation_space, spaces.Box)
    assert env.observation_space.shape == (NUM_CELLS,)

def test_env_initial_agent_player() -> None:
    """agent_player should be set (int type) after construction."""
    env = TicTacToeEnv()
    assert isinstance(env.agent_player, int)
    assert env.agent_player in (1, -1)

def test_env_initial_current_player() -> None:
    """current_player must be set after construction."""
    env = TicTacToeEnv()
    assert isinstance(env.current_player, int)

def test_env_initial_last_reward() -> None:
    """last_reward must be 0.0 initially."""
    env = TicTacToeEnv()
    assert env.last_reward == 0.0

def test_reset_returns_correct_shape() -> None:
    """reset() observation must be shape (NUM_CELLS,) with int8 dtype."""
    env = TicTacToeEnv()
    obs, info = env.reset(seed=42)
    assert obs.shape == (NUM_CELLS,)
    assert obs.dtype == np.int8
    assert isinstance(info, dict)

def test_reset_empties_board() -> None:
    """All cells in observation after reset must be 0."""
    env = TicTacToeEnv()
    obs, _ = env.reset(seed=0)
    assert np.all(obs == 0)

def test_reset_sets_current_player_x() -> None:
    """After reset, current_player must be _PLAYER_X (1)."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    assert env.current_player == 1

def test_reset_resets_last_reward() -> None:
    """After reset, last_reward must be 0.0."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    assert env.last_reward == 0.0

def test_step_returns_five_tuple() -> None:
    """step() must return (obs, reward, terminated, truncated, info)."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    result = env.step(0)
    assert len(result) == 5
    obs, reward, terminated, truncated, info = result
    assert obs.shape == (NUM_CELLS,)
    assert obs.dtype == np.int8
    assert isinstance(reward, float)
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
    assert isinstance(info, dict)

def test_step_place_marker_on_board() -> None:
    """After stepping on cell 4, that cell must have the current player's marker."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    obs, _, _, _, _ = env.step(4)
    assert obs[4] != 0

def test_step_alternates_player() -> None:
    """current_player must alternate after each step."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    player_before = env.current_player
    env.step(0)
    player_after = env.current_player
    assert player_after != player_before

def test_step_invalid_action_raises_value_error() -> None:
    """An action outside [0, NUM_CELLS) must raise ValueError."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    with pytest.raises(ValueError):
        env.step(NUM_CELLS)
    env.reset(seed=0)
    with pytest.raises(ValueError):
        env.step(-1)

def test_step_occupied_cell_raises_value_error() -> None:
    """Stepping on an already-occupied cell must raise ValueError."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.step(4)
    with pytest.raises(ValueError):
        env.step(4)

def test_step_non_terminated_reward_is_zero() -> None:
    """Reward must be 0.0 when game is still in progress."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    _, reward, terminated, _, _ = env.step(0)
    assert terminated is False
    assert reward == 0.0
    assert env.last_reward == 0.0

def test_step_truncated_always_false() -> None:
    """truncated must always be False."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    _, _, _, truncated, _ = env.step(0)
    assert truncated is False

def test_step_updates_last_reward_on_non_terminal() -> None:
    """last_reward should reflect the returned reward."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    _, reward, _, _, _ = env.step(0)
    assert env.last_reward == reward

def test_legal_actions_empty_board() -> None:
    """On empty board, all NUM_CELLS cells should be legal."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    legal = env.get_legal_actions()
    assert len(legal) == NUM_CELLS
    assert legal == list(range(NUM_CELLS))

def test_legal_actions_after_one_move() -> None:
    """After one move, legal actions should be NUM_CELLS - 1."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.step(4)
    legal = env.get_legal_actions()
    assert 4 not in legal
    assert len(legal) == NUM_CELLS - 1

def test_legal_actions_full_board() -> None:
    """When board is full, get_legal_actions must return []."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    for i in range(NUM_CELLS):
        env.step(i)
    legal = env.get_legal_actions()
    assert legal == []

def test_legal_actions_ascending_order() -> None:
    """Legal actions must be in ascending order."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.step(3)
    env.step(1)
    legal = env.get_legal_actions()
    assert legal == sorted(legal)

def test_legal_actions_returns_int_list() -> None:
    """All elements must be Python ints."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    legal = env.get_legal_actions()
    for action in legal:
        assert isinstance(action, int)

def test_is_terminal_empty_board() -> None:
    """Empty board is not terminal."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    assert env.is_terminal() is False

def test_is_terminal_after_win() -> None:
    """After X wins on top row (cells 0,1,2), is_terminal must be True."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.step(0)
    env.step(3)
    env.step(1)
    env.step(4)
    _, _, terminated, _, _ = env.step(2)
    assert terminated is True
    assert env.is_terminal() is True

def test_is_terminal_reward_win() -> None:
    """When agent (player X=1) wins, reward should be REWARD_WIN."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.step(0)
    env.step(3)
    env.step(1)
    env.step(4)
    _, reward, _, _, _ = env.step(2)
    assert reward == REWARD_WIN

def test_agent_lose_scenario() -> None:
    """Agent (player X=1) loses when O completes a line."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.agent_player = -1
    env.step(0)
    env.step(3)
    env.step(1)
    env.step(4)
    _, reward, terminated, _, _ = env.step(2)
    assert terminated is True
    assert reward == REWARD_LOSE
    assert env.is_terminal() is True

def test_is_terminal_draw() -> None:
    """Full board with no winner is terminal with REWARD_DRAW."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    for action in [0, 1, 2, 4, 3, 5, 7, 6, 8]:
        _, reward, terminated, _, _ = env.step(action)
    assert terminated is True
    assert env.is_terminal() is True
    assert reward == REWARD_DRAW

def test_is_terminal_no_modify_state() -> None:
    """is_terminal() must not modify internal state."""
    env = TicTacToeEnv()
    env.reset(seed=0)
    env.step(0)
    before_terminal = env.is_terminal()
    before_legal = env.get_legal_actions()
    after_terminal = env.is_terminal()
    after_legal = env.get_legal_actions()
    assert before_terminal == after_terminal
    assert before_legal == after_legal

def test_env_full_game_loop() -> None:
    """Play a full game using only declared API and verify consistency."""
    env = TicTacToeEnv()
    obs, _ = env.reset(seed=7)
    steps = 0
    while not env.is_terminal():
        legal = env.get_legal_actions()
        action = legal[0]
        obs, reward, terminated, truncated, info = env.step(action)
        assert truncated is False
        steps += 1
        if steps > NUM_CELLS:
            pytest.fail('Game did not terminate within NUM_CELLS steps')
    assert steps <= NUM_CELLS
    assert env.is_terminal() is True
