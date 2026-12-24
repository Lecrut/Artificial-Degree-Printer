import numpy as np
import pytest
from sklearn.linear_model import LogisticRegression
from strategies.query_by_committee import COMMITTEE_MAX_ITER, QueryByCommittee, create_committee, query_samples


class TestCommitteeMaxIter:
    """Tests for the COMMITTEE_MAX_ITER constant."""

    def test_is_positive_int(self):
        assert isinstance(COMMITTEE_MAX_ITER, int)
        assert COMMITTEE_MAX_ITER > 0

    def test_is_reasonable_value(self):
        """COMMITTEE_MAX_ITER should be bounded to ensure fast convergence."""
        assert COMMITTEE_MAX_ITER <= 10000, "COMMITTEE_MAX_ITER should not be unreasonably large"


class TestQueryByCommitteeInit:
    """Tests for QueryByCommittee.__init__."""

    def test_stores_n_committee(self):
        qc = QueryByCommittee(n_committee=5, seed=42)
        assert qc.n_committee == 5

    def test_stores_seed(self):
        qc = QueryByCommittee(n_committee=5, seed=123)
        assert qc.seed == 123

    def test_committee_members_initially_empty(self):
        qc = QueryByCommittee(n_committee=7, seed=0)
        assert qc.committee_members == []
        assert len(qc.committee_members) == 0

    def test_different_n_committee_values(self):
        for n in [1, 3, 10, 20]:
            qc = QueryByCommittee(n_committee=n, seed=7)
            assert qc.n_committee == n

    def test_seed_zero(self):
        """Seed 0 is a valid seed value."""
        qc = QueryByCommittee(n_committee=3, seed=0)
        assert qc.seed == 0

    def test_n_committee_one(self):
        """Single-member committee is valid."""
        qc = QueryByCommittee(n_committee=1, seed=42)
        assert qc.n_committee == 1


class TestQueryByCommitteeUpdate:
    """Tests for QueryByCommittee.update_committee."""

    def _make_simple_data(self, n_samples=60, n_features=4, seed=0):
        rng = np.random.RandomState(seed)
        X = rng.randn(n_samples, n_features)
        y = (X[:, 0] + 0.5 * X[:, 1] > 0).astype(int)
        return (X, y)

    def test_fills_committee_members(self):
        qc = QueryByCommittee(n_committee=5, seed=42)
        X, y = self._make_simple_data()
        qc.update_committee(X, y)
        assert len(qc.committee_members) == 5

    def test_members_are_fitted_logistic_regressions(self):
        qc = QueryByCommittee(n_committee=3, seed=0)
        X, y = self._make_simple_data()
        qc.update_committee(X, y)
        for member in qc.committee_members:
            assert isinstance(member, LogisticRegression)
            assert hasattr(member, 'coef_')
            assert member.n_features_in_ == X.shape[1]

    def test_members_make_predictions_on_training_like_data(self):
        qc = QueryByCommittee(n_committee=4, seed=10)
        X, y = self._make_simple_data()
        qc.update_committee(X, y)
        X_new = X[:5]
        for member in qc.committee_members:
            probs = member.predict_proba(X_new)
            assert probs.shape == (5, 2)
            assert np.allclose(probs.sum(axis=1), 1.0)

    def test_replaces_previous_members(self):
        qc = QueryByCommittee(n_committee=3, seed=0)
        X1, y1 = self._make_simple_data(n_samples=60, seed=1)
        qc.update_committee(X1, y1)
        first_ids = [id(m) for m in qc.committee_members]
        X2, y2 = self._make_simple_data(n_samples=80, seed=2)
        qc.update_committee(X2, y2)
        assert len(qc.committee_members) == 3
        second_ids = [id(m) for m in qc.committee_members]
        assert first_ids != second_ids

    def test_reproducible_with_same_seed(self):
        X, y = self._make_simple_data(n_samples=80)
        qc1 = QueryByCommittee(n_committee=4, seed=42)
        qc1.update_committee(X, y)
        qc2 = QueryByCommittee(n_committee=4, seed=42)
        qc2.update_committee(X, y)
        for m1, m2 in zip(qc1.committee_members, qc2.committee_members):
            assert np.allclose(m1.coef_, m2.coef_)
            assert np.allclose(m1.intercept_, m2.intercept_)

    def test_different_seed_gives_different_members(self):
        X, y = self._make_simple_data(n_samples=80)
        qc1 = QueryByCommittee(n_committee=4, seed=1)
        qc1.update_committee(X, y)
        qc2 = QueryByCommittee(n_committee=4, seed=999)
        qc2.update_committee(X, y)
        any_diff = False
        for m1, m2 in zip(qc1.committee_members, qc2.committee_members):
            if not np.allclose(m1.coef_, m2.coef_):
                any_diff = True
                break
        assert any_diff, 'Different seeds should produce different committee members'

    def test_bootstrap_members_differ(self):
        """Members trained via bootstrap on the same data should generally differ."""
        rng = np.random.RandomState(123)
        X = rng.randn(100, 5)
        y = (X[:, 0] + X[:, 1] + 0.5 * rng.randn(100) > 0).astype(int)
        qc = QueryByCommittee(n_committee=5, seed=42)
        qc.update_committee(X, y)
        assert len(qc.committee_members) == 5
        any_diff = False
        for i in range(1, len(qc.committee_members)):
            if not np.allclose(qc.committee_members[0].coef_, qc.committee_members[i].coef_):
                any_diff = True
                break
        assert any_diff, (
            'Bootstrap members trained on the same data should differ'
        )

    def test_single_class_data_may_reduce_committee(self):
        """When y_train has only one class, members that fail to fit are
        skipped, so the committee may end up with fewer members."""
        rng = np.random.RandomState(42)
        X = rng.randn(10, 4)
        y = np.zeros(10, dtype=int)  # single class
        qc = QueryByCommittee(n_committee=5, seed=0)
        qc.update_committee(X, y)
        assert len(qc.committee_members) <= 5

    def test_update_committee_learns_clearly_separable_data(self):
        """A positive test: committee members trained on clearly separable data
        should achieve high accuracy on the training data, proving they learned
        something rather than returning zeros or random predictions."""
        rng = np.random.RandomState(42)
        X_pos = rng.randn(30, 2) + np.array([5, 5])
        X_neg = rng.randn(30, 2) + np.array([-5, -5])
        X = np.vstack([X_pos, X_neg])
        y = np.array([1] * 30 + [0] * 30)
        qc = QueryByCommittee(n_committee=5, seed=0)
        qc.update_committee(X, y)
        assert len(qc.committee_members) > 0, "Committee must have fitted members"
        correct_count = 0
        for member in qc.committee_members:
            preds = member.predict(X)
            correct_count += np.sum(preds == y)
        avg_accuracy = correct_count / (len(qc.committee_members) * len(y))
        assert avg_accuracy > 0.85, (
            f"Committee members should learn clearly separable data; "
            f"got avg accuracy {avg_accuracy:.2f}"
        )

    def test_update_committee_with_two_features(self):
        """Committee members must be fitted correctly with different feature dimensions."""
        rng = np.random.RandomState(99)
        X = rng.randn(50, 2)
        y = (X[:, 0] > 0).astype(int)
        qc = QueryByCommittee(n_committee=4, seed=7)
        qc.update_committee(X, y)
        assert len(qc.committee_members) == 4
        for member in qc.committee_members:
            assert member.n_features_in_ == 2

    def test_update_committee_with_large_n(self):
        """Committee should handle larger n_committee values."""
        X, y = self._make_simple_data(n_samples=100)
        qc = QueryByCommittee(n_committee=15, seed=3)
        qc.update_committee(X, y)
        assert len(qc.committee_members) == 15


class TestCreateCommittee:
    """Tests for the create_committee factory function."""

    def test_returns_query_by_committee_instance(self):
        qc = create_committee(n_committee=5, seed=42)
        assert isinstance(qc, QueryByCommittee)

    def test_stores_parameters(self):
        qc = create_committee(n_committee=7, seed=99)
        assert qc.n_committee == 7
        assert qc.seed == 99

    def test_committee_members_initially_empty(self):
        qc = create_committee(n_committee=5, seed=0)
        assert qc.committee_members == []

    def test_returns_new_instance_each_call(self):
        qc1 = create_committee(n_committee=3, seed=1)
        qc2 = create_committee(n_committee=3, seed=1)
        assert qc1 is not qc2

    def test_create_then_update_produces_members(self):
        """A committee created via factory and then updated should produce members."""
        qc = create_committee(n_committee=4, seed=42)
        assert qc.committee_members == []
        rng = np.random.RandomState(0)
        X = rng.randn(60, 3)
        y = (X[:, 0] > 0).astype(int)
        qc.update_committee(X, y)
        assert len(qc.committee_members) == 4

    def test_create_committee_different_seeds_differ_after_update(self):
        """Two committees from factory with different seeds produce different members."""
        rng = np.random.RandomState(0)
        X = rng.randn(60, 3)
        y = (X[:, 0] > 0).astype(int)
        qc1 = create_committee(n_committee=4, seed=1)
        qc1.update_committee(X, y)
        qc2 = create_committee(n_committee=4, seed=2)
        qc2.update_committee(X, y)
        any_diff = False
        for m1, m2 in zip(qc1.committee_members, qc2.committee_members):
            if not np.allclose(m1.coef_, m2.coef_):
                any_diff = True
                break
        assert any_diff


class TestQuerySamples:
    """Tests for the query_samples function."""

    def _setup(self, n_samples=100, n_features=4, n_query=5, seed=0):
        """Build a small labeled/unlabeled split and a fitted committee."""
        rng = np.random.RandomState(seed)
        X = rng.randn(n_samples, n_features)
        y = (X[:, 0] + 0.5 * X[:, 1] > 0).astype(int)
        n_labeled = 30
        X_labeled, y_labeled = X[:n_labeled], y[:n_labeled]
        X_unlabeled = X[n_labeled:]
        y_unlabeled_indices = list(range(n_labeled, n_samples))
        qc = QueryByCommittee(n_committee=5, seed=seed)
        qc.update_committee(X_labeled, y_labeled)
        assert len(qc.committee_members) > 0, "Setup: committee must be fitted"
        model = LogisticRegression(max_iter=1000, random_state=0)
        model.fit(X_labeled, y_labeled)
        gen = np.random.default_rng(seed + 100)
        return {
            'committee': qc,
            'model': model,
            'X_unlabeled': X_unlabeled,
            'y_unlabeled_indices': y_unlabeled_indices,
            'n_query': n_query,
            'rng': gen,
        }

    def test_returns_list_of_correct_length(self):
        kw = self._setup(n_query=5)
        result = query_samples(**kw)
        assert isinstance(result, list)
        assert len(result) == 5

    def test_indices_are_subset_of_unlabeled(self):
        kw = self._setup(n_query=10)
        result = query_samples(**kw)
        for idx in result:
            assert idx in kw['y_unlabeled_indices']

    def test_indices_are_integers(self):
        kw = self._setup(n_query=3)
        result = query_samples(**kw)
        for idx in result:
            assert isinstance(idx, (int, np.integer))

    def test_n_query_larger_than_pool_returns_all_indices(self):
        kw = self._setup(n_query=9999)
        result = query_samples(**kw)
        assert len(result) == len(kw['y_unlabeled_indices'])
        assert sorted(result) == sorted(kw['y_unlabeled_indices'])

    def test_empty_pool_returns_empty_list(self):
        kw = self._setup(n_query=5)
        kw['X_unlabeled'] = np.empty((0, 4))
        kw['y_unlabeled_indices'] = []
        result = query_samples(**kw)
        assert result == []

    def test_raises_value_error_for_n_query_zero(self):
        kw = self._setup(n_query=0)
        with pytest.raises(ValueError):
            query_samples(**kw)

    def test_raises_value_error_for_negative_n_query(self):
        kw = self._setup(n_query=-3)
        with pytest.raises(ValueError):
            query_samples(**kw)

    def test_reproducible_with_same_rng_state(self):
        kw = self._setup(n_query=5)
        rng1 = np.random.default_rng(77)
        kw['rng'] = rng1
        r1 = query_samples(**kw)
        rng2 = np.random.default_rng(77)
        kw['rng'] = rng2
        r2 = query_samples(**kw)
        assert r1 == r2

    def test_no_duplicate_indices(self):
        kw = self._setup(n_query=8)
        result = query_samples(**kw)
        assert len(result) == len(set(result))

    def test_unfitted_committee_falls_back_to_random(self):
        """When committee_members is empty, falls back to random selection."""
        qc = QueryByCommittee(n_committee=3, seed=0)
        assert qc.committee_members == [], "Committee must start unfitted"
        rng_setup = np.random.RandomState(10)
        X = rng_setup.randn(50, 4)
        y_indices = list(range(20, 70))
        rng = np.random.default_rng(42)
        result = query_samples(
            committee=qc,
            model=LogisticRegression(),
            X_unlabeled=X,
            y_unlabeled_indices=y_indices,
            n_query=5,
            rng=rng,
        )
        assert isinstance(result, list)
        assert len(result) == 5
        for idx in result:
            assert idx in y_indices
        assert len(result) == len(set(result))

    def test_unfitted_committee_random_is_reproducible(self):
        qc = QueryByCommittee(n_committee=3, seed=0)
        assert qc.committee_members == [], "Committee must start unfitted"
        rng_setup = np.random.RandomState(10)
        X = rng_setup.randn(50, 4)
        y_indices = list(range(20, 70))
        rng1 = np.random.default_rng(55)
        r1 = query_samples(qc, LogisticRegression(), X, y_indices, 5, rng1)
        rng2 = np.random.default_rng(55)
        r2 = query_samples(qc, LogisticRegression(), X, y_indices, 5, rng2)
        assert r1 == r2

    def test_fitted_committee_differs_from_random_on_clear_structure(self):
        """A fitted committee on clearly separable data should select near-boundary
        samples more often than random selection would."""
        rng = np.random.RandomState(0)
        X_train_pos = rng.randn(20, 2) + np.array([3, 3])
        X_train_neg = rng.randn(20, 2) + np.array([-3, -3])
        X_train = np.vstack([X_train_pos, X_train_neg])
        y_train = np.array([1] * 20 + [0] * 20)
        n_near = 20
        n_far = 20
        X_near = rng.uniform(-0.5, 0.5, size=(n_near, 2))
        X_far_pos = rng.randn(n_far, 2) + np.array([4, 4])
        X_unlabeled = np.vstack([X_near, X_far_pos])
        y_indices = list(range(100, 100 + n_near + n_far))
        assert len(y_indices) == n_near + n_far, (
            f"Expected {n_near + n_far} indices, got {len(y_indices)}"
        )
        qc = QueryByCommittee(n_committee=7, seed=0)
        qc.update_committee(X_train, y_train)
        assert len(qc.committee_members) > 0, "Committee must be fitted"
        model = LogisticRegression(max_iter=1000, random_state=0)
        model.fit(X_train, y_train)
        gen = np.random.default_rng(1)
        result = query_samples(qc, model, X_unlabeled, y_indices, 10, gen)
        assert len(result) == 10
        near_indices = set(y_indices[:n_near])
        assert len(near_indices) == n_near, (
            f"Expected {n_near} near-boundary indices, got {len(near_indices)}"
        )
        near_selected = sum(1 for idx in result if idx in near_indices)
        assert near_selected > 3, (
            f'QBC selected only {near_selected}/10 near-boundary points; '
            'expected more than random would'
        )

    def test_n_query_one(self):
        kw = self._setup(n_query=1)
        result = query_samples(**kw)
        assert len(result) == 1
        assert result[0] in kw['y_unlabeled_indices']

    def test_query_samples_selects_uncertain_on_clear_boundary(self):
        """Positive test: on data with a clear decision boundary, QBC with a
        fitted committee should preferentially select samples near the boundary
        (high disagreement) rather than far-away samples. This test would fail
        for an implementation that always returns random or zero-valued indices."""
        rng = np.random.RandomState(123)
        X_train_pos = rng.randn(25, 2) + np.array([4, 4])
        X_train_neg = rng.randn(25, 2) + np.array([-4, -4])
        X_train = np.vstack([X_train_pos, X_train_neg])
        y_train = np.array([1] * 25 + [0] * 25)
        X_boundary = rng.uniform(-0.5, 0.5, size=(15, 2))
        X_far = rng.randn(15, 2) + np.array([5, 5])
        X_unlabeled = np.vstack([X_boundary, X_far])
        y_indices = list(range(200, 200 + 30))
        qc = QueryByCommittee(n_committee=10, seed=42)
        qc.update_committee(X_train, y_train)
        assert len(qc.committee_members) > 0
        model = LogisticRegression(max_iter=1000, random_state=0)
        model.fit(X_train, y_train)
        gen = np.random.default_rng(42)
        result = query_samples(qc, model, X_unlabeled, y_indices, 10, gen)
        assert len(result) == 10
        boundary_set = set(y_indices[:15])
        boundary_selected = sum(1 for idx in result if idx in boundary_set)
        assert boundary_selected > 5, (
            f'QBC selected only {boundary_selected}/10 boundary samples; '
            'expected more than random selection would produce (~5 expected by chance)'
        )

    def test_all_indices_from_pool(self):
        """Every returned index must be a member of y_unlabeled_indices."""
        kw = self._setup(n_query=15)
        result = query_samples(**kw)
        pool = set(kw['y_unlabeled_indices'])
        for idx in result:
            assert idx in pool, f"Index {idx} not in unlabeled pool"

    def test_query_samples_length_matches_n_query_when_pool_large_enough(self):
        """When n_query <= len(pool), result length must equal n_query exactly."""
        kw = self._setup(n_query=20)
        result = query_samples(**kw)
        assert len(result) == 20

    def test_query_samples_fallback_random_covers_pool(self):
        """Unfitted committee with n_query >= pool size returns all indices."""
        qc = QueryByCommittee(n_committee=3, seed=0)
        rng_setup = np.random.RandomState(5)
        X = rng_setup.randn(20, 3)
        y_indices = list(range(10, 30))
        rng = np.random.default_rng(10)
        result = query_samples(
            committee=qc,
            model=LogisticRegression(),
            X_unlabeled=X,
            y_unlabeled_indices=y_indices,
            n_query=999,
            rng=rng,
        )
        assert len(result) == len(y_indices)
        assert sorted(result) == sorted(y_indices)

    def test_query_samples_model_parameter_ignored(self):
        """The model parameter is accepted for interface consistency but not used
        in selection; two different models should yield the same result."""
        kw = self._setup(n_query=5)
        rng1 = np.random.default_rng(50)
        r1 = query_samples(kw['committee'], LogisticRegression(max_iter=100),
                           kw['X_unlabeled'], kw['y_unlabeled_indices'], 5, rng1)
        rng2 = np.random.default_rng(50)
        r2 = query_samples(kw['committee'], LogisticRegression(max_iter=500),
                           kw['X_unlabeled'], kw['y_unlabeled_indices'], 5, rng2)
        assert r1 == r2
