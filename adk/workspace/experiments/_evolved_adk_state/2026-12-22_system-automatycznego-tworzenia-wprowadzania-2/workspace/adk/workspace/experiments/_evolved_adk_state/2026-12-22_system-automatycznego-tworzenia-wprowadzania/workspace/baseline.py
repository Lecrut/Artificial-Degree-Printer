"""Implements a sequential (non-DAG) baseline pipeline for comparison with the graph-based approach, processing tasks in linear order without dependency tracking."""
from dataclasses import dataclass, field, asdict
from task_generator import TaskSpec
from verifier import Verifier, VerificationResult
_MAX_RETRIES: int = 3

@dataclass
class BaselineResult:
    """Holds the aggregate outcome of running the sequential baseline pipeline on a set of tasks."""
    successes: int = 0
    failures: int = 0
    error_recoveries: int = 0
    error_occurrences: int = 0
    total_quality_score: float = 0.0
    verification_success_rate: float = 0.0
    error_recovery_rate: float = 0.0
    verification_results: list[VerificationResult] = field(default_factory=list)

class BaselinePipeline:
    """Executes tasks sequentially in linear order without dependency resolution, using simple retry-based error recovery, serving as the non-DAG comparison method."""
    max_retries: int = _MAX_RETRIES

    def __init__(self, seed: int):
        """Initialises the baseline pipeline with a deterministic random seed derived from the provided integer. Two instances with the same seed produce identical results for the same input tasks. Creates an internal Verifier instance using the same seed."""
        raise NotImplementedError

    def run(self, tasks: list[TaskSpec]) -> BaselineResult:
        """Processes each task in the input list sequentially, in the order they appear (no topological sort or dependency tracking). For each task, the pipeline simulates execution, and upon encountering a simulated failure (determined by the task's failure_probability), retries up to max_retries times before marking the task as permanently failed. Before verification, each TaskSpec is converted to a plain dict representation (via dataclasses.asdict) so that the Verifier.check call receives a dict conforming to its declared parameter type. After execution, the simulated output dict (containing keys 'code' (str), 'documentation' (str), and 'tests' (str)) and the dict-converted task specification are passed to the internal Verifier.check method, producing a VerificationResult. Returns a BaselineResult aggregating: successes (count of tasks whose VerificationResult.success is True after all retries), failures (count of tasks whose VerificationResult.success is False), error_recoveries (count of tasks that initially failed but succeeded on retry), error_occurrences (total count of individual execution failures across all retries), total_quality_score (sum of quality_score from each task's final VerificationResult), verification_success_rate (successes divided by the total number of tasks, 0.0 when the input list is empty), and error_recovery_rate (error_recoveries divided by error_occurrences, 0.0 when error_occurrences is zero). The verification_results list contains the VerificationResult from each task's final verification attempt, in the same order as the input tasks. When the input list is empty, all counters are zero and both rates are 0.0."""
        raise NotImplementedError
