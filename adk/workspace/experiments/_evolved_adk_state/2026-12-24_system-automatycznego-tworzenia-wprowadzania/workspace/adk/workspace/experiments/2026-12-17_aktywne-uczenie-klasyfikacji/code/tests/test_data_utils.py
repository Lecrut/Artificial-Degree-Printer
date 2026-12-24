import numpy as np
import pytest
from numpy.random import default_rng
from data_utils import load_dataset, split_initial_pool, get_budget_indices


class TestLoadDataset:

    def test_load_digits_shape_and_dtypes(self):
        X, y = load_dataset('digits')
        assert isinstance(X, np.ndarray)
        assert isinstance(y, np.ndarray)
        assert X.ndim == 2
        assert y.ndim == 1
        assert len(X) == len(y)
        assert X.shape[1] == 64
        assert np.issubdtype(X.dtype, np.floating)
        assert np.issubdtype(y.dtype, np.integer)

    def test_load_breast_cancer_shape(self):
        X, y = load_dataset('breast_cancer')
        assert X.ndim == 2
        assert X.shape[1] == 30
        assert y.ndim == 1
        assert len(X) == len(y)

    def test_load_wine_shape(self):
        X, y = load_dataset('wine')
        assert X.ndim == 2
        assert X.shape[1] == 13
        assert y.ndim == 1
        assert len(X) == len(y)

    def test_invalid_name_raises_keyerror(self):
        with pytest.raises(KeyError):
            load_dataset('nonexistent_dataset')

    def test_digits_has_multiple_classes(self):
        X, y = load_dataset('digits')
        assert len(np.unique(y)) > 1
        assert y.min() >= 0


class TestSplitInitialPool:

    def test_output_shapes(self):
        rng = default_rng(42)
        X = np.arange(20, dtype=np.float64).reshape(10, 2)
        y = np.array([0, 1, 0, 1, 0, 1, 0, 1, 0, 1])
        n_labeled = 5
        X_lab, y_lab, X_unlab, y_unlab, indices = split_initial_pool(X, y, n_labeled, rng)
        assert X_lab.shape == (5, 2)
        assert y_lab.shape == (5,)
        assert X_unlab.shape == (5, 2)
        assert y_unlab.shape == (5,)
        assert indices.shape == (5,)

    def test_labeled_and_unlabeled_indices_partition_all(self):
        rng = default_rng(123)
        X = np.arange(30, dtype=np.float64).reshape(10, 3)
        y = np.arange(10)
        n_labeled = 7
        X_lab, y_lab, X_unlab, y_unlab, indices = split_initial_pool(X, y, n_labeled, rng)
        unlab_set = set(indices.tolist())
        lab_set = set(range(10)) - unlab_set
        assert len(lab_set) == n_labeled
        assert len(unlab_set) == 10 - n_labeled
        assert unlab_set | lab_set == set(range(10))

    def test_unlabeled_indices_are_original_row_indices(self):
        rng = default_rng(99)
        X = np.arange(40, dtype=np.float64).reshape(20, 2)
        y = np.arange(20)
        n_labeled = 8
        X_lab, y_lab, X_unlab, y_unlab, indices = split_initial_pool(X, y, n_labeled, rng)
        for i, idx in enumerate(indices):
            assert np.array_equal(X_unlab[i], X[idx])
            assert y_unlab[i] == y[idx]

    def test_deterministic_with_same_rng(self):
        X = np.arange(20, dtype=np.float64).reshape(10, 2)
        y = np.arange(10)
        result1 = split_initial_pool(X, y, 4, default_rng(7))
        result2 = split_initial_pool(X, y, 4, default_rng(7))
        for a, b in zip(result1, result2):
            assert np.array_equal(a, b)

    def test_different_rng_gives_different_split(self):
        n_samples = 200
        n_labeled = 50
        X = np.random.default_rng(0).random((n_samples, 5))
        y = np.arange(n_samples)
        sets = set()
        for seed in range(10):
            _, _, _, _, idx = split_initial_pool(X, y, n_labeled, default_rng(seed))
            sets.add(tuple(sorted(idx.tolist())))
        assert len(sets) >= 5, f'Expected at least 5 distinct unlabeled index sets from 10 seeds, got {len(sets)}'

    def test_all_labeled_no_unlabeled(self):
        rng = default_rng(0)
        X = np.zeros((5, 3), dtype=np.float64)
        y = np.array([0, 1, 2, 3, 4])
        X_lab, y_lab, X_unlab, y_unlab, indices = split_initial_pool(X, y, 5, rng)
        assert X_lab.shape == (5, 3)
        assert y_lab.shape == (5,)
        assert X_unlab.shape == (0, 3)
        assert y_unlab.shape == (0,)
        assert indices.shape == (0,)

    def test_labeled_pool_contains_correct_rows(self):
        rng = default_rng(55)
        X = np.arange(30, dtype=np.float64).reshape(10, 3)
        y = np.arange(10)
        n_labeled = 6
        X_lab, y_lab, X_unlab, y_unlab, indices = split_initial_pool(X, y, n_labeled, rng)
        unlab_indices = set(indices.tolist())
        lab_indices = sorted(set(range(10)) - unlab_indices)
        assert len(lab_indices) == n_labeled
        expected_X_lab = sorted([tuple(row) for row in X[lab_indices]])
        actual_X_lab = sorted([tuple(row) for row in X_lab])
        assert actual_X_lab == expected_X_lab
        expected_y_lab = sorted([y[i] for i in lab_indices])
        actual_y_lab = sorted(y_lab.tolist())
        assert actual_y_lab == expected_y_lab
        assert np.array_equal(X_unlab, X[indices])
        for i in range(len(y_unlab)):
            assert y_unlab[i] == y[indices[i]]

    def test_no_duplicates_across_pools(self):
        rng = default_rng(42)
        X = np.arange(40, dtype=np.float64).reshape(20, 2)
        y = np.arange(20)
        n_labeled = 8
        X_lab, y_lab, X_unlab, y_unlab, indices = split_initial_pool(X, y, n_labeled, rng)
        lab_indices = sorted(set(range(20)) - set(indices.tolist()))
        all_indices = sorted(lab_indices + indices.tolist())
        assert len(all_indices) == len(set(all_indices))

    def test_split_preserves_all_data(self):
        rng = default_rng(77)
        X = np.random.default_rng(0).random((30, 4))
        y = np.array([0, 1] * 15)
        n_labeled = 10
        X_lab, y_lab, X_unlab, y_unlab, indices = split_initial_pool(X, y, n_labeled, rng)
        all_y = np.concatenate([y_lab, y_unlab])
        assert len(all_y) == 30
        assert sorted(all_y.tolist()) == sorted(y.tolist())


class TestGetBudgetIndices:

    def test_basic_truncation(self):
        assert get_budget_indices(100, 0.4) == 40

    def test_full_fraction_returns_n(self):
        assert get_budget_indices(178, 1.0) == 178

    def test_truncation_not_rounding(self):
        assert get_budget_indices(50, 0.33) == 16

    def test_zero_fraction(self):
        assert get_budget_indices(100, 0.0) == 0

    def test_result_is_non_negative_integer(self):
        result = get_budget_indices(200, 0.25)
        assert isinstance(result, int)
        assert result >= 0

    def test_result_not_exceeding_n_samples(self):
        assert get_budget_indices(37, 0.7) <= 37

    def test_uses_exact_formula(self):
        for n, frac in [(200, 0.4), (569, 0.3), (1797, 0.5)]:
            assert get_budget_indices(n, frac) == int(n * frac)
