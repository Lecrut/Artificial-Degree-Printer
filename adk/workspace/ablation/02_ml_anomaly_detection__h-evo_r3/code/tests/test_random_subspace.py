import numpy as np
import pytest
from random_subspace import RandomSubspaceEnsemble

def test_attributes_stored():
    """Constructor stores all declared attributes correctly."""
    ens = RandomSubspaceEnsemble(n_subspaces=10, subspace_fraction=0.5, threshold=3.0, seed=42)
    assert ens.n_subspaces == 10
    assert ens.subspace_fraction == 0.5
    assert ens.threshold == 3.0
    assert ens.seed == 42

def test_predict_before_fit_raises_runtime_error():
    """Calling predict before fit raises RuntimeError."""
    ens = RandomSubspaceEnsemble(n_subspaces=5, subspace_fraction=0.5, threshold=3.0, seed=0)
    data = np.random.default_rng(0).normal(size=(50, 4))
    with pytest.raises(RuntimeError):
        ens.predict(data)

def test_fit_empty_data_raises_value_error():
    """Fit on empty array raises ValueError."""
    ens = RandomSubspaceEnsemble(n_subspaces=5, subspace_fraction=0.5, threshold=3.0, seed=0)
    with pytest.raises(ValueError):
        ens.fit(np.empty((0, 3)))

def test_fit_non_2d_raises_value_error():
    """Fit on non-2D data raises ValueError."""
    ens = RandomSubspaceEnsemble(n_subspaces=5, subspace_fraction=0.5, threshold=3.0, seed=0)
    with pytest.raises(ValueError):
        ens.fit(np.ones(10))

def test_fit_constant_column_raises_value_error():
    """Fit with a constant column (zero std) raises ValueError."""
    ens = RandomSubspaceEnsemble(n_subspaces=5, subspace_fraction=0.5, threshold=3.0, seed=0)
    data = np.ones((100, 4))
    data[:, 2] = 5.0
    with pytest.raises(ValueError):
        ens.fit(data)

def test_predict_wrong_n_channels_raises_value_error():
    """Predict with wrong number of channels raises ValueError."""
    ens = RandomSubspaceEnsemble(n_subspaces=5, subspace_fraction=0.5, threshold=3.0, seed=0)
    train = np.random.default_rng(1).normal(size=(100, 4))
    ens.fit(train)
    with pytest.raises(ValueError):
        ens.predict(np.random.default_rng(2).normal(size=(20, 3)))

def test_predict_non_2d_raises_value_error():
    """Predict on non-2D data raises ValueError."""
    ens = RandomSubspaceEnsemble(n_subspaces=5, subspace_fraction=0.5, threshold=3.0, seed=0)
    ens.fit(np.random.default_rng(1).normal(size=(100, 4)))
    with pytest.raises(ValueError):
        ens.predict(np.ones(10))

def test_predict_on_training_like_data_returns_mostly_zeros():
    """Predicting on data from the same distribution returns mostly 0s (positive behavior test)."""
    rng = np.random.default_rng(42)
    n_samples, n_channels = (500, 5)
    train_data = rng.normal(loc=0.0, scale=1.0, size=(n_samples, n_channels))
    ens = RandomSubspaceEnsemble(n_subspaces=10, subspace_fraction=0.5, threshold=3.0, seed=42)
    ens.fit(train_data)
    test_data = rng.normal(loc=0.0, scale=1.0, size=(200, n_channels))
    preds = ens.predict(test_data)
    assert preds.shape == (200,)
    assert set(np.unique(preds)).issubset({0, 1})
    anomaly_rate = np.mean(preds == 1)
    assert anomaly_rate < 0.1, f'Anomaly rate {anomaly_rate} too high for normal data'

def test_predict_detects_large_anomaly():
    """Predicting on data with a clearly injected anomaly in every channel detects it."""
    rng = np.random.default_rng(10)
    n_channels = 5
    train_data = rng.normal(loc=0.0, scale=1.0, size=(500, n_channels))
    ens = RandomSubspaceEnsemble(n_subspaces=10, subspace_fraction=0.5, threshold=3.0, seed=42)
    ens.fit(train_data)
    test_data = rng.normal(loc=0.0, scale=1.0, size=(2, n_channels))
    test_data[0, :] = 50.0
    preds = ens.predict(test_data)
    assert preds.shape == (2,)
    assert preds[0] == 1, 'Extreme anomaly not detected'
    assert preds[1] == 0, 'Normal sample flagged as anomaly'

def test_predict_output_dtype_and_values():
    """Predict returns integer array with values in {0, 1}."""
    rng = np.random.default_rng(7)
    train_data = rng.normal(size=(100, 3))
    ens = RandomSubspaceEnsemble(n_subspaces=5, subspace_fraction=0.5, threshold=2.5, seed=7)
    ens.fit(train_data)
    test_data = rng.normal(size=(30, 3))
    preds = ens.predict(test_data)
    assert preds.dtype in (np.int64, np.int32, int)
    assert len(preds) == 30
    assert np.all((preds == 0) | (preds == 1))

def test_deterministic_predict_after_fit():
    """Same input produces same output on repeated calls (determinism)."""
    rng = np.random.default_rng(3)
    train_data = rng.normal(size=(100, 4))
    test_data = rng.normal(size=(50, 4))
    ens = RandomSubspaceEnsemble(n_subspaces=8, subspace_fraction=0.5, threshold=3.0, seed=99)
    ens.fit(train_data)
    preds1 = ens.predict(test_data)
    preds2 = ens.predict(test_data)
    assert np.array_equal(preds1, preds2)

def test_reproducibility_same_seed_same_predictions():
    """Two instances with identical parameters and seed produce identical predictions."""
    rng = np.random.default_rng(5)
    train_data = rng.normal(size=(100, 4))
    test_data = rng.normal(size=(30, 4))
    ens1 = RandomSubspaceEnsemble(n_subspaces=7, subspace_fraction=0.5, threshold=3.0, seed=42)
    ens1.fit(train_data)
    ens2 = RandomSubspaceEnsemble(n_subspaces=7, subspace_fraction=0.5, threshold=3.0, seed=42)
    ens2.fit(train_data)
    preds1 = ens1.predict(test_data)
    preds2 = ens2.predict(test_data)
    assert np.array_equal(preds1, preds2)
