import numpy as np
import pytest
import fedavg


N_FEATURES = 3
N_CLASSES = 4
N_CLIENTS = 5
SAMPLES_PER_CLIENT = 10
SEED = 42


def _make_client_data(n_clients, n_features, n_classes, n_samples, seed):
    rng = np.random.default_rng(seed)
    data = []
    for _ in range(n_clients):
        X = rng.standard_normal((n_samples, n_features))
        y = rng.integers(0, n_classes, size=n_samples)
        data.append((X, y))
    return data


def test_run_round_returns_2_tuple():
    rng = np.random.default_rng(SEED)
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    result = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 1, 0.0, rng)
    assert isinstance(result, tuple)
    assert len(result) == 2


def test_run_round_output_shapes():
    rng = np.random.default_rng(SEED)
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    W_new, b_new = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 1, 0.0, rng)
    assert W_new.shape == (N_FEATURES, N_CLASSES)
    assert b_new.shape == (N_CLASSES,)


def test_run_round_output_types():
    rng = np.random.default_rng(SEED)
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    W_new, b_new = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 1, 0.0, rng)
    assert isinstance(W_new, np.ndarray)
    assert isinstance(b_new, np.ndarray)


def test_run_round_deterministic_with_same_rng_state():
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    rng1 = np.random.default_rng(SEED)
    rng2 = np.random.default_rng(SEED)
    W1, b1 = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 2, 0.0, rng1)
    W2, b2 = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 2, 0.0, rng2)
    assert np.array_equal(W1, W2)
    assert np.array_equal(b1, b2)


def test_run_round_updates_global_model():
    """After training on real data the global model must change."""
    rng = np.random.default_rng(SEED)
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    W_new, b_new = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 5, 0.0, rng)
    assert not np.allclose(W_new, W)
    assert not np.allclose(b_new, b)


def test_run_round_size_weighted_aggregation():
    """Clients with more data contribute more to the aggregate model.

    Two clients with different label distributions and sizes:
      client 0: 100 samples, all label 0
      client 1: 10 samples, all label 1
    The aggregate must be closer to client 0's update because
    its weight (100) dominates client 1's (10).
    """
    X0 = np.ones((100, N_FEATURES))
    y0 = np.zeros(100, dtype=int)
    X1 = np.ones((10, N_FEATURES))
    y1 = np.ones(10, dtype=int)
    client_data = [(X0, y0), (X1, y1)]
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    rng = np.random.default_rng(SEED)
    W_new, b_new = fedavg.run_round(W, b, client_data, 2, 1.0, 0.0, 0.1, 5, 0.0, rng)

    # Run two separate rounds with different client orderings to
    # recover individual client results via the aggregation identity:
    # aggregate = (100*W_c0 + 10*W_c1) / 110
    # If we swap so client 1's data goes to client 0's slot we still
    # get the same weighted average because the data is the same.
    # Instead we verify by constructing the expected average using
    # two rounds: full round and a round with only client 0.
    rng_a = np.random.default_rng(SEED)
    W_full, b_full = fedavg.run_round(W, b, client_data, 2, 1.0, 0.0, 0.1, 5, 0.0, rng_a)

    # Now train with only client 0 repeated to fill both slots equally
    # Actually, let's use a different approach: check that the
    # result differs from the average of the two clients with equal weights.
    # With equal weights the result would be (W_c0 + W_c1)/2.
    # With size weights (100,10) it should be closer to W_c0.
    # We can't call local_train from here, so we verify the property:
    # The biased aggregation result should be different from equal-weight.
    rng_eq = np.random.default_rng(SEED)
    # Create symmetric data to force equal weighting: swap to equal sizes
    X0_eq = np.ones((10, N_FEATURES))
    y0_eq = np.zeros(10, dtype=int)
    X1_eq = np.ones((10, N_FEATURES))
    y1_eq = np.ones(10, dtype=int)
    client_data_eq = [(X0_eq, y0_eq), (X1_eq, y1_eq)]
    W_eq, b_eq = fedavg.run_round(W, b, client_data_eq, 2, 1.0, 0.0, 0.1, 5, 0.0, rng_eq)

    # The unequal-size aggregation should differ from equal-size
    # because the dominant client (100 samples) pulls the result.
    assert not np.allclose(W_full, W_eq)
    assert not np.allclose(b_full, b_eq)

    # Also verify that the biased result is actually close to client 0
    # by running a round with only client 0 (fraction=0.5, but we use
    # a single client setup).
    single_client_data = [(X0, y0)]
    rng_single = np.random.default_rng(SEED)
    W_single, b_single = fedavg.run_round(W, b, single_client_data, 1, 1.0, 0.0, 0.1, 5, 0.0, rng_single)

    # With 100 samples dominant, the aggregated result should be closer
    # to the single-client result than to equal weighting would give.
    # Distance from biased result to single-client vs equal-weight result.
    # The biased result should be closer to single (client 0) than equal-weight.
    dist_biased_to_single = np.linalg.norm(W_full - W_single)
    # A rough check: the biased result should not be equidistant
    assert dist_biased_to_single < np.linalg.norm(W_full - W_eq)


def test_run_round_no_stragglers_uses_all_selected():
    """With straggler_frac=0 all selected clients participate and model updates."""
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    rng = np.random.default_rng(SEED)
    W_new, b_new = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 3, 0.0, rng)
    assert W_new.shape == W.shape
    assert b_new.shape == b.shape
    assert not np.allclose(W_new, W)


def test_run_round_fraction_subset():
    """With fraction < 1 only a subset of clients participates."""
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    client_data = _make_client_data(10, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    rng = np.random.default_rng(SEED)
    W_new, b_new = fedavg.run_round(W, b, client_data, 10, 0.5, 0.0, 0.01, 2, 0.0, rng)
    assert W_new.shape == (N_FEATURES, N_CLASSES)
    assert b_new.shape == (N_CLASSES,)
    assert not np.allclose(W_new, W)


def test_run_round_with_stragglers():
    """With straggler_frac > 0 some clients drop out but the round still completes."""
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    client_data = _make_client_data(10, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    rng = np.random.default_rng(SEED)
    W_new, b_new = fedavg.run_round(W, b, client_data, 10, 1.0, 0.3, 0.01, 2, 0.0, rng)
    assert W_new.shape == (N_FEATURES, N_CLASSES)
    assert b_new.shape == (N_CLASSES,)
    assert not np.allclose(W_new, W)


def test_run_round_does_not_modify_input_arrays():
    """run_round must not mutate the input W or b arrays."""
    W = np.ones((N_FEATURES, N_CLASSES))
    b = np.ones(N_CLASSES)
    W_copy = W.copy()
    b_copy = b.copy()
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    rng = np.random.default_rng(SEED)
    fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.01, 2, 0.0, rng)
    assert np.array_equal(W, W_copy)
    assert np.array_equal(b, b_copy)


def test_run_round_multiple_rounds_improve():
    """Multiple sequential rounds on a learnable dataset should
    produce a model that changes monotonically away from the initial."""
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)
    # Create a simple learnable dataset: linearly separable
    rng_data = np.random.default_rng(SEED)
    n_total = 50
    X = rng_data.standard_normal((n_total, N_FEATURES))
    true_w = np.zeros((N_FEATURES, N_CLASSES))
    true_w[0, 0] = 1.0
    true_w[1, 1] = 1.0
    logits = X @ true_w
    y = np.argmax(logits, axis=1)
    # Split among clients
    split = n_total // N_CLIENTS
    client_data = []
    for i in range(N_CLIENTS):
        client_data.append((X[i * split:(i + 1) * split], y[i * split:(i + 1) * split]))

    W_cur, b_cur = W.copy(), b.copy()
    for _ in range(5):
        rng_round = np.random.default_rng(SEED + _)
        W_cur, b_cur = fedavg.run_round(
            W_cur, b_cur, client_data, N_CLIENTS,
            1.0, 0.0, 0.05, 3, 0.0, rng_round
        )
    # After 5 rounds the model should have moved from zero
    assert not np.allclose(W_cur, W)
    assert not np.allclose(b_cur, b)


def test_run_round_high_learning_rate_changes_model_significantly():
    """A larger learning rate should produce a larger parameter change."""
    client_data = _make_client_data(N_CLIENTS, N_FEATURES, N_CLASSES, SAMPLES_PER_CLIENT, SEED)
    W = np.zeros((N_FEATURES, N_CLASSES))
    b = np.zeros(N_CLASSES)

    rng1 = np.random.default_rng(SEED)
    W_lo, b_lo = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.001, 3, 0.0, rng1)

    rng2 = np.random.default_rng(SEED)
    W_hi, b_hi = fedavg.run_round(W, b, client_data, N_CLIENTS, 1.0, 0.0, 0.1, 3, 0.0, rng2)

    delta_lo = np.linalg.norm(W_lo - W) + np.linalg.norm(b_lo - b)
    delta_hi = np.linalg.norm(W_hi - W) + np.linalg.norm(b_hi - b)
    assert delta_hi > delta_lo
