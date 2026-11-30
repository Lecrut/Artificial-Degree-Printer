import math
import pytest
from octile import octile_distance, weighted_a_star

def test_octile_distance_zero():
    assert octile_distance((0, 0), (0, 0)) == 0.0

def test_octile_distance_horizontal():
    assert octile_distance((0, 0), (3, 0)) == 3.0
    assert octile_distance((3, 0), (0, 0)) == 3.0

def test_octile_distance_vertical():
    assert octile_distance((0, 0), (0, 5)) == 5.0
    assert octile_distance((0, 5), (0, 0)) == 5.0

def test_octile_distance_diagonal():
    assert octile_distance((0, 0), (4, 4)) == 4 * math.sqrt(2)
    assert octile_distance((4, 4), (0, 0)) == 4 * math.sqrt(2)

def test_octile_distance_mixed():
    expected = 2 * math.sqrt(2) + 3
    assert octile_distance((0, 0), (2, 5)) == expected
    assert octile_distance((2, 5), (0, 0)) == expected

def test_weighted_a_star_empty_grid():
    grid = []
    cost, nodes = weighted_a_star(grid, (0, 0), (0, 0), 1.0)
    assert math.isinf(cost)

def test_weighted_a_star_start_eq_goal():
    grid = [[0, 0], [0, 0]]
    cost, nodes = weighted_a_star(grid, (0, 0), (0, 0), 1.0)
    assert cost == 0.0
    assert nodes == 1

def test_weighted_a_star_small_grid():
    grid = [[0, 0], [0, 0]]
    cost, nodes = weighted_a_star(grid, (0, 0), (1, 1), 1.0)
    assert cost == math.sqrt(2)
    assert nodes == 2

def test_weighted_a_star_no_path():
    grid = [[0, 1], [0, 1]]
    cost, nodes = weighted_a_star(grid, (0, 0), (0, 1), 1.0)
    assert math.isinf(cost)
    assert nodes == 0

def test_weighted_a_star_weight_1_vs_0():
    grid = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
    cost1, nodes1 = weighted_a_star(grid, (0, 0), (3, 3), 1.0)
    cost0, nodes0 = weighted_a_star(grid, (0, 0), (3, 3), 0.0)
    assert cost1 == cost0
    assert cost1 == 3 * math.sqrt(2)
    assert nodes1 < nodes0

def test_weighted_a_star_high_weight():
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    cost, nodes = weighted_a_star(grid, (0, 0), (2, 2), 10.0)
    assert cost == 2 * math.sqrt(2)
    assert nodes == 3
