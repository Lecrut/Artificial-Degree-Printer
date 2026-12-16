import pytest
import numpy as np
from experiment_runner import run_single_experiment, TRAIN_REPORT_INTERVAL, TRAIN_WINDOW
from tic_tac_toe_env import ACTION_SIZE, WIN_REWARD, DRAW_REWARD, LOSS_REWARD
from academic_blueprint.parameters import TRAINING_EPISODES, TEST_EPISODES

# Use smoke-level parameters to keep tests fast.
TEST_ALPHA = 0.1
TEST_GAMMA = 0.9
TEST_EPSILON = 0.2
TEST_SEED = 42
SMOKE_N_STATES = 10000


def test_train_report_interval_is_positive_int():
    """TRAIN_REPORT_INTERVAL must be a positive integer."""
    assert isinstance(TRAIN_REPORT_INTERVAL, int)
    assert TRAIN_REPORT_INTERVAL > 0


def test_train_window_is_positive_int():
    """TRAIN_WINDOW must be a positive integer."""
    assert isinstance(TRAIN_WINDOW, int)
    assert TRAIN_WINDOW > 0


def test_rejects_negative_n_states():
    """Passing a negative n_states should raise ValueError or IndexError."""
    with pytest.raises((ValueError, IndexError)):
        run_single_experiment(
            n_states=-1,
            n_actions=ACTION_SIZE,
            alpha=TEST_ALPHA,
            gamma=TEST_GAMMA,
            epsilon=TEST_EPSILON,
            seed=TEST_SEED,
        )


def test_rejects_negative_alpha():
    """Passing a negative alpha should raise ValueError."""
    with pytest.raises(ValueError):
        run_single_experiment(
            n_states=SMOKE_N_STATES,
            n_actions=ACTION_SIZE,
            alpha=-0.5,
            gamma=TEST_GAMMA,
            epsilon=TEST_EPSILON,
            seed=TEST_SEED,
        )


@pytest.fixture(scope="module")
def experiment_result():
    """Run a single experiment with safe parameters.

    n_states is set to SMOKE_N_STATES so the Q-table is large enough
    for any state index the environment produces.
    """
    return run_single_experiment(
        n_states=SMOKE_N_STATES,
        n_actions=ACTION_SIZE,
        alpha=TEST_ALPHA,
        gamma=TEST_GAMMA,
        epsilon=TEST_EPSILON,
        seed=TEST_SEED,
    )


def test_returns_dict(experiment_result):
    assert isinstance(experiment_result, dict)


def test_has_exactly_two_top_level_keys(experiment_result):
    assert set(experiment_result.keys()) == {"train_results", "test_results"}


def test_train_results_is_list(experiment_result):
    assert isinstance(experiment_result["train_results"], list)


def test_train_results_not_empty(experiment_result):
    assert len(experiment_result["train_results"]) > 0


def test_test_results_is_dict(experiment_result):
    assert isinstance(experiment_result["test_results"], dict)


def test_each_train_entry_is_dict(experiment_result):
    for entry in experiment_result["train_results"]:
        assert isinstance(entry, dict)


def test_each_train_entry_has_required_keys(experiment_result):
    required_keys = {
        "episode",
        "window_win_rate",
        "window_loss_rate",
        "window_draw_rate",
        "cumulative_reward",
    }
    for entry in experiment_result["train_results"]:
        assert set(entry.keys()) == required_keys


def test_episode_values_are_ints(experiment_result):
    for entry in experiment_result["train_results"]:
        assert isinstance(entry["episode"], int)


def test_episode_values_are_in_valid_range(experiment_result):
    for entry in experiment_result["train_results"]:
        assert 1 <= entry["episode"] <= TRAINING_EPISODES


def test_episodes_increase_monotonically(experiment_result):
    episodes = [entry["episode"] for entry in experiment_result["train_results"]]
    for i in range(1, len(episodes)):
        assert episodes[i] > episodes[i - 1]


def test_last_entry_episode_is_training_episodes(experiment_result):
    assert experiment_result["train_results"][-1]["episode"] == TRAINING_EPISODES


def test_reported_episodes_follow_interval(experiment_result):
    """Reported episodes (except the last) are divisible by TRAIN_REPORT_INTERVAL."""
    for entry in experiment_result["train_results"][:-1]:
        assert entry["episode"] % TRAIN_REPORT_INTERVAL == 0


def test_window_rates_are_numeric_in_unit_interval(experiment_result):
    for entry in experiment_result["train_results"]:
        for key in ["window_win_rate", "window_loss_rate", "window_draw_rate"]:
            val = entry[key]
            assert isinstance(val, (int, float))
            assert 0.0 <= float(val) <= 1.0


def test_cumulative_reward_is_finite_numeric(experiment_result):
    for entry in experiment_result["train_results"]:
        assert np.isfinite(float(entry["cumulative_reward"]))


def test_window_rates_sum_approximately_to_one(experiment_result):
    """For each reported episode the three window rates sum to approximately 1."""
    for entry in experiment_result["train_results"]:
        total = (
            entry["window_win_rate"]
            + entry["window_loss_rate"]
            + entry["window_draw_rate"]
        )
        assert abs(float(total) - 1.0) < 1e-09


def test_test_results_has_exactly_required_keys(experiment_result):
    expected_keys = {"win_rate", "draw_rate", "loss_rate", "avg_reward", "n_episodes"}
    assert set(experiment_result["test_results"].keys()) == expected_keys


def test_test_rates_are_numeric_in_unit_interval(experiment_result):
    test_results = experiment_result["test_results"]
    for key in ["win_rate", "draw_rate", "loss_rate"]:
        val = test_results[key]
        assert isinstance(val, (int, float))
        assert 0.0 <= float(val) <= 1.0


def test_test_rates_sum_to_one(experiment_result):
    """win_rate + draw_rate + loss_rate equals 1.0 up to floating-point rounding."""
    test_results = experiment_result["test_results"]
    total = (
        test_results["win_rate"]
        + test_results["draw_rate"]
        + test_results["loss_rate"]
    )
    assert abs(float(total) - 1.0) < 1e-09


def test_avg_reward_is_finite(experiment_result):
    val = experiment_result["test_results"]["avg_reward"]
    assert np.isfinite(float(val))


def test_avg_reward_matches_rate_weights(experiment_result):
    """avg_reward should be consistent with win_rate*WIN + draw_rate*DRAW + loss_rate*LOSS."""
    test_results = experiment_result["test_results"]
    expected = (
        test_results["win_rate"] * WIN_REWARD
        + test_results["draw_rate"] * DRAW_REWARD
        + test_results["loss_rate"] * LOSS_REWARD
    )
    assert abs(float(test_results["avg_reward"]) - float(expected)) < 0.05


def test_n_episodes_is_int_and_matches_constant(experiment_result):
    assert isinstance(experiment_result["test_results"]["n_episodes"], int)
    assert experiment_result["test_results"]["n_episodes"] == TEST_EPISODES


def test_rates_are_multiples_of_one_over_n_episodes(experiment_result):
    """Each rate is a count / n_episodes, so rate * n_episodes is an integer."""
    test_results = experiment_result["test_results"]
    n = test_results["n_episodes"]
    for key in ["win_rate", "draw_rate", "loss_rate"]:
        scaled = test_results[key] * n
        assert abs(scaled - round(scaled)) < 1e-09


def test_deterministic_with_same_seed():
    """Two calls with the same arguments produce identical results."""
    r1 = run_single_experiment(
        n_states=SMOKE_N_STATES,
        n_actions=ACTION_SIZE,
        alpha=TEST_ALPHA,
        gamma=TEST_GAMMA,
        epsilon=TEST_EPSILON,
        seed=123,
    )
    r2 = run_single_experiment(
        n_states=SMOKE_N_STATES,
        n_actions=ACTION_SIZE,
        alpha=TEST_ALPHA,
        gamma=TEST_GAMMA,
        epsilon=TEST_EPSILON,
        seed=123,
    )
    assert r1["test_results"]["n_episodes"] == r2["test_results"]["n_episodes"]
    assert r1["test_results"]["win_rate"] == r2["test_results"]["win_rate"]
    assert r1["test_results"]["draw_rate"] == r2["test_results"]["draw_rate"]
    assert r1["test_results"]["loss_rate"] == r2["test_results"]["loss_rate"]
    assert r1["test_results"]["avg_reward"] == r2["test_results"]["avg_reward"]
    assert len(r1["train_results"]) == len(r2["train_results"])
    for e1, e2 in zip(r1["train_results"], r2["train_results"]):
        assert e1["episode"] == e2["episode"]
        assert e1["cumulative_reward"] == e2["cumulative_reward"]


def test_different_seeds_produce_different_results():
    """Two calls with different seeds produce different results."""
    r1 = run_single_experiment(
        n_states=SMOKE_N_STATES,
        n_actions=ACTION_SIZE,
        alpha=TEST_ALPHA,
        gamma=TEST_GAMMA,
        epsilon=TEST_EPSILON,
        seed=1,
    )
    r2 = run_single_experiment(
        n_states=SMOKE_N_STATES,
        n_actions=ACTION_SIZE,
        alpha=TEST_ALPHA,
        gamma=TEST_GAMMA,
        epsilon=TEST_EPSILON,
        seed=2,
    )
    test_differs = (
        r1["test_results"]["win_rate"] != r2["test_results"]["win_rate"]
        or r1["test_results"]["draw_rate"] != r2["test_results"]["draw_rate"]
        or r1["test_results"]["loss_rate"] != r2["test_results"]["loss_rate"]
        or r1["test_results"]["avg_reward"] != r2["test_results"]["avg_reward"]
    )
    train_differs = False
    if len(r1["train_results"]) == len(r2["train_results"]):
        for e1, e2 in zip(r1["train_results"], r2["train_results"]):
            if e1["cumulative_reward"] != e2["cumulative_reward"]:
                train_differs = True
                break
    assert test_differs or train_differs


def test_training_behavior(experiment_result):
    """Combined positive behavioral tests on training progress and test performance.

    Checks that:
    - cumulative reward changes over training (agent is learning),
    - the trained agent has win_rate > 0 against random opponent,
    - win_rate >= loss_rate (agent is not purely adverse).
    """
    train = experiment_result["train_results"]
    # Cumulative reward should change over training
    assert train[-1]["cumulative_reward"] != train[0]["cumulative_reward"] or len(train) == 1
    # Trained agent should win at least some games
    tr = experiment_result["test_results"]
    assert tr["win_rate"] > 0.0
    assert tr["win_rate"] >= tr["loss_rate"]
    assert np.isfinite(float(tr["avg_reward"]))
