import math

import numpy as np
import pytest

from straggler import select_participating_clients


def test_full_participation_returns_all_clients_sorted():
    """When fraction >= 1.0, every client is returned in ascending order."""
    n = 20
    result = select_participating_clients(n, 1.0, seed=42)
    assert isinstance(result, list)
    assert result == list(range(n))


def test_full_participation_fraction_above_one():
    """When fraction > 1.0, every client is still returned."""
    n = 10
    result = select_participating_clients(n, 1.5, seed=7)
    assert result == list(range(n))


def test_zero_fraction_returns_empty_list():
    """When fraction == 0.0, the result is an empty list."""
    result = select_participating_clients(10, 0.0, seed=0)
    assert result == []
    assert isinstance(result, list)


def test_negative_fraction_returns_empty_list():
    """When fraction < 0.0, the result is an empty list."""
    result = select_participating_clients(10, -0.5, seed=0)
    assert result == []


def test_determinism_same_seed_same_result():
    """Two calls with identical arguments produce the same list."""
    r1 = select_participating_clients(50, 0.3, seed=123)
    r2 = select_participating_clients(50, 0.3, seed=123)
    assert r1 == r2


def test_different_seed_produces_different_result():
    """Different seeds produce different selections (non-vacuous positive test).

    We try several seed pairs; at least one pair must differ, ensuring the
    function truly uses the seed for randomness rather than returning a
    fixed subset.
    """
    n, frac = 100, 0.5
    results = [select_participating_clients(n, frac, seed=s) for s in range(10)]
    # At least two results must differ among 10 different seeds
    unique = set(tuple(r) for r in results)
    assert len(unique) > 1, "All seeds produced the same selection — randomness may not be working"


def test_result_length_matches_ceil_formula():
    """The number of selected clients equals ceil(n_clients * fraction)."""
    n, frac = 30, 0.4
    result = select_participating_clients(n, frac, seed=5)
    expected_count = math.ceil(n * frac)
    assert len(result) == expected_count


def test_result_elements_are_unique():
    """All indices in the returned list are unique (no duplicates)."""
    result = select_participating_clients(50, 0.6, seed=99)
    assert len(result) == len(set(result))


def test_indices_within_valid_range():
    """Every returned index is an integer in [0, n_clients)."""
    n = 25
    result = select_participating_clients(n, 0.5, seed=11)
    for idx in result:
        assert isinstance(idx, (int, np.integer))
        assert 0 <= idx < n


def test_result_is_sorted_ascending():
    """The returned list is always sorted in ascending order."""
    result = select_participating_clients(40, 0.7, seed=77)
    assert result == sorted(result)


def test_small_fraction_selects_few_clients():
    """With a very small fraction the selection is small and not a fixed pattern.

    Tests n=100, fraction=0.05 -> ceil(5) = 5 clients selected.
    Checks that selection varies with seed (positive test for randomness).
    """
    n, frac = 100, 0.05
    expected_count = math.ceil(n * frac)  # 5
    results = [select_participating_clients(n, frac, seed=s) for s in range(20)]
    for r in results:
        assert len(r) == expected_count
    unique = set(tuple(r) for r in results)
    assert len(unique) > 1, "Selection does not vary with seed"


def test_returns_list_type():
    """The return value is a Python list."""
    result = select_participating_clients(10, 0.5, seed=1)
    assert isinstance(result, list)
