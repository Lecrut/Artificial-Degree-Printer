"""Executes the task graph stage by stage, handling dependencies, error recovery, state tracking, and output verification for the DAG-based pipeline approach."""
from dataclasses import dataclass, field, asdict
import random
from task_graph import TaskNode
from task_graph import TaskGraph
from task_graph import NODE_STATUS_PENDING
from task_graph import NODE_STATUS_DONE
from task_graph import NODE_STATUS_FAILED
from task_graph import NODE_STATUS_RUNNING
from task_generator import TaskSpec
from verifier import Verifier
from verifier import VerificationResult
MAX_RECOVERY_ATTEMPTS: int = 3
RECOVERY_SUCCESS_PROBABILITY: float = 0.6

@dataclass
class PipelineResult:
    """Aggregated outcome of a single DAG pipeline execution run, holding verification-based metrics and detailed per-node outcomes."""
    success_rate: float
    error_recovery_rate: float
    total_tasks: int
    successful_tasks: int
    failed_tasks: int
    recovered_tasks: int
    verified_tasks: int
    execution_log: list[str]

class Pipeline:
    """Executes a TaskGraph using topological ordering, simulates task processing, attempts error recovery, verifies outputs via Verifier.check, and tracks per-node state transitions throughout the run."""
    max_recovery_attempts: int = MAX_RECOVERY_ATTEMPTS
    recovery_success_probability: float = RECOVERY_SUCCESS_PROBABILITY

    def run(self, graph: TaskGraph, tasks: list[TaskSpec], seed: int) -> PipelineResult:
        """Execute every node in the TaskGraph in topological order with failure simulation, recovery, and verification."""
        rng = random.Random(seed)
        execution_log: list[str] = []
        topological_ids = graph.topological_order()
        total_tasks = len(topological_ids)
        if total_tasks == 0:
            return PipelineResult(success_rate=0.0, error_recovery_rate=0.0, total_tasks=0, successful_tasks=0, failed_tasks=0, recovered_tasks=0, verified_tasks=0, execution_log=execution_log)
        task_map: dict[str, TaskSpec] = {t.task_id: t for t in tasks}
        verifier = Verifier(seed)
        initially_failed_count = 0
        execution_recovered_count = 0
        recovered_tasks = 0
        successful_tasks = 0
        verified_tasks = 0
        for node_id in topological_ids:
            node = graph.get_node(node_id)
            spec = task_map.get(node_id)
            if spec is None:
                continue
            node.status = NODE_STATUS_RUNNING
            execution_log.append(f"Node '{node_id}' started execution.")
            execution_failed = rng.random() < spec.failure_probability
            if execution_failed:
                initially_failed_count += 1
                execution_log.append(f"Node '{node_id}' failed on first attempt.")
                recovered = False
                for attempt in range(1, self.max_recovery_attempts + 1):
                    execution_log.append(f"Node '{node_id}' recovery attempt {attempt}/{self.max_recovery_attempts}.")
                    if rng.random() < self.recovery_success_probability:
                        recovered = True
                        execution_log.append(f"Node '{node_id}' recovery succeeded on attempt {attempt}.")
                        break
                    else:
                        execution_log.append(f"Node '{node_id}' recovery attempt {attempt} failed.")
                if recovered:
                    execution_recovered_count += 1
                    node.status = NODE_STATUS_DONE
                    execution_log.append(f"Node '{node_id}' completed after recovery.")
                else:
                    node.status = NODE_STATUS_FAILED
                    execution_log.append(f"Node '{node_id}' failed permanently.")
                    continue
            else:
                node.status = NODE_STATUS_DONE
                execution_log.append(f"Node '{node_id}' completed successfully.")
            output = {'code': f"# Generated code for task '{node_id}'", 'documentation': f"# Documentation for task '{node_id}'", 'tests': f"# Tests for task '{node_id}'"}
            task_spec_dict = asdict(spec)
            verification_result = verifier.check(output, task_spec_dict)
            verified_tasks += 1
            if verification_result.success:
                successful_tasks += 1
                if execution_failed and recovered:
                    recovered_tasks += 1
                execution_log.append(f"Node '{node_id}' verification passed (quality_score={verification_result.quality_score}).")
            else:
                execution_log.append(f"Node '{node_id}' verification failed (quality_score={verification_result.quality_score}).")
        failed_tasks = total_tasks - successful_tasks
        success_rate = successful_tasks / total_tasks if total_tasks > 0 else 0.0
        error_recovery_rate = execution_recovered_count / initially_failed_count if initially_failed_count > 0 else 0.0
        return PipelineResult(success_rate=success_rate, error_recovery_rate=error_recovery_rate, total_tasks=total_tasks, successful_tasks=successful_tasks, failed_tasks=failed_tasks, recovered_tasks=recovered_tasks, verified_tasks=verified_tasks, execution_log=execution_log)
