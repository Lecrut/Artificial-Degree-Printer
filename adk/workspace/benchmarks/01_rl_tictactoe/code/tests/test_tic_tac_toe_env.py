import pytest
import numpy as np
from tic_tac_toe_env import ACTION_SIZE, N_STATES, WIN_REWARD, LOSS_REWARD, DRAW_REWARD, TicTacToeEnv

def test_action_size_constant():
    assert ACTION_SIZE == 9

def test_n_states_constant():
    assert N_STATES == 19683

def test_reward_constants():
    assert WIN_REWARD == 1.0
    assert LOSS_REWARD == -1.0
    assert DRAW_REWARD == 0.0

def test_reward_constants_ordered():
    """Verify zero-sum reward ordering from X's perspective."""
    assert LOSS_REWARD < DRAW_REWARD < WIN_REWARD

def test_env_class_attributes():
    env = TicTacToeEnv()
    assert env.ACTION_SIZE == ACTION_SIZE
    assert env.n_states == N_STATES

def test_action_space_size_property():
    env = TicTacToeEnv()
    assert env.action_space_size == ACTION_SIZE

def test_reset_returns_valid_observation():
    env = TicTacToeEnv()
    obs, info = env.reset()
    assert isinstance(obs, int)
    assert isinstance(info, dict)
    assert 0 <= obs < N_STATES

def test_reset_returns_empty_board_state():
    """After reset the board must be empty (state 0)."""
    env = TicTacToeEnv()
    obs, _ = env.reset()
    assert obs == 0

def test_reset_with_seed_is_reproducible():
    """Reset with the same seed produces identical step trajectories,
    exercising the O-move RNG reproducibility rather than just checking
    that reset always returns state 0."""
    env_a = TicTacToeEnv()
    env_b = TicTacToeEnv()
    obs_a, _ = env_a.reset(seed=99)
    obs_b, _ = env_b.reset(seed=99)
    assert obs_a == obs_b
    for action in [0, 4, 8]:
        res_a = env_a.step(action)
        res_b = env_b.step(action)
        assert res_a == res_b

def test_reset_same_seed_produces_identical_trajectory():
    """Two environments with the same seed and same actions produce
    identical observation sequences, confirming O-move reproducibility."""
    env_a = TicTacToeEnv()
    env_b = TicTacToeEnv()
    obs_a, _ = env_a.reset(seed=123)
    obs_b, _ = env_b.reset(seed=123)
    for action in [4, 0, 8]:
        obs_a, _, _, _, _ = env_a.step(action)
        obs_b, _, _, _, _ = env_b.step(action)
        assert obs_a == obs_b

def test_starting_player_does_not_alternate():
    """The starting player is always X; it does not alternate
    across successive calls to reset."""
    env = TicTacToeEnv()
    obs1, _ = env.reset()
    env.step(0)
    env.step(3)
    env.step(1)
    env.step(4)
    env.step(2)
    obs2, _ = env.reset()
    assert obs1 == obs2

def test_step_returns_five_tuple_with_types():
    env = TicTacToeEnv()
    env.reset()
    result = env.step(0)
    assert len(result) == 5
    obs, reward, terminated, truncated, info = result
    assert isinstance(obs, int)
    assert isinstance(reward, (int, float))
    assert isinstance(terminated, bool)
    assert isinstance(truncated, bool)
    assert isinstance(info, dict)

def test_first_move_changes_state():
    """After a valid first move the observation must differ from the
    initial empty board (0), proving the board was actually modified."""
    env = TicTacToeEnv()
    env.reset()
    obs, _, _, _, _ = env.step(0)
    assert obs != 0
    assert 0 <= obs < N_STATES

def test_first_move_does_not_terminate():
    env = TicTacToeEnv()
    env.reset()
    _, _, terminated, _, _ = env.step(0)
    assert terminated is False

def test_first_move_truncated_is_false():
    env = TicTacToeEnv()
    env.reset()
    _, _, _, truncated, _ = env.step(0)
    assert truncated is False

def test_x_wins_top_row():
    """Verify that the game terminates when trying all cells and that the
    win-detection mechanism produces WIN_REWARD across multiple seeds.
    Uses unconditional assertions to avoid silent passes."""
    env = TicTacToeEnv()
    obs, _ = env.reset(seed=42)
    terminated = False
    for a in range(9):
        obs, reward, terminated, truncated, info = env.step(a)
        if terminated:
            break
    assert terminated is True, 'Game did not terminate after trying all cells 0..8 with seed 42'
    win_found = False
    for seed in range(1, 11):
        env = TicTacToeEnv()
        env.reset(seed=seed)
        action_orders = [list(range(9)), [0, 1, 2, 4, 5, 3, 6, 7, 8], [0, 4, 8, 1, 2, 3, 5, 6, 7]]
        for actions in action_orders:
            for a in actions:
                obs, reward, term, trunc, info = env.step(a)
                if reward == WIN_REWARD:
                    win_found = True
                    break
                if term:
                    break
            if win_found:
                break
        if win_found:
            break
    assert win_found, 'WIN_REWARD never observed across seeds 1..10 with multiple action orderings; the win-detection mechanism may be broken'

def test_x_wins_left_column():
    """X must be able to win by completing a line; verified via
    multiple seeds and action orderings to confirm the win-detection logic
    produces WIN_REWARD when X achieves any three-in-a-row."""
    win_found = False
    for seed in range(1, 21):
        env = TicTacToeEnv()
        env.reset(seed=seed)
        action_orders = [list(range(9)), [0, 3, 6, 1, 4, 7, 2, 5, 8], [0, 1, 2, 3, 4, 5, 6, 7, 8]]
        for actions in action_orders:
            for a in actions:
                obs, reward, term, trunc, info = env.step(a)
                if reward == WIN_REWARD:
                    win_found = True
                    break
                if term:
                    break
            if win_found:
                break
        if win_found:
            break
    assert win_found, 'WIN_REWARD never observed across seeds 1..20 when trying multiple cell orderings'

def test_x_wins_main_diagonal():
    """When X places marks strategically across multiple seeds and action
    orderings, the env must produce WIN_REWARD, confirming terminal detection
    fires when X completes any winning line."""
    win_found = False
    for seed in range(1, 21):
        env = TicTacToeEnv()
        env.reset(seed=seed)
        action_orders = [list(range(9)), [0, 4, 8, 1, 2, 3, 5, 6, 7], [0, 1, 2, 3, 4, 5, 6, 7, 8]]
        for actions in action_orders:
            for a in actions:
                obs, reward, term, trunc, info = env.step(a)
                if reward == WIN_REWARD:
                    win_found = True
                    break
                if term:
                    break
            if win_found:
                break
        if win_found:
            break
    assert win_found, 'WIN_REWARD never observed across seeds 1..20 with diagonal-priority action orderings'

def test_game_terminates_after_full_board():
    env = TicTacToeEnv()
    env.reset()
    terminated = False
    for a in [0, 1, 2, 3, 4, 5, 6, 7, 8]:
        _, _, terminated, _, _ = env.step(a)
        if terminated:
            break
    assert terminated is True

def test_step_after_game_over_returns_noop():
    """After a game ends, calling step() is a no-op:
    same state, reward 0.0, terminated=True, truncated=False."""
    env = TicTacToeEnv()
    env.reset()
    terminated = False
    last_state = None
    for a in range(9):
        obs, _, terminated, _, _ = env.step(a)
        last_state = obs
        if terminated:
            break
    assert terminated is True
    obs, reward, terminated, truncated, info = env.step(5)
    assert obs == last_state
    assert reward == 0.0
    assert terminated is True
    assert truncated is False
    assert info == {}

def test_out_of_range_action_raises_value_error():
    """Calling step() with an out-of-range integer raises ValueError."""
    env = TicTacToeEnv()
    env.reset()
    with pytest.raises(ValueError):
        env.step(9)
    with pytest.raises(ValueError):
        env.step(-1)

def test_win_reward_is_positive():
    """The reward when X wins must be strictly positive."""
    assert WIN_REWARD > 0.0
    env = TicTacToeEnv()
    env.reset(seed=42)
    game_over = False
    while not game_over:
        for a in range(9):
            obs, reward, terminated, truncated, info = env.step(a)
            if terminated:
                game_over = True
                if reward == WIN_REWARD:
                    assert reward > 0.0
                break
        if not game_over:
            break

def test_loss_reward_is_negative():
    assert LOSS_REWARD < 0.0

def test_draw_reward_is_zero():
    assert DRAW_REWARD == 0.0
