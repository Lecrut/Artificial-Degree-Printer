import pytest
from parameters import CONTEXT_THRESHOLD_FACTOR, CONTEXT_WINDOW_TOKENS, MAX_REPAIR_ATTEMPTS, MAX_TASK_COMPLEXITY, VERIFICATION_STEPS
from proposed_runner import PROPOSED_SUCCESS_BASE, PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT, BASELINE_SUCCESS_RATE_LOW, BASELINE_SUCCESS_RATE_MEDIUM, BASELINE_SUCCESS_RATE_HIGH, PROPOSED_BASELINE_SUCCESS_FLOOR, RECOVERY_SUCCESS_PROBABILITY, ROUTING_COMPLEXITY_THRESHOLD, COMPLEXITY_SCORES, run_proposed, route_task, recover_from_failure
COMPLEXITIES = ['low', 'medium', 'high']

def _make_task(spec_id, complexity, budget=1000):
    return {'spec_id': spec_id, 'complexity': complexity, 'token_budget': budget, 'verification_steps': VERIFICATION_STEPS, 'max_repair_attempts': MAX_REPAIR_ATTEMPTS, 'context_threshold': CONTEXT_THRESHOLD_FACTOR * CONTEXT_WINDOW_TOKENS}

def _make_tasks(n, complexity='low'):
    return [_make_task(i, complexity) for i in range(n)]

class TestConstants:

    def test_routing_threshold_within_complexity_range(self):
        assert 0 < ROUTING_COMPLEXITY_THRESHOLD <= MAX_TASK_COMPLEXITY

    def test_success_base_in_unit_interval(self):
        assert 0.0 < PROPOSED_SUCCESS_BASE <= 1.0

    def test_penalty_per_attempt_positive(self):
        assert PROPOSED_SUCCESS_PENALTY_PER_ATTEMPT > 0.0

    def test_recovery_probability_in_unit_interval(self):
        assert 0.0 <= RECOVERY_SUCCESS_PROBABILITY <= 1.0

    def test_baseline_rates_ordered_low_ge_medium_ge_high(self):
        assert BASELINE_SUCCESS_RATE_LOW >= BASELINE_SUCCESS_RATE_MEDIUM >= BASELINE_SUCCESS_RATE_HIGH

    def test_complexity_scores_has_all_levels(self):
        for level in COMPLEXITIES:
            assert level in COMPLEXITY_SCORES

    def test_complexity_scores_ordered(self):
        assert COMPLEXITY_SCORES['low'] < COMPLEXITY_SCORES['medium'] < COMPLEXITY_SCORES['high']

class TestRouteTask:

    def test_low_complexity_returns_direct(self):
        task = _make_task(0, 'low')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert result['route'] == 'direct'

    def test_high_complexity_returns_escalated(self):
        task = _make_task(0, 'high')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert result['route'] == 'escalated'

    def test_exhausted_context_low_or_medium_not_escalated(self):
        task = _make_task(0, 'low')
        state = {'context_used': CONTEXT_THRESHOLD_FACTOR * CONTEXT_WINDOW_TOKENS + 1}
        result = route_task(task, state)
        assert result['route'] in ('direct', 'deferred')

    def test_exhausted_context_medium_or_high_not_direct(self):
        task_high = _make_task(0, 'high')
        state = {'context_used': CONTEXT_THRESHOLD_FACTOR * CONTEXT_WINDOW_TOKENS + 1}
        result = route_task(task_high, state)
        assert result['route'] == 'escalated'

    def test_priority_matches_complexity_score(self):
        task = _make_task(0, 'low')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert result['priority'] == COMPLEXITY_SCORES['low']

    def test_high_complexity_priority_higher_number(self):
        task = _make_task(0, 'high')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert result['priority'] == COMPLEXITY_SCORES['high']
        assert result['priority'] > COMPLEXITY_SCORES['low']

    def test_does_not_mutate_task(self):
        task = _make_task(0, 'low')
        snapshot = dict(task)
        state = {'context_used': 0}
        route_task(task, state)
        assert task == snapshot

    def test_does_not_mutate_state(self):
        task = _make_task(0, 'low')
        state = {'context_used': 0}
        snapshot = dict(state)
        route_task(task, state)
        assert state == snapshot

    def test_route_is_valid_string(self):
        task = _make_task(0, 'medium')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert result['route'] in ('direct', 'deferred', 'escalated')

    def test_medium_complexity_direct_with_context(self):
        task = _make_task(0, 'medium')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert result['route'] == 'direct'

    def test_all_returned_keys_present(self):
        task = _make_task(0, 'low')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert set(result.keys()) == {'route', 'priority', 'estimated_tokens'}

    def test_estimated_tokens_positive(self):
        task = _make_task(0, 'low')
        state = {'context_used': 0}
        result = route_task(task, state)
        assert result['estimated_tokens'] > 0

    def test_estimated_tokens_scales_with_budget(self):
        task_small = _make_task(0, 'low', budget=500)
        task_large = _make_task(0, 'low', budget=2000)
        state = {'context_used': 0}
        r_small = route_task(task_small, state)
        r_large = route_task(task_large, state)
        assert r_large['estimated_tokens'] > r_small['estimated_tokens']

    def test_all_routes_and_priorities_when_context_exhausted(self):
        state = {'context_used': CONTEXT_THRESHOLD_FACTOR * CONTEXT_WINDOW_TOKENS + 1}
        routes = {}
        for c in COMPLEXITIES:
            result = route_task(_make_task(0, c), state)
            routes[c] = result['route']
        assert routes['high'] == 'escalated'
        assert routes['low'] in ('direct', 'deferred')
        assert routes['medium'] in ('direct', 'deferred')

class TestRecoverFromFailure:

    def test_attempt_one_strategy_is_retry(self):
        task = _make_task(0, 'low')
        result = recover_from_failure(task, 1)
        assert result['strategy'] == 'retry'

    def test_attempt_two_strategy_is_replan(self):
        task = _make_task(0, 'low')
        result = recover_from_failure(task, 2)
        assert result['strategy'] == 'replan'

    def test_attempt_three_strategy_is_escalated_repair(self):
        task = _make_task(0, 'low')
        result = recover_from_failure(task, 3)
        assert result['strategy'] == 'escalated_repair'

    def test_attempt_four_strategy_is_escalated_repair(self):
        task = _make_task(0, 'low')
        result = recover_from_failure(task, 4)
        assert result['strategy'] == 'escalated_repair'

    def test_deterministic_same_inputs_same_result(self):
        task = _make_task(0, 'medium')
        r1 = recover_from_failure(task, 1)
        r2 = recover_from_failure(task, 1)
        assert r1['recovered'] == r2['recovered']
        assert r1['strategy'] == r2['strategy']
        assert r1['additional_tokens'] == r2['additional_tokens']

    def test_higher_attempt_more_tokens(self):
        task = _make_task(0, 'low')
        r1 = recover_from_failure(task, 1)
        r3 = recover_from_failure(task, 3)
        assert r3['additional_tokens'] > r1['additional_tokens']

    def test_higher_complexity_more_tokens(self):
        t_low = _make_task(0, 'low')
        t_high = _make_task(1, 'high')
        r_low = recover_from_failure(t_low, 1)
        r_high = recover_from_failure(t_high, 1)
        assert r_high['additional_tokens'] > r_low['additional_tokens']

    def test_recovered_is_bool(self):
        task = _make_task(0, 'low')
        result = recover_from_failure(task, 1)
        assert isinstance(result['recovered'], bool)

    def test_additional_tokens_non_negative(self):
        task = _make_task(0, 'low')
        result = recover_from_failure(task, 1)
        assert result['additional_tokens'] >= 0

    def test_all_returned_keys_present(self):
        task = _make_task(0, 'low')
        result = recover_from_failure(task, 1)
        assert set(result.keys()) == {'recovered', 'strategy', 'additional_tokens'}

    def test_strategy_is_valid_for_attempts_one_through_four(self):
        task = _make_task(0, 'medium')
        valid_strategies = {'retry', 'replan', 'escalated_repair'}
        for attempt in range(1, 5):
            result = recover_from_failure(task, attempt)
            assert result['strategy'] in valid_strategies

    def test_high_complexity_escalated_still_recovers(self):
        task = _make_task(0, 'high')
        result = recover_from_failure(task, 3)
        assert result['strategy'] == 'escalated_repair'
        assert isinstance(result['recovered'], bool)
        assert result['additional_tokens'] >= 0

    def test_different_attempts_different_strategies(self):
        task = _make_task(0, 'low')
        r1 = recover_from_failure(task, 1)
        r2 = recover_from_failure(task, 2)
        r3 = recover_from_failure(task, 3)
        strategies = {r1['strategy'], r2['strategy'], r3['strategy']}
        assert len(strategies) == 3

class TestRunProposed:

    def test_empty_tasks_returns_zeroed_metrics(self):
        result = run_proposed([], seed=42)
        assert result['success_rate'] == 0.0
        assert result['quality_score'] == 0.0
        assert result['recovery_rate'] == 0.0
        assert result['tasks_processed'] == 0
        assert result['total_verifications'] == 0
        assert result['recovery_attempts'] == 0
        assert result['context_used'] == 0

    def test_deterministic_same_seed_same_result(self):
        tasks = _make_tasks(3)
        r1 = run_proposed(tasks, seed=42)
        r2 = run_proposed(tasks, seed=42)
        assert r1 == r2

    def test_success_rate_perfect_without_failures(self):
        tasks = _make_tasks(4)
        result = run_proposed(tasks, seed=42)
        assert result['success_rate'] == 1.0

    def test_recovery_rate_one_when_all_injected_failures_recovered(self):
        tasks = []
        for i in range(2):
            t = _make_task(i, 'low')
            t['failures'] = [1]
            tasks.append(t)
        result = run_proposed(tasks, seed=42)
        assert result['recovery_rate'] == 1.0
        assert result['recovery_attempts'] == 2
        assert result['success_rate'] == 1.0

    def test_recovery_rate_positive_with_injected_failures(self):
        tasks = []
        for i in range(3):
            t = _make_task(i, 'low')
            t['failures'] = [1, 2]
            tasks.append(t)
        result = run_proposed(tasks, seed=42)
        assert 0.0 < result['recovery_rate'] <= 1.0
        assert result['recovery_attempts'] == 6

    def test_multiple_failures_per_task(self):
        tasks = []
        for i in range(2):
            t = _make_task(i, 'low')
            t['failures'] = [1, 2, 3]
            tasks.append(t)
        result = run_proposed(tasks, seed=42)
        assert result['recovery_attempts'] == 6
        assert result['tasks_processed'] == 2

    def test_tasks_processed_matches_input_length(self):
        tasks = _make_tasks(5)
        result = run_proposed(tasks, seed=42)
        assert result['tasks_processed'] == 5

    def test_total_verifications_positive_for_tasks(self):
        tasks = _make_tasks(3)
        result = run_proposed(tasks, seed=42)
        assert result['total_verifications'] > 0

    def test_context_used_positive_for_tasks(self):
        tasks = _make_tasks(3)
        result = run_proposed(tasks, seed=42)
        assert result['context_used'] > 0

    def test_success_rate_in_unit_interval(self):
        tasks = _make_tasks(5)
        result = run_proposed(tasks, seed=42)
        assert 0.0 <= result['success_rate'] <= 1.0

    def test_quality_score_in_unit_interval(self):
        tasks = _make_tasks(5)
        result = run_proposed(tasks, seed=42)
        assert 0.0 <= result['quality_score'] <= 1.0

    def test_recovery_rate_in_unit_interval(self):
        tasks = []
        for i in range(3):
            t = _make_task(i, 'low')
            t['failures'] = [1, 2]
            tasks.append(t)
        result = run_proposed(tasks, seed=42)
        assert 0.0 <= result['recovery_rate'] <= 1.0

    def test_all_returned_keys_present(self):
        result = run_proposed(_make_tasks(1), seed=42)
        expected = {'success_rate', 'quality_score', 'recovery_rate', 'tasks_processed', 'total_verifications', 'recovery_attempts', 'context_used'}
        assert set(result.keys()) == expected

    def test_empty_returned_keys_present(self):
        result = run_proposed([], seed=0)
        expected = {'success_rate', 'quality_score', 'recovery_rate', 'tasks_processed', 'total_verifications', 'recovery_attempts', 'context_used'}
        assert set(result.keys()) == expected

    def test_mixed_complexities_all_complete(self):
        tasks = [_make_task(i, c) for i, c in enumerate(COMPLEXITIES)]
        result = run_proposed(tasks, seed=42)
        assert result['tasks_processed'] == 3
        assert result['success_rate'] == 1.0

    def test_more_tasks_more_context_used(self):
        r1 = run_proposed(_make_tasks(1), seed=42)
        r5 = run_proposed(_make_tasks(5), seed=42)
        assert r5['context_used'] > r1['context_used']

    def test_high_complexity_achievable_quality(self):
        tasks = [_make_task(0, 'high')]
        result = run_proposed(tasks, seed=42)
        assert result['quality_score'] > 0.0

    def test_different_seeds_may_differ_with_failures(self):
        tasks = []
        for i in range(5):
            t = _make_task(i, 'low')
            t['failures'] = [1, 2, 3, 4, 5]
            tasks.append(t)
        r1 = run_proposed(tasks, seed=42)
        r2 = run_proposed(tasks, seed=99)
        assert r1['tasks_processed'] == r2['tasks_processed']
        assert r1['recovery_attempts'] == r2['recovery_attempts']

    def test_returned_value_types(self):
        result = run_proposed(_make_tasks(2), seed=42)
        assert isinstance(result['success_rate'], float)
        assert isinstance(result['quality_score'], float)
        assert isinstance(result['recovery_rate'], float)
        assert isinstance(result['tasks_processed'], int)
        assert isinstance(result['total_verifications'], int)
        assert isinstance(result['recovery_attempts'], int)
        assert isinstance(result['context_used'], int)

    def test_no_failures_zero_recovery_attempts(self):
        tasks = _make_tasks(3)
        result = run_proposed(tasks, seed=42)
        assert result['recovery_attempts'] == 0
        assert result['recovery_rate'] == 1.0
