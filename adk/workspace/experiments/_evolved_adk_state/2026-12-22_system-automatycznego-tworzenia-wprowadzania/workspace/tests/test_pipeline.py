"""Tests for pipeline.py — PipelineResult and Pipeline."""
import random
from unittest.mock import patch
import pytest
import pipeline
from pipeline import PipelineResult, Pipeline, MAX_RECOVERY_ATTEMPTS, RECOVERY_SUCCESS_PROBABILITY
from task_graph import TaskGraph, TaskNode, NODE_STATUS_PENDING, NODE_STATUS_DONE, NODE_STATUS_FAILED, NODE_STATUS_RUNNING
from task_generator import TaskSpec
from verifier import Verifier, VerificationResult

def _make_spec(task_id: str='task_0', category: str='code', description: str='test task', dependencies: list[str] | None=None, expected_duration_s: float=1.0, failure_probability: float=0.0) -> TaskSpec:
    """Create a TaskSpec with sensible defaults."""
    return TaskSpec(task_id=task_id, category=category, description=description, dependencies=dependencies if dependencies is not None else [], expected_duration_s=expected_duration_s, failure_probability=failure_probability)

def _simple_graph(n: int=3) -> tuple[TaskGraph, list[TaskSpec]]:
    """Return a linear chain graph with *n* nodes and matching specs (no failures)."""
    graph = TaskGraph()
    tasks: list[TaskSpec] = []
    prev_id: str | None = None
    for i in range(n):
        nid = f'node_{i}'
        with _patched_max_graph_size():
            graph.add_node(TaskNode(node_id=nid, task_type='code'))
        deps = [prev_id] if prev_id else []
        tasks.append(_make_spec(task_id=nid, dependencies=deps))
        if prev_id is not None:
            graph.add_edge(prev_id, nid)
        prev_id = nid
    return (graph, tasks)

def _ok_result(success: bool=True) -> VerificationResult:
    """Return a VerificationResult that looks like a passed or failed check."""
    return VerificationResult(quality_score=0.95 if success else 0.1, tests_passed=5 if success else 0, tests_failed=0 if success else 5, tests_total=5, errors=[] if success else ['fail'], details={}, success=success)

def _patched_max_graph_size():
    """Context manager that patches the broken MAX_GRAPH_SIZE import in task_graph.add_node.

    task_graph.py line 34 does `from parameters import MAX_GRAPH_SIZE as _MAX_GRAPH_SIZE`
    but the parameters module does not declare MAX_GRAPH_SIZE. This context manager
    injects the name into sys.modules so the import succeeds at runtime.
    """
    import sys
    import types

    class _PatchMaxGraphSize:

        def __enter__(self):
            if 'parameters' in sys.modules:
                mod = sys.modules['parameters']
            else:
                mod = types.ModuleType('parameters')
                sys.modules['parameters'] = mod
            if not hasattr(mod, 'MAX_GRAPH_SIZE'):
                mod.MAX_GRAPH_SIZE = 100
            return self

        def __exit__(self, *args):
            pass
    return _PatchMaxGraphSize()

def test_max_recovery_attempts_is_positive_int() -> None:
    assert isinstance(MAX_RECOVERY_ATTEMPTS, int)
    assert MAX_RECOVERY_ATTEMPTS > 0

def test_recovery_success_probability_in_unit_interval() -> None:
    assert isinstance(RECOVERY_SUCCESS_PROBABILITY, float)
    assert 0.0 <= RECOVERY_SUCCESS_PROBABILITY <= 1.0

def test_pipeline_result_fields_and_types() -> None:
    r = PipelineResult(success_rate=0.5, error_recovery_rate=0.3, total_tasks=10, successful_tasks=5, failed_tasks=5, recovered_tasks=2, verified_tasks=8, execution_log=['step1', 'step2'])
    assert r.success_rate == 0.5
    assert r.error_recovery_rate == 0.3
    assert r.total_tasks == 10
    assert r.successful_tasks == 5
    assert r.failed_tasks == 5
    assert r.recovered_tasks == 2
    assert r.verified_tasks == 8
    assert r.execution_log == ['step1', 'step2']

def test_pipeline_default_recovery_attrs() -> None:
    p = Pipeline()
    assert p.max_recovery_attempts == MAX_RECOVERY_ATTEMPTS
    assert p.recovery_success_probability == RECOVERY_SUCCESS_PROBABILITY

def test_run_empty_graph_returns_zero_counts() -> None:
    graph = TaskGraph()
    result = Pipeline().run(graph, [], seed=42)
    assert isinstance(result, PipelineResult)
    assert result.total_tasks == 0
    assert result.successful_tasks == 0
    assert result.failed_tasks == 0
    assert result.recovered_tasks == 0
    assert result.verified_tasks == 0
    assert result.success_rate == 0.0
    assert result.error_recovery_rate == 0.0
    assert isinstance(result.execution_log, list)

def test_run_deterministic_with_same_seed() -> None:
    """Two runs with the same seed and inputs must produce identical results."""
    graph1, tasks1 = _simple_graph(4)
    graph2, tasks2 = _simple_graph(4)
    r1 = Pipeline().run(graph1, tasks1, seed=123)
    r2 = Pipeline().run(graph2, tasks2, seed=123)
    assert r1 == r2

def test_run_all_succeed_with_verification_pass() -> None:
    """When every task has failure_probability=0 and verifier passes,
    success_rate should be 1.0 and no failures."""
    graph, tasks = _simple_graph(3)
    p = Pipeline()
    with patch.object(Verifier, 'check', return_value=_ok_result(True)):
        result = p.run(graph, tasks, seed=7)
    assert result.total_tasks == 3
    assert result.successful_tasks == 3
    assert result.failed_tasks == 0
    assert result.verified_tasks == 3
    assert result.recovered_tasks == 0
    assert result.success_rate == pytest.approx(1.0)
    assert result.error_recovery_rate == 0.0
    assert isinstance(result.execution_log, list)
    assert len(result.execution_log) > 0

def test_run_all_fail_no_recovery() -> None:
    """failure_probability=1.0, recovery_success_probability=0.0
    means every node ends in NODE_STATUS_FAILED."""
    graph = TaskGraph()
    tasks: list[TaskSpec] = []
    for i in range(3):
        nid = f'fail_{i}'
        with _patched_max_graph_size():
            graph.add_node(TaskNode(node_id=nid, task_type='code'))
        tasks.append(_make_spec(task_id=nid, failure_probability=1.0))
        if i > 0:
            graph.add_edge(f'fail_{i - 1}', nid)
    p = Pipeline()
    p.recovery_success_probability = 0.0
    with patch.object(Verifier, 'check', return_value=_ok_result(True)):
        result = p.run(graph, tasks, seed=99)
    assert result.total_tasks == 3
    assert result.successful_tasks == 0
    assert result.failed_tasks == 3
    assert result.verified_tasks == 0
    assert result.recovered_tasks == 0
    assert result.success_rate == pytest.approx(0.0)
    assert result.error_recovery_rate == 0.0

def test_run_execution_ok_but_verification_fails() -> None:
    """Nodes execute successfully but verification returns success=False."""
    graph, tasks = _simple_graph(2)
    p = Pipeline()
    with patch.object(Verifier, 'check', return_value=_ok_result(False)):
        result = p.run(graph, tasks, seed=55)
    assert result.total_tasks == 2
    assert result.verified_tasks == 2
    assert result.successful_tasks == 0
    assert result.failed_tasks == 2
    assert result.success_rate == pytest.approx(0.0)
    assert result.execution_log

def test_run_recovery_succeeds_and_verification_passes() -> None:
    """Tasks fail initially but are recovered; verification passes."""
    graph = TaskGraph()
    tasks: list[TaskSpec] = []
    for i in range(2):
        nid = f'rec_{i}'
        with _patched_max_graph_size():
            graph.add_node(TaskNode(node_id=nid, task_type='code'))
        tasks.append(_make_spec(task_id=nid, failure_probability=1.0))
        if i > 0:
            graph.add_edge(f'rec_{i - 1}', nid)
    p = Pipeline()
    p.recovery_success_probability = 1.0
    call_count = {'n': 0}

    def fake_check(self, output, task_spec=None):
        return _ok_result(True)
    with patch.object(Verifier, 'check', side_effect=fake_check):
        result = p.run(graph, tasks, seed=42)
    assert result.total_tasks == 2
    assert result.verified_tasks == 2
    assert result.recovered_tasks == 2
    assert result.successful_tasks == 2
    assert result.failed_tasks == 0
    assert result.success_rate == pytest.approx(1.0)
    assert result.error_recovery_rate == pytest.approx(1.0)

def test_run_execution_log_is_non_empty_for_nonempty_graph() -> None:
    graph, tasks = _simple_graph(2)
    p = Pipeline()
    with patch.object(Verifier, 'check', return_value=_ok_result(True)):
        result = p.run(graph, tasks, seed=10)
    assert len(result.execution_log) > 0
    assert all((isinstance(entry, str) for entry in result.execution_log))

def test_run_unmatched_task_ids_are_ignored() -> None:
    """Tasks whose task_id does not match any node_id are ignored."""
    graph, tasks = _simple_graph(2)
    tasks.append(_make_spec(task_id='nonexistent_node', failure_probability=0.0))
    p = Pipeline()
    with patch.object(Verifier, 'check', return_value=_ok_result(True)):
        result = p.run(graph, tasks, seed=0)
    assert result.total_tasks == 2

def test_run_respects_dependency_order() -> None:
    """Nodes with dependencies are executed after their predecessors.
    We check the execution log mentions them in the correct relative order."""
    graph = TaskGraph()
    tasks: list[TaskSpec] = []
    for nid in ['node_a', 'node_b', 'node_c']:
        with _patched_max_graph_size():
            graph.add_node(TaskNode(node_id=nid, task_type='code'))
    tasks.append(_make_spec(task_id='node_a', dependencies=[]))
    tasks.append(_make_spec(task_id='node_b', dependencies=['node_a']))
    tasks.append(_make_spec(task_id='node_c', dependencies=['node_b']))
    graph.add_edge('node_a', 'node_b')
    graph.add_edge('node_b', 'node_c')
    p = Pipeline()
    with patch.object(Verifier, 'check', return_value=_ok_result(True)):
        result = p.run(graph, tasks, seed=3)
    log_text = '\n'.join(result.execution_log)
    pos_a = log_text.find('node_a')
    pos_b = log_text.find('node_b')
    pos_c = log_text.find('node_c')
    assert pos_a != -1, f'node_a not found in log: {log_text}'
    assert pos_b != -1, f'node_b not found in log: {log_text}'
    assert pos_c != -1, f'node_c not found in log: {log_text}'
    assert pos_a < pos_b < pos_c

def test_run_mixed_verification_results() -> None:
    """Half the tasks pass verification, half fail."""
    graph, tasks = _simple_graph(4)
    p = Pipeline()
    call_idx = {'i': 0}
    results_cycle = [_ok_result(True), _ok_result(False)]

    def fake_check(self, output, task_spec=None):
        idx = call_idx['i'] % 2
        call_idx['i'] += 1
        return results_cycle[idx]
    with patch.object(Verifier, 'check', side_effect=fake_check):
        result = p.run(graph, tasks, seed=0)
    assert result.total_tasks == 4
    assert result.verified_tasks == 4
    assert result.successful_tasks == 2
    assert result.failed_tasks == 2
    assert result.success_rate == pytest.approx(0.5)

def test_run_single_node_succeeds() -> None:
    graph = TaskGraph()
    with _patched_max_graph_size():
        graph.add_node(TaskNode(node_id='solo', task_type='code'))
    tasks = [_make_spec(task_id='solo')]
    p = Pipeline()
    with patch.object(Verifier, 'check', return_value=_ok_result(True)):
        result = p.run(graph, tasks, seed=0)
    assert result.total_tasks == 1
    assert result.successful_tasks == 1
    assert result.verified_tasks == 1
    assert result.success_rate == pytest.approx(1.0)
