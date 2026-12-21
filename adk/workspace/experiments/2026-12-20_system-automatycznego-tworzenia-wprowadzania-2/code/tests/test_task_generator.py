"""Tests for task_generator module: generate_tasks, generate_task, inject_failures."""
import pytest
from parameters import BASE_TOKEN_BUDGET, COMPLEXITY_LEVELS, CONTEXT_THRESHOLD_FACTOR, CONTEXT_WINDOW_TOKENS, MAX_REPAIR_ATTEMPTS, TASK_SIZES_LEVELS, TOKEN_BUDGET_FACTOR, VERIFICATION_STEPS
from task_generator import COMPLEXITY_TO_MULTIPLIER, DEFAULT_COMPLEXITY, DEFAULT_FAILURE_RATE, DEFAULT_NUM_TASKS, DEFAULT_SEED, DEFAULT_TASK_SIZE, TASK_SIZE_TO_MULTIPLIER, generate_task, generate_tasks, inject_failures

class TestConstants:
    """Verify module-level constants match the interface declaration."""

    def test_default_num_tasks_is_int(self):
        assert isinstance(DEFAULT_NUM_TASKS, int)
        assert DEFAULT_NUM_TASKS >= 1

    def test_default_seed_is_int(self):
        assert isinstance(DEFAULT_SEED, int)

    def test_default_task_size_in_levels(self):
        assert DEFAULT_TASK_SIZE in TASK_SIZES_LEVELS

    def test_default_complexity_in_levels(self):
        assert DEFAULT_COMPLEXITY in COMPLEXITY_LEVELS

    def test_default_failure_rate_range(self):
        assert 0.0 <= DEFAULT_FAILURE_RATE <= 1.0

    def test_complexity_to_multiplier_is_dict(self):
        assert isinstance(COMPLEXITY_TO_MULTIPLIER, dict)

    def test_task_size_to_multiplier_is_dict(self):
        assert isinstance(TASK_SIZE_TO_MULTIPLIER, dict)

class TestGenerateTask:
    """Tests for generate_task()."""

    def test_returns_dict_with_all_required_keys(self):
        result = generate_task(spec_id=0, complexity='medium', seed=42)
        expected_keys = {'spec_id', 'complexity', 'task_size', 'token_budget', 'verification_steps', 'max_repair_attempts', 'context_threshold'}
        assert isinstance(result, dict)
        assert expected_keys.issubset(result.keys())

    def test_spec_id_matches_input(self):
        for sid in [0, 1, 5, 99]:
            result = generate_task(spec_id=sid, complexity='low', seed=7)
            assert result['spec_id'] == sid

    def test_complexity_matches_input(self):
        for level in COMPLEXITY_LEVELS:
            result = generate_task(spec_id=0, complexity=level, seed=1)
            assert result['complexity'] == level

    def test_token_budget_uses_base_and_multiplier(self):
        result = generate_task(spec_id=0, complexity='medium', seed=0)
        assert isinstance(result['token_budget'], int)
        expected = int(BASE_TOKEN_BUDGET * COMPLEXITY_TO_MULTIPLIER['medium'] * TASK_SIZE_TO_MULTIPLIER['medium'] * TOKEN_BUDGET_FACTOR)
        assert result['token_budget'] == expected

    def test_token_budget_scales_with_complexity(self):
        low = generate_task(spec_id=0, complexity='low', seed=0)
        high = generate_task(spec_id=0, complexity='high', seed=0)
        assert high['token_budget'] > low['token_budget']

    def test_verification_steps_is_positive_int(self):
        result = generate_task(spec_id=0, complexity='high', seed=3)
        assert isinstance(result['verification_steps'], int)
        assert result['verification_steps'] >= 1

    def test_max_repair_attempts_equals_constant(self):
        result = generate_task(spec_id=0, complexity='low', seed=1)
        assert result['max_repair_attempts'] == MAX_REPAIR_ATTEMPTS

    def test_context_threshold_is_correct(self):
        result = generate_task(spec_id=0, complexity='medium', seed=0)
        expected = CONTEXT_WINDOW_TOKENS * CONTEXT_THRESHOLD_FACTOR
        assert abs(result['context_threshold'] - expected) < 1e-09

    def test_determinism_same_args_same_result(self):
        a = generate_task(spec_id=2, complexity='high', seed=100)
        b = generate_task(spec_id=2, complexity='high', seed=100)
        assert a == b

    def test_invalid_complexity_raises_key_error(self):
        with pytest.raises(KeyError):
            generate_task(spec_id=0, complexity='impossible', seed=0)

class TestGenerateTasks:
    """Tests for generate_tasks()."""

    def test_returns_list_of_correct_length(self):
        for n in [1, 3, 7, 12]:
            result = generate_tasks(num_tasks=n, task_size='medium', seed=42)
            assert isinstance(result, list)
            assert len(result) == n

    def test_zero_tasks_returns_empty_list(self):
        result = generate_tasks(num_tasks=0, task_size='medium', seed=0)
        assert result == []

    def test_each_task_has_required_keys(self):
        tasks = generate_tasks(num_tasks=5, task_size='small', seed=1)
        expected_keys = {'spec_id', 'complexity', 'task_size', 'token_budget', 'verification_steps', 'max_repair_attempts', 'context_threshold'}
        for task in tasks:
            assert expected_keys.issubset(task.keys())

    def test_spec_ids_are_sequential_from_zero(self):
        tasks = generate_tasks(num_tasks=6, task_size='large', seed=3)
        ids = [t['spec_id'] for t in tasks]
        assert ids == list(range(6))

    def test_complexities_cover_all_levels_round_robin(self):
        n = len(COMPLEXITY_LEVELS) * 3
        tasks = generate_tasks(num_tasks=n, task_size='medium', seed=0)
        for level in COMPLEXITY_LEVELS:
            matching = [t for t in tasks if t['complexity'] == level]
            assert len(matching) == 3

    def test_determinism_same_args_same_list(self):
        a = generate_tasks(num_tasks=4, task_size='small', seed=55)
        b = generate_tasks(num_tasks=4, task_size='small', seed=55)
        assert a == b

    def test_token_budget_scales_with_task_size(self):
        small = generate_tasks(num_tasks=1, task_size='small', seed=0)
        large = generate_tasks(num_tasks=1, task_size='large', seed=0)
        assert small[0]['token_budget'] < large[0]['token_budget']

    def test_token_budget_is_positive_int(self):
        tasks = generate_tasks(num_tasks=3, task_size='medium', seed=7)
        for task in tasks:
            assert isinstance(task['token_budget'], int)
            assert task['token_budget'] > 0

    def test_context_threshold_is_float(self):
        tasks = generate_tasks(num_tasks=2, task_size='medium', seed=0)
        for task in tasks:
            assert isinstance(task['context_threshold'], float)

    def test_no_failures_key_present(self):
        """generate_tasks should NOT inject failures; 'failures' key must be absent."""
        tasks = generate_tasks(num_tasks=4, task_size='medium', seed=1)
        for task in tasks:
            assert 'failures' not in task

class TestInjectFailures:
    """Tests for inject_failures()."""

    def test_empty_list_returns_empty_list(self):
        result = inject_failures(tasks=[], failure_rate=0.5, seed=0)
        assert result == []

    def test_returns_same_list_object_mutated_in_place(self):
        tasks = generate_tasks(num_tasks=3, task_size='medium', seed=0)
        result = inject_failures(tasks=tasks, failure_rate=0.5, seed=1)
        assert result is tasks

    def test_zero_failure_rate_adds_empty_failures_to_every_task(self):
        tasks = generate_tasks(num_tasks=5, task_size='medium', seed=0)
        inject_failures(tasks=tasks, failure_rate=0.0, seed=42)
        for task in tasks:
            assert 'failures' in task
            assert task['failures'] == []

    def test_full_failure_rate_marks_all_tasks(self):
        tasks = generate_tasks(num_tasks=6, task_size='medium', seed=0)
        inject_failures(tasks=tasks, failure_rate=1.0, seed=7)
        flagged = [t for t in tasks if len(t['failures']) > 0]
        assert len(flagged) == 6

    def test_failure_entry_has_correct_keys(self):
        tasks = generate_tasks(num_tasks=4, task_size='medium', seed=0)
        inject_failures(tasks=tasks, failure_rate=1.0, seed=3)
        valid_kinds = {'test_failure', 'build_error', 'type_error'}
        for task in tasks:
            for failure in task['failures']:
                assert 'kind' in failure
                assert 'attempt' in failure
                assert failure['kind'] in valid_kinds
                assert isinstance(failure['attempt'], int)
                assert 1 <= failure['attempt'] <= task['max_repair_attempts']

    def test_at_most_one_failure_per_task(self):
        tasks = generate_tasks(num_tasks=10, task_size='large', seed=0)
        inject_failures(tasks=tasks, failure_rate=1.0, seed=1)
        for task in tasks:
            assert len(task['failures']) <= 1

    def test_determinism_same_args_same_result(self):
        tasks_a = generate_tasks(num_tasks=5, task_size='small', seed=0)
        tasks_b = generate_tasks(num_tasks=5, task_size='small', seed=0)
        inject_failures(tasks=tasks_a, failure_rate=0.5, seed=99)
        inject_failures(tasks=tasks_b, failure_rate=0.5, seed=99)
        assert tasks_a == tasks_b

    def test_partial_failure_rate_marks_subset(self):
        """With rate 0.5 and 8 tasks, some tasks should have failures."""
        tasks = generate_tasks(num_tasks=8, task_size='medium', seed=0)
        inject_failures(tasks=tasks, failure_rate=0.5, seed=42)
        flagged = sum((1 for t in tasks if len(t['failures']) > 0))
        assert flagged >= 1
        assert flagged <= 8

    def test_failure_rate_higher_produces_more_failures(self):
        """Positive behavioural test: higher rate => at least as many failures."""
        tasks_low = generate_tasks(num_tasks=20, task_size='medium', seed=0)
        tasks_high = generate_tasks(num_tasks=20, task_size='medium', seed=0)
        inject_failures(tasks=tasks_low, failure_rate=0.2, seed=10)
        inject_failures(tasks=tasks_high, failure_rate=0.8, seed=10)
        low_flagged = sum((1 for t in tasks_low if len(t['failures']) > 0))
        high_flagged = sum((1 for t in tasks_high if len(t['failures']) > 0))
        assert high_flagged >= low_flagged
