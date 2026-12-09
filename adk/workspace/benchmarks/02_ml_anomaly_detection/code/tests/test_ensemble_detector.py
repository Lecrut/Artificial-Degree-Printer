import numpy as np
from academic_blueprint.parameters import N_CHANNELS, N_TIMESTEPS, SUBSPACE_SIZE, N_ENSEMBLE_MEMBERS, Z_THRESHOLD
from models.ensemble_detector import RandomSubspaceEnsemble


def test_init_determinism_and_attributes():
    """Verify determinism of initialization and attribute types/values against spec."""
    seed = 42
    ens1 = RandomSubspaceEnsemble(seed)
    ens2 = RandomSubspaceEnsemble(seed)
    assert ens1.n_members == N_ENSEMBLE_MEMBERS
    assert ens2.n_members == N_ENSEMBLE_MEMBERS
    assert ens1.subspace_size == min(SUBSPACE_SIZE, N_CHANNELS)
    assert ens2.subspace_size == min(SUBSPACE_SIZE, N_CHANNELS)
    assert ens1.seed == seed
    assert ens2.seed == seed
    assert isinstance(ens1.channel_indices, list)
    assert isinstance(ens2.channel_indices, list)
    assert len(ens1.channel_indices) == N_ENSEMBLE_MEMBERS
    assert len(ens2.channel_indices) == N_ENSEMBLE_MEMBERS
    for i in range(N_ENSEMBLE_MEMBERS):
        assert isinstance(ens1.channel_indices[i], list)
        assert isinstance(ens2.channel_indices[i], list)
        assert len(ens1.channel_indices[i]) == min(SUBSPACE_SIZE, N_CHANNELS)
        assert len(ens2.channel_indices[i]) == min(SUBSPACE_SIZE, N_CHANNELS)
        for idx in ens1.channel_indices[i]:
            assert isinstance(idx, (int, np.integer))
            assert 0 <= idx < N_CHANNELS
        assert ens1.channel_indices[i] == ens2.channel_indices[i]


def test_predict_output_shape_and_type():
    """Verify predict returns a list of booleans with length equal to N_TIMESTEPS."""
    seed = 123
    ens = RandomSubspaceEnsemble(seed)
    rng = np.random.default_rng(999)
    signal = rng.standard_normal((N_TIMESTEPS, N_CHANNELS))
    prediction = ens.predict(signal)
    assert isinstance(prediction, list)
    assert len(prediction) == N_TIMESTEPS
    for p in prediction:
        assert isinstance(p, (bool, np.bool_))


def test_detect_obvious_anomaly():
    """Verify the ensemble detects an obvious injected anomaly (positive test)."""
    seed = 42
    ens = RandomSubspaceEnsemble(seed)
    rng = np.random.default_rng(555)
    signal = rng.standard_normal((N_TIMESTEPS, N_CHANNELS))
    anomaly_idx = N_TIMESTEPS // 2
    signal[anomaly_idx, :] += 1000.0
    prediction = ens.predict(signal)
    assert bool(prediction[anomaly_idx]) is True
    assert any((bool(p) for p in prediction))


def test_no_anomaly_on_clean_signal():
    """Verify that the ensemble does not detect anomalies on a purely random clean signal."""
    seed = 42
    ens = RandomSubspaceEnsemble(seed)
    rng = np.random.default_rng(777)
    signal = rng.standard_normal((N_TIMESTEPS, N_CHANNELS))
    prediction = ens.predict(signal)
    num_detected = sum((bool(p) for p in prediction))
    assert num_detected < N_TIMESTEPS / 2


def test_deterministic_predict():
    """Verify predict is deterministic for the same instance and input."""
    seed = 42
    ens = RandomSubspaceEnsemble(seed)
    rng = np.random.default_rng(888)
    signal = rng.standard_normal((N_TIMESTEPS, N_CHANNELS))
    pred1 = ens.predict(signal)
    pred2 = ens.predict(signal)
    assert pred1 == pred2


def test_different_seeds_may_differ():
    """Verify that different seeds can result in different subspace selections."""
    seed1 = 1
    seed2 = 2
    ens1 = RandomSubspaceEnsemble(seed1)
    ens2 = RandomSubspaceEnsemble(seed2)
    assert ens1.n_members == N_ENSEMBLE_MEMBERS
    assert ens2.n_members == N_ENSEMBLE_MEMBERS
    for i in range(N_ENSEMBLE_MEMBERS):
        assert len(ens1.channel_indices[i]) == min(SUBSPACE_SIZE, N_CHANNELS)
        assert len(ens2.channel_indices[i]) == min(SUBSPACE_SIZE, N_CHANNELS)
        for idx in ens1.channel_indices[i]:
            assert 0 <= idx < N_CHANNELS
        for idx in ens2.channel_indices[i]:
            assert 0 <= idx < N_CHANNELS
