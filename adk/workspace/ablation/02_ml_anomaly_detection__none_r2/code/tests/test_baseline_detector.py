import numpy as np
import pytest
from baseline_detector import AAGDetector


def test_predict_without_fit_returns_zeros():
    """predict before fit returns a list of zeros with correct length."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    data = rng.standard_normal((50, 4))
    result = det.predict(data)
    assert isinstance(result, list)
    assert len(result) == 50
    assert all(v == 0 for v in result)


def test_predict_single_row_without_fit():
    """predict on a single-row input before fit returns a single-element list of zeros."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    data = rng.standard_normal((1, 4))
    result = det.predict(data)
    assert result == [0]


def test_constructor_stores_parameters():
    """Constructor stores n_clusters, tc_threshold, merge_stop_pct as attributes."""
    det = AAGDetector(n_clusters=5, tc_threshold=0.7, merge_stop_pct=30.0)
    assert det.n_clusters == 5
    assert det.tc_threshold == 0.7
    assert det.merge_stop_pct == 30.0


def test_constructor_default_attributes_from_params():
    """Default constructor parameters come from the parameters module constants."""
    from parameters import AAG_N_CLUSTERS, AAG_TC_THRESHOLD, AAG_MERGE_STOP_PCT
    det = AAGDetector()
    assert det.n_clusters == AAG_N_CLUSTERS
    assert det.tc_threshold == AAG_TC_THRESHOLD
    assert det.merge_stop_pct == AAG_MERGE_STOP_PCT


def test_fit_sets_subspaces_not_none():
    """After fit, subspaces is a non-None list."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    data = rng.standard_normal((100, 6))
    det.fit(data)
    assert det.subspaces is not None
    assert isinstance(det.subspaces, list)


def test_fit_sets_subspace_stats_not_none():
    """After fit, subspace_stats is a non-None dict."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    data = rng.standard_normal((100, 6))
    det.fit(data)
    assert det.subspace_stats is not None
    assert isinstance(det.subspace_stats, dict)


def test_subspaces_elements_are_valid():
    """Each subspace is a list of unique valid channel indices."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    n_channels = 6
    data = rng.standard_normal((100, n_channels))
    det.fit(data)
    subspaces = det.subspaces
    assert subspaces is not None
    for subspace in subspaces:
        assert isinstance(subspace, list)
        assert len(subspace) >= 2
        assert len(set(subspace)) == len(subspace)
        for idx in subspace:
            assert 0 <= idx < n_channels


def test_subspace_stats_keys_match_subspaces():
    """subspace_stats keys are exactly range(len(subspaces))."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    data = rng.standard_normal((100, 6))
    det.fit(data)
    subspaces = det.subspaces
    subspace_stats = det.subspace_stats
    assert subspaces is not None
    assert subspace_stats is not None
    expected_keys = set(range(len(subspaces)))
    assert set(subspace_stats.keys()) == expected_keys


def test_subspace_stats_values_shape():
    """Each entry in subspace_stats is (mean_vec, std_vec) with correct shape and positive std."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    data = rng.standard_normal((100, 6))
    det.fit(data)
    subspaces = det.subspaces
    subspace_stats = det.subspace_stats
    assert subspaces is not None
    assert subspace_stats is not None
    for idx, (mean_vec, std_vec) in subspace_stats.items():
        dim = len(subspaces[idx])
        assert mean_vec.shape == (dim,)
        assert std_vec.shape == (dim,)
        assert np.all(std_vec > 0)


def test_fit_on_correlated_channels_produces_subspaces():
    """Highly correlated channels are grouped together in at least one subspace."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    n = 200
    base = rng.standard_normal(n)
    ch0 = base + rng.standard_normal(n) * 0.1
    ch1 = base + rng.standard_normal(n) * 0.1
    ch2 = base * 0.5 + rng.standard_normal(n) * 0.3
    ch3 = rng.standard_normal(n)
    ch4 = -base * 0.5 + rng.standard_normal(n) * 0.2
    ch5 = rng.standard_normal(n)
    data = np.column_stack([ch0, ch1, ch2, ch3, ch4, ch5])
    det.fit(data)
    found_group = False
    for subspace in det.subspaces:
        if 0 in subspace and 1 in subspace:
            found_group = True
            break
    assert found_group


def test_predict_returns_binary_labels():
    """predict returns a list of 0/1 values."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    train = rng.standard_normal((100, 4))
    det.fit(train)
    test_data = rng.standard_normal((50, 4))
    result = det.predict(test_data)
    assert len(result) == 50
    assert all((v in (0, 1) for v in result))


def test_predict_detects_clear_anomaly():
    """Samples with extreme values are flagged as anomalous and normal ones are not."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    n_train = 300
    train_data = rng.standard_normal((n_train, 4))
    det.fit(train_data)

    # Construct a clear anomaly: extreme values far outside training distribution
    anomaly = np.full((10, 4), 200.0)
    result_anomaly = det.predict(anomaly)
    assert len(result_anomaly) == 10
    # At least the majority of extreme samples should be flagged
    assert sum(result_anomaly) >= 8

    # Normal test data should produce far fewer flags than the anomaly block
    normal = rng.standard_normal((10, 4))
    result_normal = det.predict(normal)
    assert sum(result_normal) < sum(result_anomaly)


def test_predict_normal_data_mostly_zero():
    """Normal test data from same distribution produces very few anomaly flags."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    n = 200
    train_data = rng.standard_normal((n, 5))
    det.fit(train_data)
    test_data = rng.standard_normal((n, 5))
    result = det.predict(test_data)
    assert sum(result) / len(result) < 0.5


def test_predict_single_row_after_fit():
    """predict on a single-row input after fit returns a single-element list."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    train_data = rng.standard_normal((100, 4))
    det.fit(train_data)
    single_row = rng.standard_normal((1, 4))
    result = det.predict(single_row)
    assert isinstance(result, list)
    assert len(result) == 1
    assert result[0] in (0, 1)


def test_refit_replaces_state():
    """Calling fit again replaces previous subspace_stats."""
    det = AAGDetector()
    rng = np.random.default_rng(42)
    data1 = rng.standard_normal((100, 5))
    det.fit(data1)
    first_stats = det.subspace_stats
    data2 = rng.standard_normal((100, 5))
    det.fit(data2)
    assert det.subspace_stats is not first_stats
