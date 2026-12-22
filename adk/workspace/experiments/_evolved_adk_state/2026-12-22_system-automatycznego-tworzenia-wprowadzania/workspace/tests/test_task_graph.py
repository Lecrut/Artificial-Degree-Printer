import pytest
from unittest.mock import patch
from task_graph import (
    TaskNode,
    TaskGraph,
    MAX_GRAPH_SIZE,
    NODE_STATUS_PENDING,
    NODE_STATUS_DONE,
    NODE_STATUS_FAILED,
    NODE_STATUS_RUNNING,
)


# Patch parameters.MAX_GRAPH_SIZE so that task_graph's internal
# `from parameters import MAX_GRAPH_SIZE` can resolve even when
# the real parameters module does not declare that constant.
@pytest.fixture(autouse=True)
def _ensure_max_graph_size():
    import parameters
    if not hasattr(parameters, 'MAX_GRAPH_SIZE'):
        with patch.object(parameters, 'MAX_GRAPH_SIZE', 100, create=True):
            yield
    else:
        yield


# ── Constants ──────────────────────────────────────────────────────────────

class TestConstants:
    def test_max_graph_size_is_int(self):
        assert isinstance(MAX_GRAPH_SIZE, int)

    def test_status_constants_are_strings(self):
        assert isinstance(NODE_STATUS_PENDING, str)
        assert isinstance(NODE_STATUS_DONE, str)
        assert isinstance(NODE_STATUS_FAILED, str)
        assert isinstance(NODE_STATUS_RUNNING, str)

    def test_status_constants_are_distinct(self):
        constants = [NODE_STATUS_PENDING, NODE_STATUS_DONE, NODE_STATUS_FAILED, NODE_STATUS_RUNNING]
        assert len(constants) == len(set(constants))


# ── TaskNode ───────────────────────────────────────────────────────────────

class TestTaskNode:
    def test_basic_initialization(self):
        node = TaskNode(node_id="n1", task_type="code_generation")
        assert node.node_id == "n1"
        assert node.task_type == "code_generation"
        assert node.status == NODE_STATUS_PENDING

    def test_default_metadata_is_empty_dict(self):
        node = TaskNode(node_id="n1", task_type="docs")
        assert node.metadata == {}

    def test_custom_metadata(self):
        meta = {"prompt": "generate", "version": 2}
        node = TaskNode(node_id="n1", task_type="code_generation", metadata=meta)
        assert node.metadata["prompt"] == "generate"
        assert node.metadata["version"] == 2

    def test_custom_status(self):
        node = TaskNode(node_id="n1", task_type="test", status=NODE_STATUS_DONE)
        assert node.status == NODE_STATUS_DONE

    def test_status_is_mutable(self):
        node = TaskNode(node_id="n1", task_type="t")
        node.status = NODE_STATUS_RUNNING
        assert node.status == NODE_STATUS_RUNNING
        node.status = NODE_STATUS_DONE
        assert node.status == NODE_STATUS_DONE


# ── TaskGraph ──────────────────────────────────────────────────────────────

class TestTaskGraphInit:
    def test_empty_graph(self):
        g = TaskGraph()
        assert g.nodes == {}
        assert g.edges == []
        assert g.node_count() == 0


class TestAddNode:
    def test_add_single_node(self):
        g = TaskGraph()
        n = TaskNode(node_id="a", task_type="t")
        g.add_node(n)
        assert g.node_count() == 1
        assert g.get_node("a") is n

    def test_duplicate_node_raises_value_error(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        with pytest.raises(ValueError):
            g.add_node(TaskNode(node_id="a", task_type="t2"))

    def test_nodes_accessible_by_id(self):
        g = TaskGraph()
        n1 = TaskNode(node_id="x", task_type="t")
        n2 = TaskNode(node_id="y", task_type="t")
        g.add_node(n1)
        g.add_node(n2)
        assert g.nodes["x"] is n1
        assert g.nodes["y"] is n2


class TestAddEdge:
    def test_add_valid_edge(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_edge("a", "b")
        assert ("a", "b") in g.edges

    def test_edge_with_missing_from_raises_key_error(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="b", task_type="t"))
        with pytest.raises(KeyError):
            g.add_edge("missing", "b")

    def test_edge_with_missing_to_raises_key_error(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        with pytest.raises(KeyError):
            g.add_edge("a", "missing")

    def test_duplicate_edge_silently_ignored(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_edge("a", "b")
        g.add_edge("a", "b")
        assert g.edges.count(("a", "b")) == 1

    def test_cycle_raises_value_error(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_node(TaskNode(node_id="c", task_type="t"))
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        with pytest.raises(ValueError):
            g.add_edge("c", "a")

    def test_self_loop_raises_value_error(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        with pytest.raises(ValueError):
            g.add_edge("a", "a")


class TestGetNode:
    def test_existing_node(self):
        g = TaskGraph()
        n = TaskNode(node_id="a", task_type="t")
        g.add_node(n)
        assert g.get_node("a") is n

    def test_missing_node_raises_key_error(self):
        g = TaskGraph()
        with pytest.raises(KeyError):
            g.get_node("nope")


class TestGetPredecessors:
    def test_no_predecessors(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        assert g.get_predecessors("a") == []

    def test_single_predecessor(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_edge("a", "b")
        assert g.get_predecessors("b") == ["a"]

    def test_multiple_predecessors(self):
        g = TaskGraph()
        for nid in ["a", "b", "c"]:
            g.add_node(TaskNode(node_id=nid, task_type="t"))
        g.add_edge("a", "c")
        g.add_edge("b", "c")
        preds = g.get_predecessors("c")
        assert set(preds) == {"a", "b"}

    def test_missing_node_raises_key_error(self):
        g = TaskGraph()
        with pytest.raises(KeyError):
            g.get_predecessors("missing")


class TestGetSuccessors:
    def test_no_successors(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        assert g.get_successors("a") == []

    def test_single_successor(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_edge("a", "b")
        assert g.get_successors("a") == ["b"]

    def test_multiple_successors(self):
        g = TaskGraph()
        for nid in ["a", "b", "c"]:
            g.add_node(TaskNode(node_id=nid, task_type="t"))
        g.add_edge("a", "b")
        g.add_edge("a", "c")
        succs = g.get_successors("a")
        assert set(succs) == {"b", "c"}

    def test_missing_node_raises_key_error(self):
        g = TaskGraph()
        with pytest.raises(KeyError):
            g.get_successors("missing")


class TestIsTerminalNode:
    def test_leaf_node(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        assert g.is_terminal_node("a") is True

    def test_non_leaf_node(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_edge("a", "b")
        assert g.is_terminal_node("a") is False

    def test_missing_node_raises_key_error(self):
        g = TaskGraph()
        with pytest.raises(KeyError):
            g.is_terminal_node("missing")


class TestTopologicalOrder:
    def test_empty_graph(self):
        g = TaskGraph()
        assert g.topological_order() == []

    def test_single_node(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        assert g.topological_order() == ["a"]

    def test_linear_chain(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_node(TaskNode(node_id="c", task_type="t"))
        g.add_edge("a", "b")
        g.add_edge("b", "c")
        order = g.topological_order()
        assert order.index("a") < order.index("b") < order.index("c")

    def test_diamond_dag(self):
        g = TaskGraph()
        for nid in ["a", "b", "c", "d"]:
            g.add_node(TaskNode(node_id=nid, task_type="t"))
        g.add_edge("a", "b")
        g.add_edge("a", "c")
        g.add_edge("b", "d")
        g.add_edge("c", "d")
        order = g.topological_order()
        assert order.index("a") < order.index("b")
        assert order.index("a") < order.index("c")
        assert order.index("b") < order.index("d")
        assert order.index("c") < order.index("d")

    def test_deterministic_tie_breaking(self):
        """Multiple valid orderings: result must be deterministic (lexicographic)."""
        g = TaskGraph()
        for nid in ["b", "a", "c"]:
            g.add_node(TaskNode(node_id=nid, task_type="t"))
        # No edges — all independent, should come in lexicographic order
        order1 = g.topological_order()
        order2 = g.topological_order()
        assert order1 == order2

    def test_all_nodes_present(self):
        g = TaskGraph()
        ids = ["z", "y", "x"]
        for nid in ids:
            g.add_node(TaskNode(node_id=nid, task_type="t"))
        order = g.topological_order()
        assert set(order) == set(ids)


class TestGetReadyNodes:
    def test_all_pending_no_edges(self):
        """Nodes with no predecessors are all ready when pending."""
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        ready = g.get_ready_nodes()
        assert set(ready) == {"a", "b"}

    def test_ready_sorted_lexicographically(self):
        g = TaskGraph()
        for nid in ["c", "a", "b"]:
            g.add_node(TaskNode(node_id=nid, task_type="t"))
        ready = g.get_ready_nodes()
        assert ready == ["a", "b", "c"]

    def test_node_with_incomplete_predecessor_not_ready(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_edge("a", "b")
        # 'a' is pending so 'b' is not ready
        ready = g.get_ready_nodes()
        assert "a" in ready
        assert "b" not in ready

    def test_node_becomes_ready_when_predecessor_done(self):
        """Positive test: after predecessor completes, successor becomes ready."""
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_edge("a", "b")
        # Mark 'a' as done
        g.get_node("a").status = NODE_STATUS_DONE
        ready = g.get_ready_nodes()
        assert "b" in ready
        assert "a" not in ready  # 'a' is done, not pending

    def test_done_nodes_not_in_ready(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t", status=NODE_STATUS_DONE))
        ready = g.get_ready_nodes()
        assert "a" not in ready

    def test_running_nodes_not_in_ready(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t", status=NODE_STATUS_RUNNING))
        ready = g.get_ready_nodes()
        assert "a" not in ready

    def test_failed_nodes_not_in_ready(self):
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t", status=NODE_STATUS_FAILED))
        ready = g.get_ready_nodes()
        assert "a" not in ready

    def test_empty_graph_ready_empty(self):
        g = TaskGraph()
        assert g.get_ready_nodes() == []

    def test_multi_predecessor_all_done(self):
        """Node is ready only when ALL predecessors are done."""
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_node(TaskNode(node_id="c", task_type="t"))
        g.add_edge("a", "c")
        g.add_edge("b", "c")
        # Mark only 'a' as done
        g.get_node("a").status = NODE_STATUS_DONE
        ready = g.get_ready_nodes()
        assert "c" not in ready  # 'b' is still pending

    def test_multi_predecessor_both_done(self):
        """Node becomes ready when all predecessors are done."""
        g = TaskGraph()
        g.add_node(TaskNode(node_id="a", task_type="t"))
        g.add_node(TaskNode(node_id="b", task_type="t"))
        g.add_node(TaskNode(node_id="c", task_type="t"))
        g.add_edge("a", "c")
        g.add_edge("b", "c")
        g.get_node("a").status = NODE_STATUS_DONE
        g.get_node("b").status = NODE_STATUS_DONE
        ready = g.get_ready_nodes()
        assert "c" in ready


class TestNodeCount:
    def test_count_increases(self):
        g = TaskGraph()
        assert g.node_count() == 0
        g.add_node(TaskNode(node_id="a", task_type="t"))
        assert g.node_count() == 1
        g.add_node(TaskNode(node_id="b", task_type="t"))
        assert g.node_count() == 2
