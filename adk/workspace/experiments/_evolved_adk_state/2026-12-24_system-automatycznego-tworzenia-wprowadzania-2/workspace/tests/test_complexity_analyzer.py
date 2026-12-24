import pytest
from complexity_analyzer import DEFAULT_MODULE_COUNT, DEFAULT_MODULE_LINE_COUNT, DEFAULT_PRIVATE_RATIO, DEFAULT_TASK_COUNT, DEFAULT_FAILURE_COUNT, DEFAULT_REPAIR_ITERATIONS, DEFAULT_COMPOSITE_SCORE, compute_complexity_metrics, aggregate_by_category
from adk_params import STRUCTURAL_WEIGHT, PROCESS_WEIGHT

EXPECTED_KEYS = {'task_id', 'structural_module_count', 'structural_def_count', 'structural_public_ratio', 'process_task_count', 'process_failure_count', 'process_repair_count', 'structural_subscore', 'process_subscore', 'composite_complexity_score'}

# ── Constants ──────────────────────────────────────────────────────────────

def test_defaults_are_typed():
    assert isinstance(DEFAULT_MODULE_COUNT, int)
    assert isinstance(DEFAULT_MODULE_LINE_COUNT, float)
    assert isinstance(DEFAULT_PRIVATE_RATIO, float)
    assert isinstance(DEFAULT_TASK_COUNT, int)
    assert isinstance(DEFAULT_FAILURE_COUNT, int)
    assert isinstance(DEFAULT_REPAIR_ITERATIONS, int)
    assert isinstance(DEFAULT_COMPOSITE_SCORE, float)

def test_weights_are_positive():
    assert STRUCTURAL_WEIGHT > 0
    assert PROCESS_WEIGHT > 0

# ── compute_complexity_metrics: return shape ───────────────────────────────

def test_return_has_all_expected_keys():
    result = compute_complexity_metrics(('01_test', {}, []))
    assert isinstance(result, dict)
    assert set(result.keys()) == EXPECTED_KEYS

def test_value_types():
    result = compute_complexity_metrics(('01_test', {}, []))
    assert isinstance(result['task_id'], str)
    assert isinstance(result['structural_module_count'], int)
    assert isinstance(result['structural_def_count'], int)
    assert isinstance(result['structural_public_ratio'], float)
    assert isinstance(result['process_task_count'], int)
    assert isinstance(result['process_failure_count'], int)
    assert isinstance(result['process_repair_count'], int)
    assert isinstance(result['structural_subscore'], float)
    assert isinstance(result['process_subscore'], float)
    assert isinstance(result['composite_complexity_score'], float)

# ── compute_complexity_metrics: empty input ────────────────────────────────

def test_empty_blueprint_and_events():
    result = compute_complexity_metrics(('01_test', {}, []))
    assert result['task_id'] == '01_test'
    assert result['structural_module_count'] == 0
    assert result['structural_def_count'] == 0
    assert result['process_task_count'] == 0
    assert result['process_failure_count'] == 0
    assert result['process_repair_count'] == 0
    assert result['structural_subscore'] == 0.0
    assert result['process_subscore'] == 0.0
    assert result['composite_complexity_score'] == pytest.approx(0.0)

def test_determinism_same_input_same_output():
    td = ('02_test', {'interfaces': {}}, [])
    r1 = compute_complexity_metrics(td)
    r2 = compute_complexity_metrics(td)
    assert r1 == r2

# ── compute_complexity_metrics: structural proxies ─────────────────────────

def test_structural_module_count_from_blueprint():
    blueprint = {'interfaces': {
        'mod_a': [{'name': 'ClassA', 'kind': 'class', 'public': True},
                   {'name': 'func_b', 'kind': 'function', 'public': True}],
        'mod_b': [{'name': 'func_c', 'kind': 'function', 'public': False}],
    }}
    result = compute_complexity_metrics(('03_test', blueprint, []))
    assert result['structural_module_count'] == 2

def test_structural_def_count_counts_functions_and_classes():
    blueprint = {'interfaces': {
        'mod_a': [
            {'name': 'ClassA', 'kind': 'class', 'public': True},
            {'name': 'func_b', 'kind': 'function', 'public': True},
            {'name': 'func_c', 'kind': 'function', 'public': False},
            {'name': 'CONST_D', 'kind': 'constant', 'public': True},
        ]
    }}
    result = compute_complexity_metrics(('03_test', blueprint, []))
    assert result['structural_def_count'] == 3

def test_structural_public_ratio():
    blueprint = {'interfaces': {
        'mod_a': [
            {'name': 'A', 'kind': 'class', 'public': True},
            {'name': 'B', 'kind': 'function', 'public': False},
            {'name': 'C', 'kind': 'function', 'public': True},
            {'name': 'D', 'kind': 'function', 'public': False},
        ]
    }}
    result = compute_complexity_metrics(('04_test', blueprint, []))
    assert result['structural_public_ratio'] == pytest.approx(0.5)

def test_structural_public_ratio_empty_interfaces():
    result = compute_complexity_metrics(('04_test', {'interfaces': {}}, []))
    assert result['structural_public_ratio'] == pytest.approx(DEFAULT_PRIVATE_RATIO)

# ── compute_complexity_metrics: process proxies ────────────────────────────

def test_process_counts_from_events():
    events = [
        {'type': 'task_created'}, {'type': 'task_created'},
        {'type': 'failure'},
        {'type': 'repair_iteration'}, {'type': 'repair_iteration'}, {'type': 'repair_iteration'},
    ]
    result = compute_complexity_metrics(('05_test', {}, events))
    assert result['process_task_count'] == 2
    assert result['process_failure_count'] == 1
    assert result['process_repair_count'] == 3

def test_process_counts_empty_events():
    result = compute_complexity_metrics(('05_test', {}, []))
    assert result['process_task_count'] == 0
    assert result['process_failure_count'] == 0
    assert result['process_repair_count'] == 0

# ── compute_complexity_metrics: sub-scores and composite ───────────────────

def test_subscores_range_zero_to_one():
    blueprint = {'interfaces': {
        'mod_a': [{'name': 'X', 'kind': 'class', 'public': True},
                   {'name': 'Y', 'kind': 'function', 'public': False}]
    }}
    events = [{'type': 'task_created'}, {'type': 'failure'}, {'type': 'repair_iteration'}]
    result = compute_complexity_metrics(('06_test', blueprint, events))
    assert 0.0 <= result['structural_subscore'] <= 1.0
    assert 0.0 <= result['process_subscore'] <= 1.0

def test_composite_is_weighted_sum_of_subscores():
    blueprint = {'interfaces': {
        'mod_a': [{'name': 'X', 'kind': 'class', 'public': True},
                   {'name': 'Y', 'kind': 'function', 'public': False}]
    }}
    events = [{'type': 'task_created'}, {'type': 'failure'}, {'type': 'repair_iteration'}]
    result = compute_complexity_metrics(('07_test', blueprint, events))
    expected = STRUCTURAL_WEIGHT * result['structural_subscore'] + PROCESS_WEIGHT * result['process_subscore']
    assert result['composite_complexity_score'] == pytest.approx(expected, rel=1e-06)

def test_composite_non_negative():
    blueprint = {'interfaces': {'mod_a': [{'name': 'X', 'kind': 'class', 'public': True}]}}
    events = [{'type': 'task_created'}, {'type': 'failure'}, {'type': 'repair_iteration'}]
    result = compute_complexity_metrics(('08_test', blueprint, events))
    assert result['composite_complexity_score'] >= 0.0

def test_nonzero_inputs_produce_nonzero_composite():
    """A non-trivial task must produce a strictly positive composite score."""
    blueprint = {'interfaces': {
        'mod_a': [{'name': 'Alpha', 'kind': 'class', 'public': True},
                   {'name': 'Beta', 'kind': 'function', 'public': True}]
    }}
    events = [{'type': 'task_created'}, {'type': 'failure'}, {'type': 'repair_iteration'}]
    result = compute_complexity_metrics(('09_test', blueprint, events))
    assert result['composite_complexity_score'] > 0.0

def test_higher_complexity_gives_higher_score():
    """A task with more modules and more events should score higher than a trivial one."""
    simple_bp = {'interfaces': {'mod_a': [{'name': 'A', 'kind': 'function', 'public': True}]}}
    simple_events = [{'type': 'task_created'}]
    simple_result = compute_complexity_metrics(('cmp', simple_bp, simple_events))

    complex_symbols = []
    for k in range(20):
        complex_symbols.append({'name': 'S' + str(k), 'kind': 'class', 'public': k % 2 == 0})
    complex_bp = {'interfaces': {'mod_a': complex_symbols}}
    complex_events = ([{'type': 'task_created'}] * 5
                      + [{'type': 'failure'}] * 3
                      + [{'type': 'repair_iteration'}] * 4)
    complex_result = compute_complexity_metrics(('cmp', complex_bp, complex_events))
    assert complex_result['composite_complexity_score'] > simple_result['composite_complexity_score']

# ── aggregate_by_category ──────────────────────────────────────────────────

def test_aggregate_empty_input_returns_empty_dict():
    assert aggregate_by_category([]) == {}

def test_aggregate_groups_by_category_prefix():
    td = [
        ('01_rl_tictactoe', {'interfaces': {'mod_a': [{'name': 'A', 'kind': 'class', 'public': True}]}}, [{'type': 'task_created'}]),
        ('02_rl_anomaly', {'interfaces': {'mod_b': [{'name': 'B', 'kind': 'function', 'public': False}]}}, [{'type': 'failure'}]),
        ('03_graph_pathfinding', {'interfaces': {'mod_c': [{'name': 'C', 'kind': 'class', 'public': True}]}}, []),
    ]
    result = aggregate_by_category(td)
    assert isinstance(result, dict)
    assert 'rl' in result
    assert 'graph' in result

def test_aggregate_category_has_required_keys():
    td = [('01_rl_test', {'interfaces': {}}, [])]
    result = aggregate_by_category(td)
    cat = result['rl']
    assert 'tasks' in cat
    assert 'mean_composite_complexity_score' in cat
    assert 'total_structural_def_count' in cat
    assert 'total_process_task_count' in cat
    assert 'total_process_repair_count' in cat

def test_aggregate_tasks_list_contains_task_ids():
    td = [('01_rl_a', {'interfaces': {}}, []), ('02_rl_b', {'interfaces': {}}, [])]
    result = aggregate_by_category(td)
    assert sorted(result['rl']['tasks']) == ['01_rl_a', '02_rl_b']

def test_aggregate_sum_counts():
    td = [
        ('01_rl_x', {'interfaces': {'mod_a': [{'name': 'F1', 'kind': 'function', 'public': True},
                                               {'name': 'F2', 'kind': 'function', 'public': True}]}},
         [{'type': 'task_created'}, {'type': 'repair_iteration'}]),
        ('02_rl_y', {'interfaces': {'mod_b': [{'name': 'F3', 'kind': 'class', 'public': False}]}},
         [{'type': 'task_created'}, {'type': 'task_created'}, {'type': 'repair_iteration'}]),
    ]
    result = aggregate_by_category(td)
    cat = result['rl']
    assert cat['total_structural_def_count'] == 3
    assert cat['total_process_task_count'] == 3
    assert cat['total_process_repair_count'] == 2

def test_aggregate_mean_composite():
    td = [
        ('01_rl_m', {'interfaces': {'mod_a': [{'name': 'Z', 'kind': 'class', 'public': True}]}}, [{'type': 'task_created'}]),
        ('02_rl_n', {'interfaces': {'mod_b': [{'name': 'W', 'kind': 'class', 'public': True}]}}, [{'type': 'task_created'}]),
    ]
    result = aggregate_by_category(td)
    cat = result['rl']
    individual_scores = [compute_complexity_metrics(t)['composite_complexity_score'] for t in td]
    expected_mean = sum(individual_scores) / len(individual_scores)
    assert cat['mean_composite_complexity_score'] == pytest.approx(expected_mean, rel=1e-06)

def test_aggregate_determinism():
    td = [('01_rl_z', {'interfaces': {'mod_a': [{'name': 'A', 'kind': 'function', 'public': True}]}},
           [{'type': 'task_created'}])]
    r1 = aggregate_by_category(td)
    r2 = aggregate_by_category(td)
    assert r1 == r2

def test_aggregate_multiple_categories():
    td = [
        ('01_rl_a', {'interfaces': {'mod_a': [{'name': 'A', 'kind': 'class', 'public': True}]}}, [{'type': 'task_created'}]),
        ('02_graph_b', {'interfaces': {'mod_b': [{'name': 'B', 'kind': 'function', 'public': False}]}}, [{'type': 'failure'}]),
        ('03_ml_c', {'interfaces': {'mod_c': [{'name': 'C', 'kind': 'class', 'public': True}]}}, [{'type': 'repair_iteration'}]),
    ]
    result = aggregate_by_category(td)
    assert len(result) == 3
    for cat_key, cat_val in result.items():
        assert len(cat_val['tasks']) == 1
        assert cat_val['mean_composite_complexity_score'] >= 0.0
