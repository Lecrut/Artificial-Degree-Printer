"""Implements a sequential (non-DAG) baseline pipeline for comparison with the graph-based approach, processing tasks in linear order without dependency tracking."""
import numpy as np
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

    def __init__(self, seed: int) -> None:
        """Initialises the baseline pipeline with a deterministic random seed derived from the provided integer. Two instances with the same seed produce identical results for the same input tasks. Creates an internal Verifier instance using the same seed."""
        self._seed: int = seed
        self._rng: np.random.Generator = np.random.default_rng(seed)
        self._verifier: Verifier = Verifier(seed=seed)

    def run(self, tasks: list[TaskSpec]) -> BaselineResult:
        """Processes each task sequentially with retry-based error recovery, verifies outputs, and returns an aggregated BaselineResult."""
        successes: int = 0
        failures: int = 0
        error_recoveries: int = 0
        error_occurrences: int = 0
        total_quality_score: float = 0.0
        verification_results: list[VerificationResult] = []
        for task in tasks:
            task_dict: dict = asdict(task)
            current_success: bool = False
            had_initial_failure: bool = False
            for attempt in range(self.max_retries):
                if self._rng.random() < task.failure_probability:
                    error_occurrences += 1
                    had_initial_failure = True
                else:
                    if had_initial_failure:
                        error_recoveries += 1
                    current_success = True
                    break
            if not current_success:
                error_occurrences += 1
            simulated_output: dict[str, str] = {'code': f'# Generated code for {task.task_id}', 'documentation': f'# Documentation for {task.category}: {task.description}', 'tests': f'# Tests for {task.task_id}'}
            verification_result: VerificationResult = self._verifier.check(simulated_output, task_dict)
            verification_results.append(verification_result)
            total_quality_score += verification_result.quality_score
            if verification_result.success:
                successes += 1
            else:
                failures += 1
        n_tasks: int = len(tasks)
        verification_success_rate: float = successes / n_tasks if n_tasks > 0 else 0.0
        error_recovery_rate: float = error_recoveries / error_occurrences if error_occurrences > 0 else 0.0
        return BaselineResult(successes=successes, failures=failures, error_recoveries=error_recoveries, error_occurrences=error_occurrences, total_quality_score=total_quality_score, verification_success_rate=verification_success_rate, error_recovery_rate=error_recovery_rate, verification_results=verification_results)
