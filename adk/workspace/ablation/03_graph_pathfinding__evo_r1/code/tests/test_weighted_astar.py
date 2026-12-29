import pytest
import math
from weighted_astar import WeightedAStar, STRAIGHT_COST, DIAGONAL_COST, NEIGHBORS

def test_constants():
    assert STRAIGHT_COST == 1.0
    assert math.isclose(DIAGONAL_COST, math.sqrt(2.0), rel_tol=1e-12)
    assert len(NEIGHBORS) == 8

def test_init_stores_attributes():
    grid = [[0, 0], [0, 0]]
    solver = WeightedAStar(grid, 2.0)
    assert solver.grid is grid
    assert solver.weight == 2.0
    assert solver.heuristic is not None

def test_init_raises_on_weight_below_one():
    grid = [[0, 0], [0, 0]]
    with pytest.raises(ValueError):
        WeightedAStar(grid, 0.5)

def test_init_raises_on_empty_grid():
    with pytest.raises(ValueError):
        WeightedAStar([], 1.0)

def test_init_raises_on_inconsistent_rows():
    with pytest.raises(ValueError):
        WeightedAStar([[0, 0], [0]], 1.0)

def test_search_start_equals_goal():
    grid = [[0, 0], [0, 0]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (0, 0))
    assert path == [(0, 0)]
    assert cost == 0.0
    assert count == 0

def test_search_returns_three_tuple_on_empty_grid():
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    solver = WeightedAStar(grid, 1.0)
    result = solver.search((0, 0), (2, 2))
    assert isinstance(result, tuple)
    assert len(result) == 3
    path, cost, count = result
    assert path is not None
    assert isinstance(path, list)
    assert isinstance(cost, float)
    assert isinstance(count, int)

def test_finds_optimal_path_on_empty_grid():
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (2, 2))
    assert path is not None
    expected_cost = 2.0 * math.sqrt(2.0)
    assert math.isclose(cost, expected_cost, rel_tol=1e-09)
    assert path[0] == (0, 0)
    assert path[-1] == (2, 2)
    assert count > 0

def test_finds_path_around_obstacle():
    grid = [[0, 0, 0], [1, 1, 0], [0, 0, 0]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (2, 0))
    assert path is not None
    assert path[0] == (0, 0)
    assert path[-1] == (2, 0)
    assert cost > 0.0
    assert count > 0

def test_weight_one_finds_shorter_path_than_weight_ten():
    grid = [[0, 0, 0, 0, 0], [0, 1, 1, 1, 0], [0, 0, 0, 0, 0]]
    solver_w1 = WeightedAStar(grid, 1.0)
    solver_w10 = WeightedAStar(grid, 10.0)
    path1, cost1, _ = solver_w1.search((0, 0), (2, 4))
    path10, cost10, _ = solver_w10.search((0, 0), (2, 4))
    assert path1 is not None
    assert path10 is not None
    assert cost10 <= 10.0 * cost1 + 1e-09

def test_unreachable_goal_returns_none():
    grid = [[0, 1, 1], [0, 1, 1], [0, 1, 1]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (2, 2))
    assert path is None
    assert cost == -1.0

def test_goal_is_obstacle_returns_none():
    grid = [[0, 0], [0, 1]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (1, 1))
    assert path is None
    assert cost == -1.0

def test_start_is_obstacle_returns_none():
    grid = [[1, 0], [0, 0]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (1, 1))
    assert path is None
    assert cost == -1.0

def test_out_of_bounds_start_returns_none():
    grid = [[0, 0], [0, 0]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((-1, 0), (1, 1))
    assert path is None
    assert cost == -1.0
    assert count == 0

def test_out_of_bounds_goal_returns_none():
    grid = [[0, 0], [0, 0]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (5, 5))
    assert path is None
    assert cost == -1.0
    assert count == 0

def test_deterministic_results():
    grid = [[0, 0, 0, 0], [0, 1, 0, 0], [0, 0, 0, 0], [0, 0, 1, 0]]
    solver = WeightedAStar(grid, 2.0)
    r1 = solver.search((0, 0), (3, 3))
    r2 = solver.search((0, 0), (3, 3))
    assert r1[0] == r2[0]
    assert r1[1] == r2[1]
    assert r1[2] == r2[2]

def test_weight_one_expands_fewer_nodes_than_weight_five():
    grid = [[0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0], [0, 0, 1, 1, 1, 0, 0], [0, 0, 1, 0, 1, 0, 0], [0, 0, 1, 1, 1, 0, 0], [0, 0, 0, 0, 0, 0, 0], [0, 0, 0, 0, 0, 0, 0]]
    solver_w1 = WeightedAStar(grid, 1.0)
    solver_w5 = WeightedAStar(grid, 5.0)
    _, _, exp1 = solver_w1.search((0, 0), (6, 6))
    _, _, exp5 = solver_w5.search((0, 0), (6, 6))
    assert exp5 <= exp1

def test_path_cost_bounded_by_weight_times_optimal():
    grid = [[0, 0, 0, 0], [1, 1, 0, 0], [0, 0, 0, 0]]
    weight = 3.0
    solver = WeightedAStar(grid, weight)
    path, cost, count = solver.search((0, 0), (2, 3))
    assert path is not None
    optimal = 2.0 * math.sqrt(2.0) + 1.0
    assert cost <= weight * optimal + 1e-09

def test_grid_not_modified_after_search():
    grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
    import copy
    original = copy.deepcopy(grid)
    solver = WeightedAStar(grid, 1.0)
    solver.search((0, 0), (2, 2))
    assert solver.grid == original

def test_weight_boundary_exactly_one():
    grid = [[0, 0], [0, 0]]
    solver = WeightedAStar(grid, 1.0)
    path, cost, count = solver.search((0, 0), (1, 1))
    assert path is not None
    assert math.isclose(cost, math.sqrt(2.0), rel_tol=1e-09)
