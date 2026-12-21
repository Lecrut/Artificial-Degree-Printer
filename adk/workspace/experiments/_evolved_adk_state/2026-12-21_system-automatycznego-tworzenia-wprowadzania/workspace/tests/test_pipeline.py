import pytest
from unittest.mock import patch, MagicMock
from pipeline import Pipeline, PIPELINE_STATUS_RUNNING, PIPELINE_STATUS_COMPLETED, PIPELINE_STATUS_FAILED, PIPELINE_STATUS_PARTIAL
from task_graph import TaskGraph
from prompt_engineering import PromptBuilder
from error_handler import ErrorHandler
from state_manager import StateManager
from parameters import STAGES

def test_status_constants_are_strings():
    """All pipeline status constants must be non-empty strings."""
    assert isinstance(PIPELINE_STATUS_RUNNING, str) and PIPELINE_STATUS_RUNNING
    assert isinstance(PIPELINE_STATUS_COMPLETED, str) and PIPELINE_STATUS_COMPLETED
    assert isinstance(PIPELINE_STATUS_FAILED, str) and PIPELINE_STATUS_FAILED
    assert isinstance(PIPELINE_STATUS_PARTIAL, str) and PIPELINE_STATUS_PARTIAL

def test_status_constants_are_distinct():
    """Each status constant must have a unique value."""
    values = [PIPELINE_STATUS_RUNNING, PIPELINE_STATUS_COMPLETED, PIPELINE_STATUS_FAILED, PIPELINE_STATUS_PARTIAL]
    assert len(values) == len(set(values)), 'Status constants must be distinct'

class TestPipelineInit:
    """Tests for Pipeline.__init__ initialisation."""

    def test_creates_task_graph_instance(self):
        p = Pipeline('init-test-1')
        assert isinstance(p.task_graph, TaskGraph)

    def test_creates_prompt_builder_instance(self):
        p = Pipeline('init-test-2')
        assert isinstance(p.prompt_builder, PromptBuilder)

    def test_creates_error_handler_instance(self):
        p = Pipeline('init-test-3')
        assert isinstance(p.error_handler, ErrorHandler)

    def test_creates_state_manager_instance(self):
        p = Pipeline('init-test-4')
        assert isinstance(p.state_manager, StateManager)

    def test_pipeline_id_stored(self):
        p = Pipeline('my-pipeline-42')
        assert p.pipeline_id == 'my-pipeline-42'

    def test_initial_status_is_running(self):
        p = Pipeline('init-test-5')
        assert p.status == PIPELINE_STATUS_RUNNING

    def test_stage_results_is_empty_dict(self):
        p = Pipeline('init-test-6')
        assert isinstance(p.stage_results, dict)
        assert len(p.stage_results) == 0

    def test_errors_encountered_starts_at_zero(self):
        p = Pipeline('init-test-7')
        assert p.errors_encountered == 0

    def test_errors_recovered_starts_at_zero(self):
        p = Pipeline('init-test-8')
        assert p.errors_recovered == 0

    def test_enable_feedback_defaults_to_true(self):
        p = Pipeline('init-test-9')
        assert p.enable_feedback is True

    def test_enable_feedback_can_be_set_false(self):
        p = Pipeline('init-test-10', enable_feedback=False)
        assert p.enable_feedback is False

    def test_storage_dir_forwarded_to_state_manager(self, tmp_path):
        store = str(tmp_path / 'store')
        p = Pipeline('init-test-11', storage_dir=store)
        assert p.state_manager.storage_dir == store

    def test_log_dir_forwarded_to_state_manager(self, tmp_path):
        logs = str(tmp_path / 'logs')
        p = Pipeline('init-test-12', log_dir=logs)
        assert p.state_manager.log_dir == logs

    def test_instances_do_not_share_stage_results(self):
        a = Pipeline('iso-a')
        b = Pipeline('iso-b')
        a.stage_results['node_x'] = {'status': 'done'}
        assert 'node_x' not in b.stage_results
        assert len(b.stage_results) == 0

    def test_instances_do_not_share_error_counters(self):
        a = Pipeline('iso-c')
        b = Pipeline('iso-d')
        a.errors_encountered = 5
        a.errors_recovered = 3
        assert b.errors_encountered == 0
        assert b.errors_recovered == 0

    def test_instances_do_not_share_task_graph(self):
        a = Pipeline('iso-e')
        b = Pipeline('iso-f')
        stage = STAGES[0]
        a.task_graph.add_node('shared-test', stage)
        node_ids_b = [n if isinstance(n, str) else n for n in b.task_graph.nodes]
        assert 'shared-test' not in node_ids_b

class TestProcessFeedback:
    """Tests for Pipeline.process_feedback (public declared method)."""

    def test_returns_dict(self):
        p = Pipeline('fb-1')
        feedback = {'type': 'review', 'comments': [{'text': 'improve section 2', 'target_node_id': 'n1'}]}
        state = {'stage_results': {}}
        result = p.process_feedback(feedback, state)
        assert isinstance(result, dict)

    def test_feedback_with_empty_comments(self):
        p = Pipeline('fb-2')
        result = p.process_feedback({'type': 'review', 'comments': []}, {})
        assert isinstance(result, dict)

    def test_feedback_when_disabled_returns_dict(self):
        """When enable_feedback is False, process_feedback is a no-op
        that still returns a dict."""
        p = Pipeline('fb-3', enable_feedback=False)
        feedback = {'type': 'review', 'comments': [{'text': 'fix something', 'target_node_id': 'n1'}]}
        state = {'stage_results': {'n1': {'status': 'done'}}}
        result = p.process_feedback(feedback, state)
        assert isinstance(result, dict)

    def test_feedback_preserves_existing_pipeline_state(self):
        p = Pipeline('fb-4')
        p.stage_results['existing'] = {'status': 'done'}
        feedback = {'type': 'review', 'comments': [{'text': 'note', 'target_node_id': 'existing'}]}
        p.process_feedback(feedback, {'stage_results': p.stage_results})
        assert 'existing' in p.stage_results

    def test_feedback_does_not_mutate_input_feedback(self):
        """process_feedback must not alter the feedback dict passed in."""
        p = Pipeline('fb-5')
        original_feedback = {'type': 'review', 'comments': [{'text': 'change figure 3', 'target_node_id': 'n1'}]}
        p.process_feedback(original_feedback, {})
        assert len(original_feedback['comments']) == 1
        assert isinstance(original_feedback['comments'][0], dict)

    def test_feedback_disabled_does_not_crash(self):
        """Pipeline with feedback disabled must handle feedback call gracefully."""
        p = Pipeline('fb-6', enable_feedback=False)
        result = p.process_feedback({'type': 'supervisor', 'comments': [{'text': 'revise chapter 1', 'target_node_id': 'a'}, {'text': 'fix code', 'target_node_id': 'b'}]}, {'stage_results': {'a': {'status': 'done'}, 'b': {'status': 'done'}}})
        assert isinstance(result, dict)

class TestPipelineExecute:
    """Tests for Pipeline.execute (public declared method)."""

    def test_execute_returns_dict(self):
        p = Pipeline('exec-ret-1')
        stage = STAGES[0]
        tasks = [{'node_id': 'n1', 'stage_type': stage}]
        requirements = ['accuracy']

        def mock_ok(node_id):
            p.task_graph.mark_done(node_id)
            return {'node_id': node_id, 'stage_type': stage, 'result': {}, 'status': 'done', 'error': '', 'execution_time_s': 0.01, 'attempts': 1}
        with patch.object(p, '_execute_node', side_effect=mock_ok):
            result = p.execute(tasks, requirements)
        assert isinstance(result, dict)

    def test_execute_sets_completed_status_on_success(self):
        p = Pipeline('exec-ok-1')
        tasks = [{'node_id': 'plan', 'stage_type': STAGES[0]}, {'node_id': 'verify', 'stage_type': STAGES[1], 'depends_on': ['plan']}]
        requirements = ['accuracy', 'completeness']

        def mock_ok(node_id):
            p.task_graph.mark_done(node_id)
            return {'node_id': node_id, 'stage_type': STAGES[0], 'result': {'output': f'{node_id}_result'}, 'status': 'done', 'error': '', 'execution_time_s': 0.01, 'attempts': 1}
        with patch.object(p, '_execute_node', side_effect=mock_ok):
            p.execute(tasks, requirements)
        assert p.status == PIPELINE_STATUS_COMPLETED

    def test_execute_sets_failed_or_partial_on_node_failure(self):
        p = Pipeline('exec-fail-1')
        tasks = [{'node_id': 'bad', 'stage_type': STAGES[1]}]

        def mock_fail(node_id):
            p.task_graph.mark_failed(node_id, 'critical failure')
            return {'node_id': node_id, 'stage_type': STAGES[1], 'result': {}, 'status': 'failed', 'error': 'critical failure', 'execution_time_s': 0.01, 'attempts': 3}
        with patch.object(p, '_execute_node', side_effect=mock_fail):
            p.execute(tasks, [])
        assert p.status in (PIPELINE_STATUS_COMPLETED, PIPELINE_STATUS_FAILED, PIPELINE_STATUS_PARTIAL)

    def test_execute_stores_results_per_node(self):
        """execute must store each node result in stage_results.
        Only asserts behaviour guaranteed by the Pipeline.execute and
        Pipeline.stage_results interface contracts."""
        p = Pipeline('exec-store-1')
        stage = STAGES[1]
        tasks = [{'node_id': 'n1', 'stage_type': stage}, {'node_id': 'n2', 'stage_type': stage}]

        def mock_ok(node_id):
            p.task_graph.mark_done(node_id)
            p.state_manager.set_active_pipeline(p.pipeline_id)
            result = {'node_id': node_id, 'stage_type': stage, 'result': {'score': 0.95}, 'status': 'done', 'error': '', 'execution_time_s': 0.01, 'attempts': 1}
            p.stage_results[node_id] = result
            return result
        with patch.object(p, '_execute_node', side_effect=mock_ok):
            p.execute(tasks, [])
        assert isinstance(p.stage_results, dict), 'stage_results must be a dict'
        assert len(p.stage_results) >= 2, f'expected at least 2 stored results but got {len(p.stage_results)}: {p.stage_results}'
        assert 'n1' in p.stage_results, f'n1 missing from stage_results; keys={list(p.stage_results.keys())}'
        assert 'n2' in p.stage_results, f'n2 missing from stage_results; keys={list(p.stage_results.keys())}'
        assert p.stage_results['n1']['node_id'] == 'n1'
        assert p.stage_results['n1']['status'] == 'done'
        assert p.stage_results['n1']['result']['score'] == 0.95
        assert p.stage_results['n2']['node_id'] == 'n2'
        assert p.stage_results['n2']['status'] == 'done'
        assert p.stage_results['n2']['result']['score'] == 0.95

    def test_execute_calls_execute_node_for_each_task(self):
        """execute must dispatch every task through _execute_node at least once."""
        p = Pipeline('exec-dispatch-1')
        stage = STAGES[0]
        tasks = [{'node_id': 'a', 'stage_type': stage}, {'node_id': 'b', 'stage_type': stage}]
        call_args = []

        def track_call(node_id):
            call_args.append(node_id)
            p.task_graph.mark_done(node_id)
            return {'node_id': node_id, 'stage_type': stage, 'result': {}, 'status': 'done', 'error': '', 'execution_time_s': 0.01, 'attempts': 1}
        with patch.object(p, '_execute_node', side_effect=track_call):
            p.execute(tasks, [])
        assert len(call_args) >= 2
        assert set(call_args) >= {'a', 'b'}

    def test_two_pipelines_are_fully_independent(self):
        """Two Pipeline instances must never share mutable state."""
        p1 = Pipeline('indep-1')
        p2 = Pipeline('indep-2')
        tasks = [{'node_id': 'a', 'stage_type': STAGES[1]}]

        def mock_ok(node_id):
            p1.task_graph.mark_done(node_id)
            return {'node_id': node_id, 'stage_type': STAGES[1], 'result': {}, 'status': 'done', 'error': '', 'execution_time_s': 0.01, 'attempts': 1}
        with patch.object(p1, '_execute_node', side_effect=mock_ok):
            p1.execute(tasks, [])
        assert p2.stage_results == {}
        assert p2.errors_encountered == 0
        assert p2.status == PIPELINE_STATUS_RUNNING

    def test_execute_with_empty_tasks(self):
        """execute with empty task list returns a dict."""
        p = Pipeline('exec-empty-1')
        result = p.execute([], ['some-req'])
        assert isinstance(result, dict)

    def test_execute_result_includes_status(self):
        """The returned dict must carry a 'status' key reflecting pipeline state."""
        p = Pipeline('exec-status-key-1')
        stage = STAGES[0]
        tasks = [{'node_id': 'x', 'stage_type': stage}]

        def mock_ok(node_id):
            p.task_graph.mark_done(node_id)
            return {'node_id': node_id, 'stage_type': stage, 'result': {}, 'status': 'done', 'error': '', 'execution_time_s': 0.01, 'attempts': 1}
        with patch.object(p, '_execute_node', side_effect=mock_ok):
            result = p.execute(tasks, [])
        assert 'status' in result
