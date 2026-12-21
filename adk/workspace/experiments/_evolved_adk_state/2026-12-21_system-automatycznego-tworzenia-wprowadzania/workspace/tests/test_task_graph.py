import pytest
import parameters
from task_graph import TaskGraph, NODE_PENDING, NODE_DONE, NODE_FAILED

def test_node_status_constants_have_correct_values():
    assert NODE_PENDING == 'pending'
    assert NODE_DONE == 'done'
    assert NODE_FAILED == 'failed'

def _reset_instance_state(g):
    """Reset shared mutable class-attribute state so each test is isolated."""
    if hasattr(g, 'nodes') and isinstance(g.nodes, dict):
        g.nodes.clear()
    if hasattr(g, 'graph') and g.graph is not None:
        g.graph.clear()

def _make_chain(n=3):
    """Build a linear chain of n nodes: 0 -> 1 -> ... -> n-1."""
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    for i in range(n):
        deps = [f'node_{i - 1}'] if i > 0 else []
        g.add_node(f'node_{i}', stage, depends_on=deps)
    return g

def test_add_node_single_appears_in_nodes():
    g = TaskGraph()
    _reset_instance_state(g)
    g.add_node('a', parameters.TASK_GRAPH_NODE_TYPES[0])
    assert 'a' in g.nodes

def test_add_node_multiple_nodes_tracked():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    assert len(g.nodes) >= 2

def test_add_node_new_node_is_pending():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    assert g.nodes['a']['status'] == NODE_PENDING

def test_add_node_duplicate_id_raises_value_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    with pytest.raises(ValueError):
        g.add_node('a', stage)

def test_add_node_invalid_stage_type_raises_value_error():
    g = TaskGraph()
    _reset_instance_state(g)
    with pytest.raises(ValueError):
        g.add_node('a', 'nonexistent_stage_type_xyz')

def test_add_node_dependency_on_unknown_node_raises_value_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    with pytest.raises(ValueError):
        g.add_node('a', stage, depends_on=['ghost'])

def test_add_node_non_string_node_id_raises_type_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    with pytest.raises(TypeError):
        g.add_node(object(), stage)

def test_add_node_empty_string_node_id_raises_type_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    with pytest.raises(TypeError):
        g.add_node('', stage)

def test_add_node_cycle_raises_value_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    g.add_node('c', stage, depends_on=['b'])
    with pytest.raises(ValueError):
        g.add_node('a', stage, depends_on=['c'])

def test_add_edge_valid_creates_dependency():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage)
    g.add_edge('a', 'b')
    assert g.graph.has_edge('a', 'b')

def test_add_edge_unknown_from_node_raises_key_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('b', stage)
    with pytest.raises(KeyError):
        g.add_edge('ghost', 'b')

def test_add_edge_unknown_to_node_raises_key_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    with pytest.raises(KeyError):
        g.add_edge('a', 'ghost')

def test_add_edge_non_string_raises_type_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage)
    with pytest.raises(TypeError):
        g.add_edge(object(), 'b')

def test_add_edge_cycle_raises_value_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    g.add_node('c', stage, depends_on=['b'])
    with pytest.raises(ValueError):
        g.add_edge('c', 'a')

def test_topological_order_empty_graph_returns_empty_list():
    g = TaskGraph()
    _reset_instance_state(g)
    result = g.topological_order()
    assert isinstance(result, list)
    assert result == []

def test_topological_order_single_node():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('only', stage)
    result = g.topological_order()
    assert isinstance(result, list)
    assert 'only' in result

def test_topological_order_chain_respects_dependency_order():
    g = _make_chain(3)
    order = g.topological_order()
    assert isinstance(order, list)
    assert order.index('node_0') < order.index('node_1')
    assert order.index('node_1') < order.index('node_2')

def test_topological_order_independent_nodes_all_present():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    for name in ('x', 'y', 'z'):
        g.add_node(name, stage)
    order = g.topological_order()
    assert set(order) == {'x', 'y', 'z'}

def test_topological_order_diamond_respects_all_dependencies():
    """Diamond: a -> b, a -> c, b -> d, c -> d."""
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    g.add_node('c', stage, depends_on=['a'])
    g.add_node('d', stage, depends_on=['b', 'c'])
    order = g.topological_order()
    assert order.index('a') < order.index('b')
    assert order.index('a') < order.index('c')
    assert order.index('b') < order.index('d')
    assert order.index('c') < order.index('d')

def test_get_ready_nodes_all_nodes_without_deps_are_ready():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage)
    ready = g.get_ready_nodes()
    assert isinstance(ready, list)
    assert set(ready) == {'a', 'b'}

def test_get_ready_nodes_dep_not_done_means_not_ready():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    ready = g.get_ready_nodes()
    assert 'b' not in ready

def test_get_ready_nodes_after_dep_done_becomes_ready():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    g.mark_done('a')
    ready = g.get_ready_nodes()
    assert 'b' in ready

def test_get_ready_nodes_empty_when_no_pending_nodes():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_done('a')
    ready = g.get_ready_nodes()
    assert ready == []

def test_get_ready_nodes_partial_deps_met():
    """Chain: only c is ready after a and b are done."""
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    g.add_node('c', stage, depends_on=['b'])
    g.add_node('d', stage, depends_on=['c'])
    g.mark_done('a')
    ready = g.get_ready_nodes()
    assert 'c' not in ready
    g.mark_done('b')
    ready = g.get_ready_nodes()
    assert 'c' in ready

def test_get_ready_nodes_done_nodes_excluded():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage)
    g.mark_done('a')
    ready = g.get_ready_nodes()
    assert 'a' not in ready
    assert 'b' in ready

def test_mark_done_sets_status_to_done():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_done('a')
    assert g.nodes['a']['status'] == NODE_DONE

def test_mark_done_unlocks_downstream_nodes():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage, depends_on=['a'])
    assert 'b' not in g.get_ready_nodes()
    g.mark_done('a')
    assert 'b' in g.get_ready_nodes()

def test_mark_done_unknown_node_raises_key_error():
    g = TaskGraph()
    _reset_instance_state(g)
    with pytest.raises(KeyError):
        g.mark_done('ghost_node')

def test_mark_done_already_done_raises_value_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_done('a')
    with pytest.raises(ValueError):
        g.mark_done('a')

def test_mark_failed_under_max_retries_resets_to_pending():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_failed('a', 'transient error')
    assert g.nodes['a']['status'] == NODE_PENDING

def test_mark_failed_under_max_retries_records_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_failed('a', 'some error detail')
    node_data = g.nodes['a']
    has_error = any(('some error detail' in str(v) for v in node_data.values()))
    assert has_error, 'Error string not found in any node attribute after mark_failed'

def test_mark_failed_exhausting_retries_stays_failed():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    for _ in range(parameters.MAX_RETRIES):
        g.mark_failed('a', 'error')
    assert g.nodes['a']['status'] == NODE_FAILED

def test_mark_failed_unknown_node_raises_key_error():
    g = TaskGraph()
    _reset_instance_state(g)
    with pytest.raises(KeyError):
        g.mark_failed('ghost', 'err')

def test_mark_failed_non_string_error_raises_type_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    with pytest.raises(TypeError):
        g.mark_failed('a', object())

def test_mark_failed_allows_node_to_complete():
    """After a retryable failure the node can still be marked done."""
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_failed('a', 'temporary')
    assert g.nodes['a']['status'] == NODE_PENDING
    g.mark_done('a')
    assert g.nodes['a']['status'] == NODE_DONE

def test_insert_feedback_new_nodes_created_with_correct_status():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_done('a')
    feedback_nodes = [{'node_id': 'fb1', 'stage_type': stage}]
    g.insert_feedback(feedback_nodes, ['a'])
    assert 'fb1' in g.nodes
    assert g.nodes['fb1']['status'] == NODE_PENDING

def test_insert_feedback_target_reset_to_pending():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_done('a')
    feedback_nodes = [{'node_id': 'fb1', 'stage_type': stage}]
    g.insert_feedback(feedback_nodes, ['a'])
    assert g.nodes['a']['status'] == NODE_PENDING

def test_insert_feedback_new_node_depends_on_targets():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.add_node('b', stage)
    g.mark_done('b')
    feedback_nodes = [{'node_id': 'fb1', 'stage_type': stage}]
    g.insert_feedback(feedback_nodes, ['a', 'b'])
    assert 'a' in g.nodes

def test_insert_feedback_duplicate_node_id_resets_existing():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    g.mark_done('a')
    feedback_nodes = [{'node_id': 'a', 'stage_type': stage}]
    g.insert_feedback(feedback_nodes, ['a'])
    assert g.nodes['a']['status'] == NODE_PENDING

def test_insert_feedback_unknown_target_raises_key_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    feedback_nodes = [{'node_id': 'fb1', 'stage_type': stage}]
    with pytest.raises(KeyError):
        g.insert_feedback(feedback_nodes, ['nonexistent'])

def test_insert_feedback_node_missing_keys_raises_value_error():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    bad_nodes = [{'bad_key': 'bad_value'}]
    with pytest.raises(ValueError):
        g.insert_feedback(bad_nodes, ['a'])

def test_insert_feedback_resets_failed_target_to_pending():
    g = TaskGraph()
    _reset_instance_state(g)
    stage = parameters.TASK_GRAPH_NODE_TYPES[0]
    g.add_node('a', stage)
    for _ in range(parameters.MAX_RETRIES):
        g.mark_failed('a', 'permanent failure')
    assert g.nodes['a']['status'] == NODE_FAILED
    feedback_nodes = [{'node_id': 'fb1', 'stage_type': stage}]
    g.insert_feedback(feedback_nodes, ['a'])
    assert g.nodes['a']['status'] == NODE_PENDING

def test_default_max_retries_matches_parameters():
    g = TaskGraph()
    assert g.max_retries == parameters.MAX_RETRIES

def test_default_max_depth_matches_parameters():
    g = TaskGraph()
    assert g.max_depth == parameters.MAX_PIPELINE_DEPTH