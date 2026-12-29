from data import generate_data, sample_stragglers, get_client_batches, CLIENT_DATA_KEYS
import numpy as np
import pytest


def test_client_data_keys_value():
    """CLIENT_DATA_KEYS is a list containing 'X', 'y', 'n_samples'."""
    assert CLIENT_DATA_KEYS == ['X', 'y', 'n_samples']


def test_generate_data_deterministic():
    """Two calls with the same seed produce identical output."""
    result1 = generate_data(5, 0.5, 3, 30, 42)
    result2 = generate_data(5, 0.5, 3, 30, 42)
    assert np.array_equal(result1['clients'][0]['X'], result2['clients'][0]['X'])
    assert np.array_equal(result1['clients'][0]['y'], result2['clients'][0]['y'])
    assert result1['clients'][1]['n_samples'] == result2['clients'][1]['n_samples']
    assert np.array_equal(result1['test']['X'], result2['test']['X'])


def test_generate_data_different_seeds_differ():
    """Different seeds produce different partitions."""
    r1 = generate_data(5, 0.5, 3, 30, 1)
    r2 = generate_data(5, 0.5, 3, 30, 2)
    # At least one client should differ
    any_diff = False
    for i in range(5):
        if not np.array_equal(r1['clients'][i]['X'], r2['clients'][i]['X']):
            any_diff = True
            break
    assert any_diff


def test_generate_data_structure():
    """Returned dict has correct structure and types."""
    num_clients, num_classes = 4, 3
    result = generate_data(num_clients, 0.5, num_classes, 20, 7)
    assert 'clients' in result
    assert 'test' in result
    assert len(result['clients']) == num_clients
    for i in range(num_clients):
        c = result['clients'][i]
        assert 'X' in c and 'y' in c and 'n_samples' in c
        assert isinstance(c['n_samples'], int)
        assert c['X'].dtype == np.float64
        assert c['y'].dtype == np.int64
        if c['n_samples'] > 0:
            assert c['X'].ndim == 2
            assert c['y'].ndim == 1
            assert c['X'].shape[0] == c['n_samples']
            assert c['y'].shape[0] == c['n_samples']
            assert c['y'].min() >= 0
            assert c['y'].max() < num_classes
    assert result['test']['X'].dtype == np.float64
    assert result['test']['y'].dtype == np.int64


def test_generate_data_test_set_nonempty():
    """The held-out test set must be non-empty."""
    result = generate_data(5, 0.5, 3, 50, 99)
    assert result['test']['X'].shape[0] > 0
    assert result['test']['X'].shape[0] == result['test']['y'].shape[0]


def test_sample_stragglers_deterministic():
    """Same arguments yield the same list."""
    r1 = sample_stragglers(num_clients=10, straggler_fraction=0.3, seed=1)
    r2 = sample_stragglers(num_clients=10, straggler_fraction=0.3, seed=1)
    assert r1 == r2


def test_sample_stragglers_zero_fraction():
    """straggler_fraction=0 returns an empty list."""
    result = sample_stragglers(num_clients=10, straggler_fraction=0.0, seed=0)
    assert result == []
    assert isinstance(result, list)


def test_sample_stragglers_full_fraction():
    """straggler_fraction=1.0 returns all clients."""
    result = sample_stragglers(num_clients=5, straggler_fraction=1.0, seed=42)
    assert len(result) == 5
    assert sorted(result) == [0, 1, 2, 3, 4]


def test_sample_stragglers_valid_indices_no_duplicates():
    """Indices are valid, unique, and correct count."""
    num_clients, frac = 10, 0.4
    result = sample_stragglers(num_clients=num_clients,
                               straggler_fraction=frac, seed=55)
    expected_len = int(num_clients * frac)
    assert len(result) == expected_len
    assert len(set(result)) == expected_len
    assert all(0 <= idx < num_clients for idx in result)


def test_sample_stragglers_nonzero_nontrivial():
    """Non-zero fraction actually selects clients (positive test)."""
    # With fraction 0.3 and 10 clients we expect 3 stragglers
    result = sample_stragglers(num_clients=10, straggler_fraction=0.3, seed=10)
    assert len(result) > 0
    # Different seeds should produce different sets with high probability
    result2 = sample_stragglers(num_clients=10, straggler_fraction=0.3, seed=999)
    assert result != result2


def _make_client_data(n_samples=20, n_features=5):
    """Helper to build a minimal client_data dict."""
    rng = np.random.default_rng(0)
    return {
        'X': rng.standard_normal((n_samples, n_features)).astype(np.float64),
        'y': rng.integers(0, 3, size=n_samples).astype(np.int64),
        'n_samples': n_samples,
    }


def test_get_client_batches_empty_client():
    """Empty client data returns an empty list."""
    client_data = {'X': np.empty((0, 5), dtype=np.float64),
                   'y': np.empty((0,), dtype=np.int64),
                   'n_samples': 0}
    rng = np.random.default_rng(0)
    result = get_client_batches(client_data, batch_size=8, epoch=0, rng=rng)
    assert result == []


def test_get_client_batches_single_batch():
    """Fewer samples than batch_size yields one batch."""
    client_data = _make_client_data(n_samples=10, n_features=4)
    rng = np.random.default_rng(1)
    result = get_client_batches(client_data, batch_size=50, epoch=0, rng=rng)
    assert len(result) == 1
    X_batch, y_batch = result[0]
    assert X_batch.shape == (10, 4)
    assert y_batch.shape == (10,)


def test_get_client_batches_full_coverage():
    """All samples are covered exactly once across batches."""
    n = 23
    client_data = _make_client_data(n_samples=n, n_features=3)
    rng = np.random.default_rng(2)
    batch_size = 10
    result = get_client_batches(client_data, batch_size=batch_size,
                                epoch=0, rng=rng)
    total = sum(len(yb) for _, yb in result)
    assert total == n


def test_get_client_batches_correct_batch_shapes():
    """Batch sizes are at most batch_size, last may be smaller."""
    n = 25
    client_data = _make_client_data(n_samples=n, n_features=4)
    rng = np.random.default_rng(3)
    batch_size = 10
    result = get_client_batches(client_data, batch_size=batch_size,
                                epoch=0, rng=rng)
    # 25 / 10 -> 3 batches: 10, 10, 5
    assert len(result) == 3
    assert result[0][0].shape[0] <= batch_size
    assert result[1][0].shape[0] <= batch_size
    assert result[2][0].shape[0] <= batch_size
    # Exactly one batch is smaller
    assert sum(1 for Xb, _ in result if Xb.shape[0] < batch_size) == 1


def test_get_client_batches_deterministic():
    """Same rng state produces same batches."""
    client_data = _make_client_data(n_samples=15, n_features=3)
    rng1 = np.random.default_rng(123)
    rng2 = np.random.default_rng(123)
    r1 = get_client_batches(client_data, batch_size=5, epoch=0, rng=rng1)
    r2 = get_client_batches(client_data, batch_size=5, epoch=0, rng=rng2)
    assert len(r1) == len(r2)
    for (X1, y1), (X2, y2) in zip(r1, r2):
        assert np.array_equal(X1, X2)
        assert np.array_equal(y1, y2)


def test_get_client_batches_batch_types():
    """Each batch is a tuple of two numpy ndarrays."""
    client_data = _make_client_data(n_samples=12, n_features=3)
    rng = np.random.default_rng(5)
    result = get_client_batches(client_data, batch_size=5, epoch=0, rng=rng)
    for item in result:
        assert isinstance(item, tuple)
        assert len(item) == 2
        X_batch, y_batch = item
        assert isinstance(X_batch, np.ndarray)
        assert isinstance(y_batch, np.ndarray)
        assert X_batch.ndim == 2
        assert y_batch.ndim == 1


def test_get_client_batches_preserves_labels():
    """Labels from batches match the original labels (as a multiset)."""
    client_data = _make_client_data(n_samples=20, n_features=3)
    rng = np.random.default_rng(7)
    result = get_client_batches(client_data, batch_size=7, epoch=0, rng=rng)
    all_y = np.concatenate([yb for _, yb in result])
    orig_sorted = np.sort(client_data['y'])
    assert np.array_equal(np.sort(all_y), orig_sorted)
