"""Integration layer that wires the task graph, prompt engineering, content generation, verification, figure generation, error handling, and state management into a cohesive multi-stage automation pipeline with feedback loops."""
from typing import Any
import time
from task_graph import TaskGraph, NODE_PENDING, NODE_DONE, NODE_FAILED
from prompt_engineering import PromptBuilder
from content_generator import generate_code, generate_text, refine_content
from verification import verify_pipeline_output
from figure_generator import create_figure
from error_handler import ErrorHandler
from state_manager import StateManager
from parameters import STAGES, MAX_RETRIES, MAX_PIPELINE_DEPTH

PIPELINE_STATUS_RUNNING: str = 'running'
PIPELINE_STATUS_COMPLETED: str = 'completed'
PIPELINE_STATUS_FAILED: str = 'failed'
PIPELINE_STATUS_PARTIAL: str = 'partial'

_DEFAULT_STYLE: str = 'formal'


class Pipeline:
    """Orchestrates a multi-stage automation pipeline by building a task graph, executing stages in topological order with error handling and retry, verifying outputs, generating figures, and managing persistent state with full audit logging, with optional feedback-loop support controlled by enable_feedback."""
    task_graph: TaskGraph
    prompt_builder: PromptBuilder
    error_handler: ErrorHandler
    state_manager: StateManager
    pipeline_id: str
    status: str
    stage_results: dict
    errors_encountered: int
    errors_recovered: int
    enable_feedback: bool

    def __init__(self, pipeline_id: str, storage_dir: str='.pipeline_state', log_dir: str='.pipeline_logs', enable_feedback: bool=True) -> None:
        """Initialises the Pipeline by creating fresh per-instance state: a new TaskGraph, a new PromptBuilder, a new ErrorHandler, a new StateManager, and per-instance mutable accumulators."""
        self.task_graph = TaskGraph()
        self.prompt_builder = PromptBuilder()
        self.error_handler = ErrorHandler()
        self.state_manager = StateManager(storage_dir, log_dir)
        self.stage_results: dict = {}
        self.errors_encountered: int = 0
        self.errors_recovered: int = 0
        self.pipeline_id: str = pipeline_id
        self.enable_feedback: bool = enable_feedback
        self.status: str = PIPELINE_STATUS_RUNNING
        self._pipeline_requirements: list[str] = []
        self._task_specs: dict[str, dict[str, Any]] = {}

    def _build_task_graph(self, tasks: list[dict[str, Any]], requirements: list[str]) -> TaskGraph:
        """Constructs and returns a TaskGraph from the given task list and requirements."""
        if not tasks:
            raise ValueError('Tasks list must not be empty')
        self._pipeline_requirements = list(requirements)
        self._task_specs = {}
        seen_ids: set[str] = set()
        for task in tasks:
            if 'node_id' not in task:
                raise ValueError("Each task must have a 'node_id' key")
            if 'stage_type' not in task:
                raise ValueError(f"Task '{task['node_id']}' must have a 'stage_type' key")
            node_id = task['node_id']
            stage_type = task['stage_type']
            if stage_type not in STAGES:
                raise ValueError(f"Invalid stage_type '{stage_type}' for node '{node_id}'")
            depends_on: list[str] = task.get('depends_on', [])
            for dep in depends_on:
                if dep not in seen_ids:
                    raise ValueError(f"Dependency '{dep}' of node '{node_id}' is not a known node")
            self.task_graph.add_node(node_id, stage_type, depends_on)
            for dep in depends_on:
                self.task_graph.add_edge(dep, node_id)
            seen_ids.add(node_id)
            self._task_specs[node_id] = dict(task)
        depth = self._compute_max_depth()
        if depth > MAX_PIPELINE_DEPTH:
            raise ValueError(f'Graph depth {depth} exceeds maximum allowed depth {MAX_PIPELINE_DEPTH}')
        return self.task_graph

    def _compute_max_depth(self) -> int:
        """Computes the longest path depth in the task graph using memoized DFS."""
        memo: dict[str, int] = {}
        for node_id in self.task_graph.nodes:
            self._node_depth(node_id, memo)
        return max(memo.values()) if memo else 0

    def _node_depth(self, node_id: str, memo: dict[str, int]) -> int:
        """Recursively computes the depth of a node with memoization."""
        if node_id in memo:
            return memo[node_id]
        predecessors = list(self.task_graph.graph.predecessors(node_id))
        if not predecessors:
            memo[node_id] = 1
            return 1
        max_parent = max((self._node_depth(p, memo) for p in predecessors))
        memo[node_id] = max_parent + 1
        return memo[node_id]

    def _execute_node(self, node_id: str) -> dict[str, Any]:
        """Executes a single pipeline stage node and returns its result dict."""
        node_data = self.task_graph.nodes[node_id]
        stage_type = node_data['stage_type']
        task_spec = self._task_specs.get(node_id, {})
        start_time = time.time()
        attempts = 0
        last_error: str = ''
        result: dict[str, Any] = {}
        had_prior_failure: bool = False

        def _run_stage() -> dict[str, Any]:
            """Runs the actual node execution logic for this node's stage type."""
            nonlocal result
            predecessors = list(self.task_graph.graph.predecessors(node_id))
            prereq_results = {}
            for pred_id in predecessors:
                if pred_id in self.stage_results:
                    prereq_results[pred_id] = self.stage_results[pred_id]
            if stage_type == 'planning':
                prompt = self.prompt_builder.build('planning', {'task': task_spec.get('task_description', '')}, self._pipeline_requirements)
                result = {'prompt': prompt, 'plan': task_spec.get('task_description', '')}
            elif stage_type == 'prompt_building':
                prompt = self.prompt_builder.build('prompt_building', {'task': task_spec.get('task_description', ''), 'context': str(prereq_results)}, self._pipeline_requirements)
                result = {'prompt': prompt}
            elif stage_type == 'content_generation':
                content_type = task_spec.get('content_type', 'code')
                context = {'task': task_spec.get('task_description', ''), 'prereq_results': str(prereq_results)}
                if content_type == 'code':
                    result = generate_code(task_spec.get('task_description', ''), context, self._pipeline_requirements)
                else:
                    section_type = task_spec.get('section_type', 'introduction')
                    topic = task_spec.get('topic', task_spec.get('task_description', ''))
                    style = task_spec.get('style', _DEFAULT_STYLE)
                    result = generate_text(section_type, topic, context, style)
            elif stage_type == 'verification':
                all_prereq_output: dict[str, Any] = {}
                for pred_id, pred_res in prereq_results.items():
                    if isinstance(pred_res, dict) and 'result' in pred_res:
                        all_prereq_output.update(pred_res['result'])
                    elif isinstance(pred_res, dict):
                        all_prereq_output.update(pred_res)
                result = verify_pipeline_output(all_prereq_output)
            elif stage_type == 'figure_creation':
                figure_type = task_spec.get('figure_type', 'bar')
                figure_data = task_spec.get('data', {})
                if not figure_data:
                    for pred_res in prereq_results.values():
                        if isinstance(pred_res, dict) and 'result' in pred_res:
                            inner = pred_res['result']
                            if isinstance(inner, dict) and 'data' in inner:
                                figure_data = inner['data']
                                break
                config = task_spec.get('config', {})
                result = create_figure(figure_type, figure_data, config)
            elif stage_type == 'feedback_integration':
                feedback_items: list[dict[str, Any]] = []
                draft = ''
                for pred_res in prereq_results.values():
                    if isinstance(pred_res, dict):
                        inner = pred_res.get('result', pred_res)
                        if isinstance(inner, dict):
                            if 'feedback_comments' in inner:
                                feedback_items.extend(inner['feedback_comments'])
                            elif 'text' in inner:
                                draft = inner['text']
                            elif 'code' in inner:
                                draft = inner['code']
                result = refine_content(draft, {'comments': feedback_items}, self._pipeline_requirements)
            else:
                result = {'stage': stage_type, 'status': 'executed'}
            return result
        for attempt in range(MAX_RETRIES):
            attempts = attempt + 1
            try:
                _run_stage()
                execution_time = time.time() - start_time
                if had_prior_failure:
                    self.errors_recovered += 1
                self.stage_results[node_id] = {'node_id': node_id, 'stage_type': stage_type, 'result': result, 'status': 'done', 'error': '', 'execution_time_s': execution_time, 'attempts': attempts}
                self.task_graph.mark_done(node_id)
                self.state_manager.log_operation('node_executed', {'pipeline_id': self.pipeline_id, 'node_id': node_id, 'stage_type': stage_type, 'status': 'done'})
                return self.stage_results[node_id]
            except Exception as e:
                last_error = str(e)
                had_prior_failure = True
                self.errors_encountered += 1
                retry_result = self.error_handler.retry_or_escalate(_run_stage, e, attempt)
                if retry_result.get('status') == 'escalate':
                    break
                if retry_result.get('result'):
                    result = retry_result['result']
        execution_time = time.time() - start_time
        self.task_graph.mark_failed(node_id, last_error)
        self.stage_results[node_id] = {'node_id': node_id, 'stage_type': stage_type, 'result': {}, 'status': 'failed', 'error': last_error, 'execution_time_s': execution_time, 'attempts': attempts}
        self.state_manager.log_operation('node_executed', {'pipeline_id': self.pipeline_id, 'node_id': node_id, 'stage_type': stage_type, 'status': 'failed', 'error': last_error})
        return self.stage_results[node_id]

    def _execute_graph(self) -> dict[str, Any]:
        """Executes all nodes in the task graph in topological order with error handling and dependency tracking."""
        total_start = time.time()
        all_node_ids = list(self.task_graph.nodes.keys())
        failed_nodes: set[str] = set()
        skipped_nodes: set[str] = set()
        for _ in range(len(all_node_ids)):
            ready = self.task_graph.get_ready_nodes()
            if not ready:
                break
            progress_made = False
            for node_id in ready:
                node_data = self.task_graph.nodes[node_id]
                if node_data.get('status') in (NODE_DONE, NODE_FAILED):
                    continue
                predecessors = list(self.task_graph.graph.predecessors(node_id))
                has_failed_dep = False
                for pred_id in predecessors:
                    if pred_id in failed_nodes or pred_id in skipped_nodes:
                        has_failed_dep = True
                        break
                if has_failed_dep:
                    skipped_nodes.add(node_id)
                    self.stage_results[node_id] = {'node_id': node_id, 'stage_type': node_data['stage_type'], 'result': {}, 'status': 'failed', 'error': 'dependency_failed', 'execution_time_s': 0.0, 'attempts': 0}
                    self.task_graph.mark_failed(node_id, 'dependency_failed')
                    progress_made = True
                    continue
                node_result = self._execute_node(node_id)
                if node_result['status'] == 'failed':
                    failed_nodes.add(node_id)
                progress_made = True
            if not progress_made:
                break
        self.state_manager.save_state(self.pipeline_id, {'status': self.status, 'stage_results': self.stage_results})
        total_time = time.time() - total_start
        nodes_completed = sum((1 for r in self.stage_results.values() if isinstance(r, dict) and r.get('status') == 'done'))
        nodes_failed = sum((1 for r in self.stage_results.values() if isinstance(r, dict) and r.get('status') == 'failed'))
        return {'nodes_completed': nodes_completed, 'nodes_failed': nodes_failed, 'total_execution_time_s': total_time, 'stage_results': dict(self.stage_results)}

    def _compute_metrics(self) -> dict[str, float]:
        """Computes the three experimental metrics from accumulated stage results and error counters."""
        verification_rates: list[float] = []
        for node_id, result in self.stage_results.items():
            if isinstance(result, dict) and result.get('stage_type') == 'verification':
                inner = result.get('result', {})
                if isinstance(inner, dict) and 'verification_pass_rate' in inner:
                    verification_rates.append(float(inner['verification_pass_rate']))
        verification_pass_rate = float(sum(verification_rates) / len(verification_rates)) if verification_rates else 0.0
        execution_time = 0.0
        for result in self.stage_results.values():
            if isinstance(result, dict):
                execution_time += float(result.get('execution_time_s', 0.0))
        if self.errors_encountered > 0:
            error_recovery_rate = self.errors_recovered / self.errors_encountered
        else:
            error_recovery_rate = 1.0
        return {'verification_pass_rate': verification_pass_rate, 'execution_time': execution_time, 'error_recovery_rate': error_recovery_rate}

    def execute(self, tasks: list[dict[str, Any]], requirements: list[str]) -> dict[str, Any]:
        """Runs the full pipeline: builds the task graph, executes all stages, verifies outputs, and returns a comprehensive result."""
        self.stage_results = {}
        self.errors_encountered = 0
        self.errors_recovered = 0
        self.status = PIPELINE_STATUS_RUNNING
        if not tasks:
            self.status = PIPELINE_STATUS_FAILED
            return {'pipeline_id': self.pipeline_id, 'status': PIPELINE_STATUS_FAILED, 'verification_pass_rate': 0.0, 'execution_time': 0.0, 'error_recovery_rate': 0.0, 'stage_results': {}, 'nodes_total': 0, 'nodes_completed': 0, 'nodes_failed': 0, 'errors_encountered': 0, 'errors_recovered': 0, 'enable_feedback': self.enable_feedback, 'history': self.state_manager.get_history(self.pipeline_id)}
        self.state_manager.set_active_pipeline(self.pipeline_id)
        self.state_manager.log_operation('pipeline_start', {'pipeline_id': self.pipeline_id, 'tasks_count': len(tasks)})
        self.task_graph = TaskGraph()
        self._build_task_graph(tasks, requirements)
        nodes_total = len(self.task_graph.nodes)
        graph_result = self._execute_graph()
        nodes_completed = graph_result['nodes_completed']
        nodes_failed = graph_result['nodes_failed']
        if nodes_failed == 0:
            self.status = PIPELINE_STATUS_COMPLETED
        elif nodes_completed == 0:
            self.status = PIPELINE_STATUS_FAILED
        else:
            self.status = PIPELINE_STATUS_PARTIAL
        metrics = self._compute_metrics()
        self.state_manager.save_state(self.pipeline_id, {'pipeline_id': self.pipeline_id, 'status': self.status, 'stage_results': self.stage_results})
        self.state_manager.log_operation('pipeline_complete', {'pipeline_id': self.pipeline_id, 'status': self.status})
        return {'pipeline_id': self.pipeline_id, 'status': self.status, 'verification_pass_rate': metrics['verification_pass_rate'], 'execution_time': metrics['execution_time'], 'error_recovery_rate': metrics['error_recovery_rate'], 'stage_results': dict(self.stage_results), 'nodes_total': nodes_total, 'nodes_completed': nodes_completed, 'nodes_failed': nodes_failed, 'errors_encountered': self.errors_encountered, 'errors_recovered': self.errors_recovered, 'enable_feedback': self.enable_feedback, 'history': self.state_manager.get_history(self.pipeline_id)}

    def process_feedback(self, feedback: dict[str, Any], current_state: dict[str, Any]) -> dict[str, Any]:
        """Processes external feedback by identifying affected nodes and re-executing them."""
        if not self.enable_feedback:
            self.state_manager.log_operation('feedback_skipped', {'pipeline_id': self.pipeline_id, 'reason': 'feedback_disabled'})
            result = dict(current_state)
            result['feedback_applied'] = False
            result['nodes_reexecuted'] = []
            return result
        comments: list[dict[str, Any]] = feedback.get('comments', [])
        global_instructions: list[str] = feedback.get('global_instructions', [])
        if not comments and (not global_instructions):
            result = dict(current_state)
            result['feedback_applied'] = False
            result['nodes_reexecuted'] = []
            return result
        target_node_ids: list[str] = []
        valid_comments: list[dict[str, Any]] = []
        existing_nodes = set(self.task_graph.nodes.keys())
        for comment in comments:
            target_id = comment.get('target_node_id', '')
            if target_id and target_id in existing_nodes:
                target_node_ids.append(target_id)
                valid_comments.append(comment)
            else:
                self.state_manager.log_operation('feedback_warning', {'pipeline_id': self.pipeline_id, 'target_node_id': target_id, 'warning': 'Target node not found in graph'})
        if not target_node_ids and (not global_instructions):
            result = dict(current_state)
            result['feedback_applied'] = False
            result['nodes_reexecuted'] = []
            return result
        feedback_nodes: list[dict[str, Any]] = []
        for i, comment in enumerate(valid_comments):
            fb_node_id = f'feedback_{self.pipeline_id}_{i}'
            feedback_nodes.append({'node_id': fb_node_id, 'stage_type': 'feedback_integration', 'depends_on': [comment['target_node_id']], 'feedback_instruction': comment.get('instruction', ''), 'target_node_id': comment['target_node_id']})
        if feedback_nodes:
            target_ids = list(set((nc['target_node_id'] for nc in valid_comments)))
            self.task_graph.insert_feedback(feedback_nodes, target_ids)
            for spec in feedback_nodes:
                self._task_specs[spec['node_id']] = spec
        nodes_to_reset = list(set(target_node_ids))
        nodes_reexecuted: list[str] = []
        for node_id in nodes_to_reset:
            if node_id in self.task_graph.nodes:
                self.task_graph.nodes[node_id]['status'] = NODE_PENDING
                if node_id in self.stage_results:
                    del self.stage_results[node_id]
        feedback_node_ids = [fn['node_id'] for fn in feedback_nodes]
        all_to_execute = nodes_to_reset + feedback_node_ids
        for _ in range(len(all_to_execute) + len(self.task_graph.nodes)):
            ready = self.task_graph.get_ready_nodes()
            executable_ready = [nid for nid in ready if nid in all_to_execute or self.task_graph.nodes[nid].get('status') == NODE_PENDING]
            if not executable_ready:
                break
            for node_id in executable_ready:
                node_result = self._execute_node(node_id)
                nodes_reexecuted.append(node_id)
                if node_id in all_to_execute:
                    all_to_execute.remove(node_id)
        nodes_completed = sum((1 for r in self.stage_results.values() if isinstance(r, dict) and r.get('status') == 'done'))
        nodes_failed = sum((1 for r in self.stage_results.values() if isinstance(r, dict) and r.get('status') == 'failed'))
        if nodes_failed == 0:
            self.status = PIPELINE_STATUS_COMPLETED
        elif nodes_completed == 0:
            self.status = PIPELINE_STATUS_FAILED
        else:
            self.status = PIPELINE_STATUS_PARTIAL
        metrics = self._compute_metrics()
        self.state_manager.save_state(self.pipeline_id, {'pipeline_id': self.pipeline_id, 'status': self.status, 'stage_results': self.stage_results})
        self.state_manager.log_operation('feedback_processed', {'pipeline_id': self.pipeline_id, 'nodes_reexecuted': nodes_reexecuted, 'feedback_applied': True})
        return {'pipeline_id': self.pipeline_id, 'status': self.status, 'verification_pass_rate': metrics['verification_pass_rate'], 'execution_time': metrics['execution_time'], 'error_recovery_rate': metrics['error_recovery_rate'], 'stage_results': dict(self.stage_results), 'nodes_total': len(self.task_graph.nodes), 'nodes_completed': nodes_completed, 'nodes_failed': nodes_failed, 'errors_encountered': self.errors_encountered, 'errors_recovered': self.errors_recovered, 'enable_feedback': self.enable_feedback, 'history': self.state_manager.get_history(self.pipeline_id), 'feedback_applied': True, 'nodes_reexecuted': nodes_reexecuted}
