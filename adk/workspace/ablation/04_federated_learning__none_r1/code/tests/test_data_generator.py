import numpy as np
import pytest
from data_generator import generate_dataset, partition_noniid


class TestGenerateDataset:
    def test_output_shapes(self):
        data, labels = generate_dataset(120, 8, 4, seed=42)
        assert data.shape == (120, 8)
        assert labels.shape == (120,)

    def test_output_dtypes(self):
        data, labels = generate_dataset(90, 5, 3, seed=7)
        assert data.dtype == np.float64
        assert labels.dtype == np.int32

    def test_label_range(self):
        data, labels = generate_dataset(150, 6, 5, seed=1)
        assert set(np.unique(labels)) == set(range(5))

    def test_determinism_same_seed(self):
        d1, l1 = generate_dataset(100, 7, 3, seed=99)
        d2, l2 = generate_dataset(100, 7, 3, seed=99)
        assert np.array_equal(d1, d2)
        assert np.array_equal(l1, l2)

    def test_different_seeds_differ(self):
        d1, l1 = generate_dataset(100, 7, 3, seed=10)
        d2, l2 = generate_dataset(100, 7, 3, seed=20)
        assert not np.array_equal(d1, d2)

    def test_uneven_distribution(self):
        """n_samples not divisible: first (n_samples % n_classes) classes get one extra."""
        n_samples, n_classes = 10, 3
        _, labels = generate_dataset(n_samples, 4, n_classes, seed=55)
        counts = [int(np.sum(labels == c)) for c in range(n_classes)]
        remainder = n_samples % n_classes
        for c in range(remainder):
            assert counts[c] == n_samples // n_classes + 1, (
                f"Class {c} should get one extra sample"
            )
        for c in range(remainder, n_classes):
            assert counts[c] == n_samples // n_classes, (
                f"Class {c} should not get extra sample"
            )

    def test_even_distribution(self):
        """n_samples divisible by n_classes: each class gets exactly n_samples // n_classes."""
        n_samples, n_classes = 12, 4
        _, labels = generate_dataset(n_samples, 5, n_classes, seed=33)
        for c in range(n_classes):
            assert int(np.sum(labels == c)) == n_samples // n_classes

    def test_learnable_separation(self):
        """With enough samples per class the data should be linearly separable.
        A nearest-centroid classifier should achieve accuracy well above random."""
        n_samples, n_features, n_classes = 300, 5, 3
        data, labels = generate_dataset(n_samples, n_features, n_classes, seed=0)
        # Compute class centroids
        centroids = np.stack(
            [data[labels == c].mean(axis=0) for c in range(n_classes)]
        )
        # Classify each point to nearest centroid
        dists = np.linalg.norm(data[:, None, :] - centroids[None, :, :], axis=2)
        preds = np.argmin(dists, axis=1)
        accuracy = np.mean(preds == labels)
        # Random baseline is 1/n_classes ~ 0.33; require significantly better
        assert accuracy > 0.70, (
            f"Data should be linearly separable, got accuracy={accuracy:.3f}"
        )


class TestPartitionNoniid:
    def test_number_of_clients(self):
        data, labels = generate_dataset(60, 4, 3, seed=1)
        partitions = partition_noniid(data, labels, n_clients=5, alpha=1.0, seed=42)
        assert len(partitions) == 5

    def test_all_samples_preserved(self):
        data, labels = generate_dataset(100, 5, 3, seed=2)
        partitions = partition_noniid(data, labels, n_clients=4, alpha=1.0, seed=7)
        total = sum(len(y) for _, y in partitions)
        assert total == len(labels)

    def test_sub_array_shapes(self):
        n_clients = 3
        data, labels = generate_dataset(90, 4, 3, seed=3)
        partitions = partition_noniid(data, labels, n_clients=n_clients, alpha=1.0, seed=8)
        for X, y in partitions:
            assert X.ndim == 2
            assert X.shape[1] == 4
            assert y.ndim == 1
            assert len(y) == X.shape[0]

    def test_determinism_same_seed(self):
        data, labels = generate_dataset(80, 5, 3, seed=4)
        p1 = partition_noniid(data, labels, n_clients=4, alpha=0.5, seed=100)
        p2 = partition_noniid(data, labels, n_clients=4, alpha=0.5, seed=100)
        for (X1, y1), (X2, y2) in zip(p1, p2):
            assert np.array_equal(X1, X2)
            assert np.array_equal(y1, y2)

    def test_different_seeds_differ(self):
        data, labels = generate_dataset(100, 5, 3, seed=5)
        p1 = partition_noniid(data, labels, n_clients=5, alpha=0.5, seed=200)
        p2 = partition_noniid(data, labels, n_clients=5, alpha=0.5, seed=300)
        sizes1 = [len(y) for _, y in p1]
        sizes2 = [len(y) for _, y in p2]
        assert sizes1 != sizes2, "Different seeds should yield different partitions"

    def test_labels_are_subset_of_original(self):
        data, labels = generate_dataset(80, 4, 3, seed=6)
        unique_orig = set(np.unique(labels).tolist())
        partitions = partition_noniid(data, labels, n_clients=4, alpha=1.0, seed=11)
        for _, y in partitions:
            assert set(np.unique(y).tolist()).issubset(unique_orig)

    def test_empty_input(self):
        data = np.empty((0, 5), dtype=np.float64)
        labels = np.empty((0,), dtype=np.int32)
        partitions = partition_noniid(data, labels, n_clients=3, alpha=1.0, seed=0)
        assert len(partitions) == 3
        for X, y in partitions:
            assert len(X) == 0
            assert len(y) == 0

    def test_high_alpha_near_uniform(self):
        """Large alpha produces near-uniform class distributions across clients.
        Each client should hold roughly equal numbers per class."""
        n_samples, n_classes, n_clients = 300, 3, 5
        data, labels = generate_dataset(n_samples, 5, n_classes, seed=7)
        alpha = 100.0  # very large => near-uniform Dirichlet
        partitions = partition_noniid(data, labels, n_clients=n_clients, alpha=alpha, seed=13)
        # Total per-class counts across all clients
        for c in range(n_classes):
            class_counts = [int(np.sum(y == c)) for _, y in partitions]
            # With near-uniform split, max/min ratio should be small
            nonzero = [cnt for cnt in class_counts if cnt > 0]
            assert len(nonzero) == n_clients, (
                f"All clients should have class {c} samples with high alpha"
            )
            ratio = max(class_counts) / min(class_counts)
            assert ratio < 3.0, (
                f"Partition should be near-uniform, but ratio={ratio:.2f}"
            )

    def test_low_alpha_highly_skewed(self):
        """Small alpha produces highly skewed partitions.
        At least one client should hold a dominant fraction of some class."""
        n_samples, n_classes, n_clients = 200, 3, 5
        data, labels = generate_dataset(n_samples, 5, n_classes, seed=8)
        alpha = 0.01  # very small => very skewed
        partitions = partition_noniid(data, labels, n_clients=n_clients, alpha=alpha, seed=17)
        # Check that for at least one class, one client has > 50% of samples
        found_skew = False
        for c in range(n_classes):
            class_counts = [int(np.sum(y == c)) for _, y in partitions]
            total_class = sum(class_counts)
            if total_class > 0:
                max_fraction = max(class_counts) / total_class
                if max_fraction > 0.5:
                    found_skew = True
                    break
        assert found_skew, (
            "With very small alpha, at least one client should dominate a class"
        )
