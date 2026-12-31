import numpy as np
import pytest
from ensemble import (
    RandomSubspaceEnsemble,
    DEFAULT_N_SUBSPACES,
    DEFAULT_SUBSPACE_FRACTION,
    DEFAULT_RNG_SEED,
)


# --- Constants ---


def test_default_n_subspaces_is_positive_int():
    assert isinstance(DEFAULT_N_SUBSPACES, int)
    assert DEFAULT_N_SUBSPACES > 0


def test_default_subspace_fraction_in_valid_range():
    assert isinstance(DEFAULT_SUBSPACE_FRACTION, float)
    assert 0.0 < DEFAULT_SUBSPACE_FRACTION <= 1.0


def test_default_rng_seed_is_int():
    assert isinstance(DEFAULT_RNG_SEED, int)


# --- Constructor ---


def test_constructor_stores_attributes():
    ens = RandomSubspaceEnsemble(n_subspaces=7, subspace_fraction=0.6, rng_seed=99)
    assert ens.n_subspaces == 7
    assert ens.subspace_fraction == 0.6
    assert ens.rng_seed == 99


def test_constructor_default_attributes():
    ens = RandomSubspaceEnsemble()
    assert ens.n_subspaces == DEFAULT_N_SUBSPACES
    assert ens.subspace_fraction == DEFAULT_SUBSPACE_FRACTION
    assert ens.rng_seed == DEFAULT_RNG_SEED


@pytest.mark.parametrize("bad_fraction", [0.0, -0.1, -1.0, 1.5, 2.0])
def test_constructor_raises_on_invalid_subspace_fraction(bad_fraction):
    with pytest.raises(ValueError):
        RandomSubspaceEnsemble(subspace_fraction=bad_fraction)


@pytest.mark.parametrize("bad_n", [0, -1, -5])
def test_constructor_raises_on_invalid_n_subspaces(bad_n):
    with pytest.raises(ValueError):
        RandomSubspaceEnsemble(n_subspaces=bad_n)


def test_constructor_boundary_fraction_one_accepted():
    ens = RandomSubspaceEnsemble(subspace_fraction=1.0)
    assert ens.subspace_fraction == 1.0


def test_constructor_boundary_fraction_small_positive_accepted():
    ens = RandomSubspaceEnsemble(subspace_fraction=0.01)
    assert ens.subspace_fraction == 0.01


# --- Score before fit ---


def test_score_before_fit_raises_runtime_error():
    ens = RandomSubspaceEnsemble()
    data = np.random.default_rng(0).standard_normal((10, 5))
    with pytest.raises(RuntimeError):
        ens.score(data)


# --- Fit validation ---


@pytest.mark.parametrize("bad_train", [
    np.zeros(10),           # 1D
    np.zeros((1, 1, 5)),    # 3D
    np.zeros((1, 5)),       # fewer than 2 samples
])
def test_fit_raises_on_invalid_train_data(bad_train):
    ens = RandomSubspaceEnsemble(n_subspaces=3, rng_seed=1)
    with pytest.raises(RuntimeError):
        ens.fit(bad_train)


# --- Score output shape and types ---


def test_score_returns_list_of_correct_length():
    rng = np.random.default_rng(42)
    train = rng.standard_normal((50, 4))
    ens = RandomSubspaceEnsemble(n_subspaces=5, rng_seed=42)
    ens.fit(train)
    test = rng.standard_normal((30, 4))
    result = ens.score(test)
    assert isinstance(result, list)
    assert len(result) == 30


def test_score_values_are_non_negative_floats():
    rng = np.random.default_rng(42)
    train = rng.standard_normal((50, 4))
    ens = RandomSubspaceEnsemble(n_subspaces=5, rng_seed=42)
    ens.fit(train)
    test = rng.standard_normal((20, 4))
    result = ens.score(test)
    for val in result:
        assert isinstance(val, (float, np.floating))
        assert val >= 0.0


def test_score_empty_test_data_returns_empty_list():
    rng = np.random.default_rng(42)
    train = rng.standard_normal((50, 4))
    ens = RandomSubspaceEnsemble(n_subspaces=3, rng_seed=42)
    ens.fit(train)
    empty = np.empty((0, 4))
    result = ens.score(empty)
    assert isinstance(result, list)
    assert len(result) == 0


# --- Determinism ---


def test_same_seed_same_scores():
    rng = np.random.default_rng(7)
    train = rng.standard_normal((80, 5))
    test = rng.standard_normal((40, 5))

    ens1 = RandomSubspaceEnsemble(n_subspaces=6, subspace_fraction=0.6, rng_seed=42)
    ens1.fit(train)
    scores1 = ens1.score(test)

    ens2 = RandomSubspaceEnsemble(n_subspaces=6, subspace_fraction=0.6, rng_seed=42)
    ens2.fit(train)
    scores2 = ens2.score(test)

    assert len(scores1) == len(scores2)
    for s1, s2 in zip(scores1, scores2):
        assert s1 == pytest.approx(s2)


def test_different_seed_different_scores():
    rng = np.random.default_rng(7)
    train = rng.standard_normal((80, 5))
    test = rng.standard_normal((40, 5))

    ens1 = RandomSubspaceEnsemble(n_subspaces=6, subspace_fraction=0.6, rng_seed=10)
    ens1.fit(train)
    scores1 = ens1.score(test)

    ens2 = RandomSubspaceEnsemble(n_subspaces=6, subspace_fraction=0.6, rng_seed=99)
    ens2.fit(train)
    scores2 = ens2.score(test)

    assert scores1 != scores2


# --- Refit overwrites ---


def test_refit_overwrites_previous_fit():
    rng = np.random.default_rng(5)
    train1 = rng.standard_normal((60, 4))
    train2 = rng.standard_normal((60, 4)) + 10.0
    test = rng.standard_normal((20, 4))

    ens = RandomSubspaceEnsemble(n_subspaces=4, rng_seed=42)
    ens.fit(train1)
    scores1 = ens.score(test)

    ens.fit(train2)
    scores2 = ens.score(test)

    # Scores should differ because training data shifted
    assert scores1 != scores2


# --- Positive test: anomaly detection behaviour ---


def test_anomalous_samples_score_higher_than_normal():
    """Positive test: the ensemble must assign higher scores to injected
    anomalies than to normal samples, verifying that the detector is
    not a constant function."""
    rng = np.random.default_rng(123)
    n_channels = 4
    n_train = 200

    # Normal training data
    train = rng.standard_normal((n_train, n_channels))

    ens = RandomSubspaceEnsemble(n_subspaces=10, subspace_fraction=0.5, rng_seed=42)
    ens.fit(train)

    # Test set: first 20 rows are normal, next 20 are strongly anomalous
    normal_test = rng.standard_normal((20, n_channels))
    anomaly_test = rng.standard_normal((20, n_channels)) * 5.0 + 15.0
    test_data = np.vstack([normal_test, anomaly_test])

    scores = ens.score(test_data)

    mean_normal = float(np.mean(scores[:20]))
    mean_anomaly = float(np.mean(scores[20:]))

    # The anomaly scores must be substantially higher
    assert mean_anomaly > mean_normal, (
        f"Expected anomaly scores ({mean_anomaly:.4f}) > normal scores ({mean_normal:.4f})"
    )


def test_score_variance_across_samples():
    """Positive test: scores must vary across samples (not be constant)."""
    rng = np.random.default_rng(55)
    train = rng.standard_normal((100, 4))
    ens = RandomSubspaceEnsemble(n_subspaces=8, rng_seed=42)
    ens.fit(train)
    test = rng.standard_normal((50, 4)) * 3.0 + 5.0
    scores = ens.score(test)
    # Not all scores identical
    assert len(set(scores)) > 1, "All scores are identical — detector is not working"
