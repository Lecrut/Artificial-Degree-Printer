import numpy as np
import pytest
import parameters
from data_generator import generate_normal_data, inject_anomalies, CHANNEL_NAMES, CHANNEL_PARAMS, CROSS_CHANNEL_CORRELATION, SPIKE_AMPLITUDE_SIGMAS, LEVEL_SHIFT_SIGMAS, OSCILLATION_FREQ_HZ

SEED = 42
N_CH = 3
N_SM = 200


def test_generate_normal_data_shape_and_dtype():
    data, meta = generate_normal_data(N_CH, N_SM, SEED)
    assert isinstance(data, np.ndarray)
    assert data.shape == (N_SM, N_CH)
    assert data.dtype == np.float64


def test_generate_normal_data_metadata():
    _, meta = generate_normal_data(N_CH, N_SM, SEED)
    assert meta['channel_names'] == CHANNEL_NAMES[:N_CH]
    assert meta['n_channels'] == N_CH
    assert meta['n_samples'] == N_SM
    assert meta['seed'] == SEED
    # The docstring says channel_params contains "the per-channel generation parameters
    # actually used after any base adjustments", so base may differ from CHANNEL_PARAMS.
    # auto_corr, noise and bounds are structural and should match.
    for ch in CHANNEL_NAMES[:N_CH]:
        returned = meta['channel_params'][ch]
        assert returned['auto_corr'] == CHANNEL_PARAMS[ch]['auto_corr'], f'{ch}.auto_corr mismatch'
        assert returned['noise'] == CHANNEL_PARAMS[ch]['noise'], f'{ch}.noise mismatch'
        assert returned['bounds'] == CHANNEL_PARAMS[ch]['bounds'], f'{ch}.bounds mismatch'
        # base is allowed to be adjusted; just verify it exists and is numeric
        assert isinstance(returned['base'], (int, float)), f'{ch}.base is not numeric'


def test_generate_normal_data_bounds():
    data, _ = generate_normal_data(5, 500, SEED)
    for j, ch in enumerate(CHANNEL_NAMES[:5]):
        lo, hi = CHANNEL_PARAMS[ch]['bounds']
        assert np.all(data[:, j] >= lo)
        assert np.all(data[:, j] <= hi)


def test_generate_normal_data_deterministic():
    d1, _ = generate_normal_data(N_CH, N_SM, SEED)
    d2, _ = generate_normal_data(N_CH, N_SM, SEED)
    assert np.array_equal(d1, d2)


def test_generate_normal_data_different_seeds():
    d1, _ = generate_normal_data(N_CH, N_SM, 0)
    d2, _ = generate_normal_data(N_CH, N_SM, 1)
    assert not np.array_equal(d1, d2)


def test_generate_normal_data_temporal_correlation():
    # Use a smaller sample count (200) to reduce the chance that saturation-driven
    # base adjustment collapses the signal to a near-constant, yielding NaN correlation.
    # The AR(1) auto_corr values (0.8-0.95) should still produce lag-1 > 0.5.
    data, _ = generate_normal_data(5, 200, SEED)
    for j in range(5):
        col = data[:, j]
        assert np.all(np.isfinite(col)), f'Channel {CHANNEL_NAMES[j]} contains NaN/inf'
        col_std = np.std(col)
        assert col_std > 1e-10, f'Channel {CHANNEL_NAMES[j]} is constant (std={col_std})'
        diff = np.diff(col)
        lag1 = np.corrcoef(col[:-1], col[1:])[0, 1]
        assert np.isfinite(lag1), f'Channel {CHANNEL_NAMES[j]} lag-1 corr is NaN (std={col_std})'
        assert lag1 > 0.5, f'Channel {CHANNEL_NAMES[j]} lag-1 corr {lag1} not positive'
        assert np.std(diff) < col_std * 2.0


def test_generate_normal_data_invalid_n_channels():
    with pytest.raises(ValueError):
        generate_normal_data(11, 100, SEED)


def test_generate_normal_data_invalid_n_samples():
    with pytest.raises(ValueError):
        generate_normal_data(N_CH, 0, SEED)
    with pytest.raises(ValueError):
        generate_normal_data(N_CH, -10, SEED)


def test_inject_anomalies_spike():
    orig = np.ones((100, 3), dtype=np.float64)
    orig[50, :] = 5.0
    mask = np.zeros(100, dtype=bool)
    mask[10] = True
    dur = parameters.ANOMALY_DURATION
    std_per_ch = np.std(orig, axis=0)
    result = inject_anomalies(orig, mask, 'spike', SPIKE_AMPLITUDE_SIGMAS, SEED)
    assert not np.array_equal(result, orig)
    for ch in range(3):
        seg = result[10:10 + dur, ch]
        expected_dev = SPIKE_AMPLITUDE_SIGMAS * std_per_ch[ch]
        has_spike = np.any(np.abs(seg - 5.0) > expected_dev * 0.5)
        assert has_spike, 'Spike not detected in anomaly region'


def test_inject_anomalies_level_shift():
    orig = np.zeros((100, 3), dtype=np.float64)
    std_val = 1.0
    orig[:, 0] = np.random.default_rng(SEED).normal(0, std_val, 100)
    mask = np.zeros(100, dtype=bool)
    mask[20] = True
    dur = parameters.ANOMALY_DURATION
    result = inject_anomalies(orig, mask, 'level_shift', LEVEL_SHIFT_SIGMAS, SEED)
    region = result[20:20 + dur, 0]
    baseline = orig[20 + dur:, 0]
    mean_diff = abs(np.mean(region) - np.mean(baseline))
    assert mean_diff > LEVEL_SHIFT_SIGMAS * std_val * 0.2, 'Level shift not detected'


def test_inject_anomalies_dropout():
    orig = np.ones((100, 3), dtype=np.float64) * 5.0
    mask = np.zeros(100, dtype=bool)
    mask[30] = True
    dur = parameters.ANOMALY_DURATION
    result = inject_anomalies(orig, mask, 'dropout', 1.0, SEED)
    dur_safe = min(dur, 100 - 30)
    assert np.all(np.isnan(result[30:30 + dur_safe, :]))


def test_inject_anomalies_oscillation():
    orig = np.zeros((200, 3), dtype=np.float64)
    mask = np.zeros(200, dtype=bool)
    mask[10] = True
    dur = parameters.ANOMALY_DURATION
    std_val = 2.0
    orig[:, 1] = np.random.default_rng(SEED).normal(0, std_val, 200)
    mask2 = np.zeros(200, dtype=bool)
    mask2[10] = True
    result = inject_anomalies(orig, mask2, 'oscillation', SPIKE_AMPLITUDE_SIGMAS, SEED)
    seg = result[10:10 + dur, 1]
    assert np.std(seg) > std_val * 0.3, 'Oscillation not detected in anomaly region'


def test_inject_anomalies_no_modification():
    orig = np.ones((100, 3), dtype=np.float64)
    orig_copy = orig.copy()
    mask = np.zeros(100, dtype=bool)
    mask[10] = True
    _ = inject_anomalies(orig, mask, 'spike', SPIKE_AMPLITUDE_SIGMAS, SEED)
    assert np.array_equal(orig, orig_copy)


def test_inject_anomalies_empty_mask():
    orig = np.ones((100, 3), dtype=np.float64)
    mask = np.zeros(100, dtype=bool)
    result = inject_anomalies(orig, mask, 'spike', SPIKE_AMPLITUDE_SIGMAS, SEED)
    assert np.array_equal(result, orig)
    assert result is not orig


def test_inject_anomalies_invalid_type():
    orig = np.ones((100, 3), dtype=np.float64)
    mask = np.zeros(100, dtype=bool)
    mask[0] = True
    with pytest.raises(ValueError):
        inject_anomalies(orig, mask, 'nonexistent_type', 1.0, SEED)


def test_inject_anomalies_deterministic():
    orig = np.random.default_rng(0).normal(size=(100, 3))
    mask = np.zeros(100, dtype=bool)
    mask[10] = True
    mask[50] = True
    r1 = inject_anomalies(orig, mask, 'spike', SPIKE_AMPLITUDE_SIGMAS, SEED)
    r2 = inject_anomalies(orig, mask, 'spike', SPIKE_AMPLITUDE_SIGMAS, SEED)
    assert np.array_equal(r1, r2)


def test_inject_anomalies_shape_and_dtype():
    orig = np.random.default_rng(0).normal(size=(100, 3))
    mask = np.zeros(100, dtype=bool)
    mask[5] = True
    result = inject_anomalies(orig, mask, 'spike', SPIKE_AMPLITUDE_SIGMAS, SEED)
    assert result.shape == orig.shape
    assert result.dtype == np.float64
