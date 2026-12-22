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
        """Executes every node in the TaskGraph in topological order, retrieving the corresponding TaskSpec for each node and simulating its processing. For each node the pipeline: (1) marks its status as NODE_STATUS_RUNNING, (2) simulates execution success or failure based on the TaskSpec's failure_probability (a float in [0,1]), (3) on failure attempts up to max_recovery_attempts recovery cycles, each succeeding independently with probability recovery_success_probability, (4) on final success (either first-attempt or recovered) marks the node NODE_STATUS_DONE, on unrecovered failure marks it NODE_STATUS_FAILED. After execution phase, for every node that reached NODE_STATUS_DONE the pipeline generates a simulated output dict (keys: 'code' (str), 'documentation' (str), 'tests' (str)) and calls Verifier.check(output, asdict(task_spec)) to obtain a VerificationResult. The TaskSpec is converted to a plain dict via dataclasses.asdict before being passed to Verifier.check, matching the dict type expected by Verifier.check's task_spec parameter. The PipelineResult fields are computed as follows: success_rate is the fraction of nodes whose VerificationResult.success is True (this is the verification_success_rate metric comparable to the baseline), total_tasks is the number of nodes in the graph, successful_tasks is the count of nodes whose verification passed (VerificationResult.success is True), failed_tasks is the count of nodes that either ended in NODE_STATUS_FAILED or whose verification failed, recovered_tasks is the count that initially failed execution but were recovered and then passed verification, verified_tasks is the total count of nodes that were passed to Verifier.check (i.e. nodes that reached NODE_STATUS_DONE), error_recovery_rate is the fraction of initially-failed-execution nodes whose verification ultimately succeeded (recovered_tasks divided by the number of nodes that initially failed execution; 0.0 if no nodes initially failed execution). The execution_log is a list of human-readable strings describing each state transition, recovery attempt, and verification outcome in chronological order. The seed parameter controls the random state used for failure simulation, recovery decisions, and output generation; two calls with the same seed and identical inputs produce identical PipelineResult objects. If the graph is empty, returns a PipelineResult with all counts zero and success_rate and error_recovery_rate both equal to 0.0. Tasks whose task_id does not match any node_id in the graph are silently ignored."""
        raise NotImplementedError
