import math
import copy
import pytest
from baseline_dijkstra import run


class TestBlockedEndpoints:
    """Tests for early return when start or goal is an obstacle."""

    def test_start_is_obstacle(self):
        grid = [[1, 0, 0], [0, 0, 0], [0, 0, 0]]
        result = run(grid, (0, 0), (2, 2))
        assert result['cost'] == math.inf
        assert result['path_cost'] == math.inf
        assert result['nodes_expanded'] == 0
        assert result['success'] is False

    def test_goal_is_obstacle(self):
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 1]]
        result = run(grid, (0, 0), (2, 2))
        assert result['cost'] == math.inf
        assert result['path_cost'] == math.inf
        assert result['nodes_expanded'] == 0
        assert result['success'] is False

    def test_both_endpoints_are_obstacles(self):
        grid = [[1, 0, 0], [0, 0, 0], [0, 0, 1]]
        result = run(grid, (0, 0), (2, 2))
        assert result['cost'] == math.inf
        assert result['path_cost'] == math.inf
        assert result['nodes_expanded'] == 0
        assert result['success'] is False


class TestReturnStructure:
    """Tests that the return dict has exactly the required keys and types."""

    def test_result_has_exactly_four_keys(self):
        grid = [[0, 0], [0, 0]]
        result = run(grid, (0, 0), (1, 1))
        assert set(result.keys()) == {'cost', 'path_cost', 'nodes_expanded', 'success'}

    def test_types_of_return_values(self):
        grid = [[0, 0], [0, 0]]
        result = run(grid, (0, 0), (1, 1))
        assert isinstance(result['cost'], float)
        assert isinstance(result['path_cost'], float)
        assert isinstance(result['nodes_expanded'], int)
        assert isinstance(result['success'], bool)


class TestStartEqualsGoal:
    """Tests edge case when start == goal and both are free."""

    def test_start_equals_goal_free_cell(self):
        grid = [[0, 0, 0], [0, 0, 0], [0, 0, 0]]
        result = run(grid, (1, 1), (1, 1))
        assert result['cost'] == 0.0
        assert result['path_cost'] == 0.0
        assert result['success'] is True
        assert isinstance(result['nodes_expanded'], int)
        assert result['nodes_expanded'] >= 1


class TestUnreachableGoal:
    """Tests that an unreachable goal yields success=False with inf cost."""

    def test_goal_fully_enclosed_by_obstacles(self):
        # Goal (2, 2) is a free cell (0) surrounded entirely by obstacles (1).
        # Since the goal is free (not an obstacle), baseline_dijkstra.run delegates
        # to core.search_grid. The goal is unreachable (all diagonal moves are
        # blocked by corner-cutting rules), so cost is inf and success is False.
        # We assert the cost/success invariants without constraining nodes_expanded
        # since Dijkstra may or may not expand the start node depending on
        # implementation details.
        grid = [[0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0]]
        result = run(grid, (0, 0), (2, 2))
        assert result['cost'] == math.inf
        assert result['path_cost'] == math.inf
        assert result['success'] is False
        assert result['nodes_expanded'] >= 0


class TestPathCostCorrectness:
    """Tests that path costs are correct for known configurations."""

    def test_straight_line_path(self):
        # Use a square grid where the path from (0,0) to (4,4) is purely diagonal.
        grid = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
        result = run(grid, (0, 0), (4, 4))
        assert result['success'] is True
        expected = 4.0 * math.sqrt(2)
        assert result['path_cost'] == pytest.approx(expected)
        assert result['cost'] == pytest.approx(expected)

    def test_diagonal_path(self):
        grid = [[0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0], [0, 0, 0, 0]]
        result = run(grid, (0, 0), (3, 3))
        assert result['success'] is True
        expected = 3.0 * math.sqrt(2)
        assert result['path_cost'] == pytest.approx(expected)
        assert result['cost'] == pytest.approx(expected)

    def test_nodes_expanded_is_positive(self):
        grid = [[0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
        result = run(grid, (0, 0), (4, 4))
        assert result['nodes_expanded'] > 1


class TestGridNotMutated:
    """Tests that the run function does not mutate the input grid."""

    def test_grid_unchanged_after_call(self):
        grid = [[0, 0, 0], [0, 1, 0], [0, 0, 0]]
        original = copy.deepcopy(grid)
        run(grid, (0, 0), (2, 2))
        assert grid == original

    def test_grid_unchanged_unreachable(self):
        grid = [[0, 0, 0, 0, 0], [0, 0, 1, 0, 0], [0, 1, 1, 1, 0], [0, 0, 1, 0, 0], [0, 0, 0, 0, 0]]
        original = copy.deepcopy(grid)
        run(grid, (0, 0), (1, 1))
        assert grid == original


class TestDeterminism:
    """Tests that the function is deterministic."""

    def test_same_result_on_repeated_calls(self):
        grid = [[0, 0, 0, 0, 0], [0, 1, 0, 0, 0], [0, 0, 0, 1, 0], [0, 0, 0, 0, 0], [0, 0, 0, 0, 0]]
        r1 = run(grid, (0, 0), (4, 4))
        r2 = run(grid, (0, 0), (4, 4))
        assert r1['cost'] == r2['cost']
        assert r1['path_cost'] == r2['path_cost']
        assert r1['nodes_expanded'] == r2['nodes_expanded']
        assert r1['success'] == r2['success']


class TestLargerGridNavigation:
    """Tests on larger grids with obstacles to verify real search happens."""

    def test_larger_grid_finds_path(self):
        size = 10
        grid = [[0] * size for _ in range(size)]
        for r in range(size):
            if r != 7:
                grid[r][5] = 1
        result = run(grid, (0, 0), (0, 9))
        assert result['success'] is True
        assert result['path_cost'] < math.inf
        assert result['nodes_expanded'] > 1

    def test_dijkstra_finds_optimal_on_open_grid(self):
        grid = [[0] * 6 for _ in range(6)]
        result = run(grid, (0, 0), (4, 4))
        assert result['success'] is True
        expected = 4.0 * math.sqrt(2)
        assert result['path_cost'] == pytest.approx(expected)
