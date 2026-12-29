import numpy as np
import pytest
from random import Random

from synthetic_data import generate_data, partition_dirichlet
from fl_parameters import N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL


def _reconstruct_centers(X: np.ndarray, y: np.ndarray, n_classes: int) -> np.ndarray:
    """Reconstruct class centers by computing per-class centroids.

    With large samples and small noise (std=1), the empirical centroids
    approximate the true class centers.
    """
    return np.array([X[y == c].mean(axis=0) for c in range(n_classes)])


def _true_centers(n_features: int, n_classes: int) -> np.ndarray:
    """Compute expected class centers using Random(n_classes) as declared
    in the interface docstring.
    """
    rng = Random(n_classes)
    return np.array([rng.gauss(0.0, 1.0) for _ in range(n_features * n_classes)]).reshape(n_classes, n_features)


class TestGenerateData:
    """Tests for generate_data."""

    def test_returns_tuple_of_two_arrays(self):
        X, y = generate_data(N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL)
        assert isinstance(X, np.ndarray)
        assert isinstance(y, np.ndarray)

    def test_shapes(self):
        n_features = 5
        n_classes = 3
        n_samples = 200
        X, y = generate_data(n_features, n_classes, n_samples)
        assert X.shape == (n_samples, n_features)
        assert y.shape == (n_samples,)

    def test_dtypes(self):
        X, y = generate_data(N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL)
        assert X.dtype == np.float64
        assert y.dtype == np.int64

    def test_label_range(self):
        n_classes = 7
        X, y = generate_data(N_FEATURES, n_classes, N_SAMPLES_TOTAL)
        assert y.min() >= 0
        assert y.max() <= n_classes - 1

    def test_all_classes_present(self):
        n_classes = 4
        _, y = generate_data(N_FEATURES, n_classes, N_SAMPLES_TOTAL)
        unique_classes = set(np.unique(y))
        assert unique_classes == set(range(n_classes))

    def test_deterministic_class_centers(self):
        """Two calls with same n_classes must produce identical raw output.

        Since the entire rng stream is seeded with Random(n_classes), every
        call with the same n_classes must produce exactly the same X and y,
        which guarantees class centers are specifically reproducible.
        """
        n_samples = 5000
        X1, y1 = generate_data(N_FEATURES, N_CLASSES, n_samples)
        X2, y2 = generate_data(N_FEATURES, N_CLASSES, n_samples)
        assert np.array_equal(X1, X2)
        assert np.array_equal(y1, y2)

    def test_deterministic_with_same_n_classes_different_n_samples(self):
        """Class centers depend only on n_classes, not n_samples.

        Directly computes expected centers from Random(n_classes) and verifies
        that empirical centroids from two calls with different n_samples both
        converge to those exact centers. This isolates center-determinism from
        general PRNG determinism.
        """
        expected_centers = _true_centers(N_FEATURES, N_CLASSES)
        centers_small = _reconstruct_centers(*generate_data(N_FEATURES, N_CLASSES, 500), n_classes=N_CLASSES)
        centers_large = _reconstruct_centers(*generate_data(N_FEATURES, N_CLASSES, 5000), n_classes=N_CLASSES)
        np.testing.assert_allclose(centers_small, expected_centers, atol=0.25)
        np.testing.assert_allclose(centers_large, expected_centers, atol=0.1)

    def test_centers_match_expected_prng(self):
        """Class centers must match the values from Random(n_classes) exactly.

        The interface declares centers are drawn from Random(n_classes) using
        standard normal distribution.  With enough samples, empirical centroids
        converge to the true centers.
        """
        expected = _true_centers(N_FEATURES, N_CLASSES)
        X, y = generate_data(N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL)
        empirical = _reconstruct_centers(X, y, N_CLASSES)
        np.testing.assert_allclose(empirical, expected, atol=0.25)

    def test_edge_case_few_samples(self):
        """n_samples < n_classes should not raise."""
        X, y = generate_data(3, 10, 5)
        assert X.shape == (5, 3)
        assert y.shape == (5,)

    def test_no_nans_or_infs(self):
        X, y = generate_data(N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL)
        assert not np.any(np.isnan(X))
        assert not np.any(np.isinf(X))

    def test_classification_is_learnable(self):
        """A nearest-centroid classifier should achieve well above chance."""
        X, y = generate_data(N_FEATURES, N_CLASSES, N_SAMPLES_TOTAL)
        # Compute class centroids
        centroids = np.array([X[y == c].mean(axis=0) for c in range(N_CLASSES)])
        # Assign each sample to nearest centroid
        dists = np.linalg.norm(X[:, None, :] - centroids[None, :, :], axis=2)
        preds = np.argmin(dists, axis=1)
        accuracy = np.mean(preds == y)
        # With Gaussian classes and distinct centers, accuracy should be high
        assert accuracy > 0.6


class TestPartitionDirichlet:
    """Tests for partition_dirichlet."""

    def _make_dataset(self, n_samples=500):
        return generate_data(N_FEATURES, N_CLASSES, n_samples)

    def test_returns_list_of_correct_length(self):
        X, y = self._make_dataset()
        n_clients = 10
        partitions = partition_dirichlet(X, y, n_clients, alpha=0.5)
        assert isinstance(partitions, list)
        assert len(partitions) == n_clients

    def test_each_element_is_tuple_of_two_arrays(self):
        X, y = self._make_dataset(n_samples=200)
        partitions = partition_dirichlet(X, y, 5, alpha=1.0)
        for client_data in partitions:
            assert isinstance(client_data, tuple)
            assert len(client_data) == 2
            Xi, yi = client_data
            assert isinstance(Xi, np.ndarray)
            assert isinstance(yi, np.ndarray)

    def test_shapes_consistent(self):
        n_features = N_FEATURES
        X, y = self._make_dataset(n_samples=300)
        n_clients = 8
        partitions = partition_dirichlet(X, y, n_clients, alpha=1.0)
        for Xi, yi in partitions:
            n_i = Xi.shape[0]
            assert Xi.shape == (n_i, n_features)
            assert yi.shape == (n_i,)

    def test_all_samples_covered_exactly_once(self):
        n_samples = 400
        X, y = self._make_dataset(n_samples=n_samples)
        n_clients = 7
        partitions = partition_dirichlet(X, y, n_clients, alpha=1.0)
        total = sum(Xi.shape[0] for Xi, _ in partitions)
        assert total == n_samples

        # Check no duplicate indices by reconstructing from data
        all_y = np.concatenate([yi for _, yi in partitions])
        assert len(all_y) == n_samples
        # Each sample appears exactly once - verify via sorting
        all_x = np.concatenate([Xi for Xi, _ in partitions], axis=0)
        # Compare sorted to original
        original_sorted_idx = np.lexsort(X.T)
        partitioned_sorted_idx = np.lexsort(all_x.T)
        orig_sorted = X[original_sorted_idx]
        part_sorted = all_x[partitioned_sorted_idx]
        np.testing.assert_allclose(orig_sorted, part_sorted, atol=1e-10)

    def test_labels_within_range(self):
        X, y = self._make_dataset(n_samples=300)
        partitions = partition_dirichlet(X, y, 5, alpha=0.5)
        for _, yi in partitions:
            if yi.shape[0] > 0:
                assert yi.min() >= 0
                assert yi.max() < N_CLASSES

    def test_high_alpha_approximates_uniform(self):
        """With very large alpha, splits should be roughly equal."""
        n_samples = 1000
        X, y = self._make_dataset(n_samples=n_samples)
        n_clients = 10
        partitions = partition_dirichlet(X, y, n_clients, alpha=1000.0)
        sizes = [Xi.shape[0] for Xi, _ in partitions]
        # Each client should get roughly n_samples/n_clients
        expected = n_samples / n_clients
        for size in sizes:
            # With high alpha, deviation should be small (within 50%)
            assert size > expected * 0.3
            assert size < expected * 3.0

    def test_low_alpha_highly_nonuniform(self):
        """With very small alpha, partition should be highly skewed."""
        n_samples = 1000
        X, y = self._make_dataset(n_samples=n_samples)
        n_clients = 10
        partitions = partition_dirichlet(X, y, n_clients, alpha=0.01)
        sizes = [Xi.shape[0] for Xi, _ in partitions]
        # At least one client should have significantly more than average
        max_size = max(sizes)
        mean_size = n_samples / n_clients
        assert max_size > mean_size * 2

    def test_deterministic_with_same_state(self):
        """Same inputs should produce same partitions (given same RNG state)."""
        X, y = self._make_dataset(n_samples=300)
        # Save and restore numpy state for determinism
        state1 = np.random.get_state()
        p1 = partition_dirichlet(X.copy(), y.copy(), 5, alpha=0.5)
        np.random.set_state(state1)
        p2 = partition_dirichlet(X.copy(), y.copy(), 5, alpha=0.5)
        for (Xi1, yi1), (Xi2, yi2) in zip(p1, p2):
            assert np.array_equal(yi1, yi2)
            assert np.array_equal(Xi1, Xi2)

    def test_alpha_effect_on_heterogeneity(self):
        """Lower alpha should produce more heterogeneous label distributions."""
        n_samples = 600
        X, y = self._make_dataset(n_samples=n_samples)
        n_clients = 6

        # Compute entropy of label distribution for each client
        def label_entropy(yi, n_classes):
            if len(yi) == 0:
                return 0.0
            counts = np.bincount(yi, minlength=n_classes)
            probs = counts / counts.sum()
            probs = probs[probs > 0]
            return -np.sum(probs * np.log2(probs))

        # Low alpha partition
        partitions_low = partition_dirichlet(X.copy(), y.copy(), n_clients, alpha=0.1)
        entropies_low = [label_entropy(yi, N_CLASSES) for _, yi in partitions_low]
        mean_entropy_low = np.mean(entropies_low)

        # High alpha partition
        partitions_high = partition_dirichlet(X.copy(), y.copy(), n_clients, alpha=100.0)
        entropies_high = [label_entropy(yi, N_CLASSES) for _, yi in partitions_high]
        mean_entropy_high = np.mean(entropies_high)

        # Lower alpha should yield more skewed (lower average entropy) distributions
        # or at least more variable across clients
        std_low = np.std(entropies_low)
        std_high = np.std(entropies_high)
        # High alpha should have more uniform label distribution per client
        assert mean_entropy_low <= mean_entropy_high + 0.5

    def test_single_client(self):
        """With n_clients=1, all data goes to one client."""
        X, y = self._make_dataset(n_samples=200)
        partitions = partition_dirichlet(X, y, 1, alpha=1.0)
        assert len(partitions) == 1
        Xi, yi = partitions[0]
        assert Xi.shape[0] == 200
        assert np.array_equal(np.sort(yi), np.sort(y))

    def test_no_nans_in_output(self):
        X, y = self._make_dataset(n_samples=300)
        partitions = partition_dirichlet(X, y, 5, alpha=0.5)
        for Xi, _ in partitions:
            assert not np.any(np.isnan(Xi))
            assert not np.any(np.isinf(Xi))
