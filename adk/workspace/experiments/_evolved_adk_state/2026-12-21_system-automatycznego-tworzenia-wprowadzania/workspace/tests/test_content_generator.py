from unittest.mock import patch
import pytest
import content_generator
from content_generator import ACADEMIC_STYLE_CONCISE, ACADEMIC_STYLE_FORMAL, ACADEMIC_STYLE_TECHNICAL, DEFAULT_CODE_LANGUAGE, MAX_REFINEMENT_ATTEMPTS, MIN_CODE_QUALITY_SCORE, SECTION_TYPES, generate_code, generate_text, refine_content

class _MockBuilder:
    templates = {}
    default_role = 'system'
    default_format = 'structured_text'
    default_coverage = 0.8

    def build(self, stage_type: str, context: dict[str, str], constraints: list[str]) -> dict:
        return {'messages': [{'role': 'system', 'content': 'mock'}, {'role': 'user', 'content': 'mock'}], 'stage_type': stage_type, 'role': 'system', 'context': context, 'constraints': constraints, 'format': 'structured_text', 'metadata': {'stage': stage_type}}

    def apply_context_window(self, raw_messages, budget=4096):
        return raw_messages
_GOOD_CODE = '\n"""Module docstring for quality testing."""\n\n\ndef add(a: int, b: int) -> int:\n    """Add two numbers.\n\n    Parameters\n    ----------\n    a : int\n        First number.\n    b : int\n        Second number.\n\n    Returns\n    -------\n    int\n        Sum of a and b.\n    """\n    return a + b\n\n\ndef multiply(a: int, b: int) -> int:\n    """Multiply two numbers.\n\n    Parameters\n    ----------\n    a : int\n        First number.\n    b : int\n        Second number.\n\n    Returns\n    -------\n    int\n        Product of a and b.\n    """\n    return a * b\n\n\ndef subtract(a: int, b: int) -> int:\n    """Subtract two numbers.\n\n    Parameters\n    ----------\n    a : int\n        First number.\n    b : int\n        Second number.\n\n    Returns\n    -------\n    int\n        Difference of a and b.\n    """\n    return a - b\n\n\ndef divide(a: float, b: float) -> float:\n    """Divide two numbers.\n\n    Parameters\n    ----------\n    a : float\n        Numerator.\n    b : float\n        Denominator.\n\n    Returns\n    -------\n    float\n        Quotient of a and b.\n    """\n    if b == 0:\n        raise ValueError(\'Cannot divide by zero\')\n    return a / b\n\n\ndef factorial(n: int) -> int:\n    """Compute factorial.\n\n    Parameters\n    ----------\n    n : int\n        Non-negative integer.\n\n    Returns\n    -------\n    int\n        Factorial of n.\n    """\n    if n <= 1:\n        return 1\n    return n * factorial(n - 1)\n\n\ndef power(base: float, exp: int) -> float:\n    """Raise base to power.\n\n    Parameters\n    ----------\n    base : float\n        Base value.\n    exp : int\n        Exponent.\n\n    Returns\n    -------\n    float\n        Result of base raised to exp.\n    """\n    return base ** exp\n'
_PASS_QC = {'score': 1.0, 'issues': []}
_FAIL_QC = {'score': 0.0, 'issues': ['Missing docstrings', 'No type hints']}
_PASS_TEXT_QC = {'score': 1.0, 'issues': []}
_FAIL_TEXT_QC = {'score': 0.2, 'issues': ['Missing references', 'Inconsistent terminology']}
_PASS_UT = {'pass_rate': 1.0, 'total': 5, 'passed': 5, 'failed': 0}
_FAIL_UT = {'pass_rate': 0.4, 'total': 5, 'passed': 2, 'failed': 3}

def test_max_refinement_attempts_type_and_positive():
    assert isinstance(MAX_REFINEMENT_ATTEMPTS, int)
    assert MAX_REFINEMENT_ATTEMPTS > 0

def test_min_code_quality_score_range():
    assert isinstance(MIN_CODE_QUALITY_SCORE, float)
    assert 0.0 <= MIN_CODE_QUALITY_SCORE <= 1.0

def test_default_code_language_is_python():
    assert DEFAULT_CODE_LANGUAGE == 'python'

def test_academic_style_constants():
    assert ACADEMIC_STYLE_FORMAL == 'formal'
    assert ACADEMIC_STYLE_TECHNICAL == 'technical'
    assert ACADEMIC_STYLE_CONCISE == 'concise'

def test_section_types_are_strings():
    assert isinstance(SECTION_TYPES, list)
    assert len(SECTION_TYPES) > 0
    assert all((isinstance(s, str) for s in SECTION_TYPES))

def test_section_types_contains_required_entries():
    for required in ['introduction', 'literature_review', 'methodology', 'implementation', 'evaluation', 'results', 'conclusion', 'abstract']:
        assert required in SECTION_TYPES

def test_generate_code_returns_all_expected_keys():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Implement a math utility module', {'task': 'utility'}, ['use type hints'])
    expected_keys = {'code', 'language', 'quality_score', 'quality_issues', 'passed_quality', 'attempts', 'prompt_used', 'metadata'}
    assert expected_keys == set(result.keys())

def test_generate_code_value_types():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Create a sorting algorithm', {'task': 'sorting'}, ['efficient'])
    assert isinstance(result['code'], str)
    assert isinstance(result['language'], str)
    assert isinstance(result['quality_score'], float)
    assert isinstance(result['quality_issues'], list)
    assert isinstance(result['passed_quality'], bool)
    assert isinstance(result['attempts'], int)
    assert isinstance(result['prompt_used'], dict)
    assert isinstance(result['metadata'], dict)

def test_generate_code_quality_score_in_range():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Any task', {'task': 'test'}, ['fast'])
    assert 0.0 <= result['quality_score'] <= 1.0

def test_generate_code_attempts_minimum_one():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Simple task', {'task': 'simple'}, ['basic'])
    assert result['attempts'] >= 1

def test_generate_code_passed_quality_consistent_with_threshold():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Good task', {'task': 'good'}, ['clean'])
    expected_passed = result['quality_score'] >= MIN_CODE_QUALITY_SCORE and (not any(('critical' in issue.lower() for issue in result['quality_issues'])))
    assert result['passed_quality'] == expected_passed

def test_generate_code_empty_task_description():
    result = generate_code('', {'task': 'empty'}, [])
    assert result['code'] == ''
    assert result['quality_score'] == 0.0
    assert result['passed_quality'] is False
    assert len(result['quality_issues']) > 0

def test_generate_code_deterministic():
    args = ('Write a parser', {'task': 'parser'}, ['use regex'])
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        r1 = generate_code(*args)
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        r2 = generate_code(*args)
    assert r1['code'] == r2['code']
    assert r1['language'] == r2['language']
    assert r1['quality_score'] == r2['quality_score']

def test_generate_code_prompt_used_is_nonempty():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Complex task', {'task': 'complex'}, ['no deps'])
    assert len(result['prompt_used']) > 0

def test_generate_code_metadata_has_timestamp():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Task with metadata', {'task': 'meta'}, [])
    assert 'timestamp' in result['metadata']

def test_generate_code_language_reflects_context():
    ctx = {'task': 'js task', 'language': 'javascript'}
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = generate_code('Generate JS code', ctx, [])
    assert result['language'] == 'javascript'

def test_generate_code_quality_issues_are_list_of_strings():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_FAIL_QC):
        result = generate_code('Bad task', {'task': 'bad'}, ['improve'])
    assert isinstance(result['quality_issues'], list)
    assert all((isinstance(issue, str) for issue in result['quality_issues']))

def test_generate_text_returns_all_expected_keys():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('introduction', 'AI systems', {'task': 'paper'}, 'formal')
    expected_keys = {'text', 'section_type', 'style', 'word_count', 'doc_consistency_score', 'coherence_check', 'attempts', 'prompt_used', 'metadata'}
    assert expected_keys == set(result.keys())

def test_generate_text_value_types():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('methodology', 'Testing methods', {'task': 'study'}, 'technical')
    assert isinstance(result['text'], str)
    assert isinstance(result['section_type'], str)
    assert isinstance(result['style'], str)
    assert isinstance(result['word_count'], int)
    assert isinstance(result['doc_consistency_score'], float)
    assert isinstance(result['coherence_check'], bool)
    assert isinstance(result['attempts'], int)
    assert isinstance(result['prompt_used'], dict)
    assert isinstance(result['metadata'], dict)

def test_generate_text_echoes_section_type_and_style():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('conclusion', 'Summary', {'task': 'conclude'}, 'concise')
    assert result['section_type'] == 'conclusion'
    assert result['style'] == 'concise'

def test_generate_text_word_count_non_negative():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('results', 'Experiment results', {'task': 'results'}, 'formal')
    assert result['word_count'] >= 0

def test_generate_text_doc_consistency_score_range():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('abstract', 'Brief overview', {'task': 'abstract'}, 'formal')
    assert 0.0 <= result['doc_consistency_score'] <= 1.0

def test_generate_text_attempts_minimum_one():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('introduction', 'Overview', {'task': 'intro'}, 'formal')
    assert result['attempts'] >= 1

def test_generate_text_invalid_section_type_raises_value_error():
    with pytest.raises(ValueError):
        generate_text('nonexistent_section', 'Topic', {'task': 't'}, 'formal')

def test_generate_text_invalid_style_raises_value_error():
    with pytest.raises(ValueError):
        generate_text('introduction', 'Topic', {'task': 't'}, 'invalid_style')

def test_generate_text_empty_topic():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('introduction', '', {'task': 't'}, 'formal')
    assert result['text'] == ''
    assert result['word_count'] == 0
    assert result['coherence_check'] is False

def test_generate_text_deterministic():
    args = ('results', 'Findings X', {'task': 'exp'}, 'technical')
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        r1 = generate_text(*args)
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        r2 = generate_text(*args)
    assert r1['text'] == r2['text']
    assert r1['word_count'] == r2['word_count']
    assert r1['doc_consistency_score'] == r2['doc_consistency_score']

def test_generate_text_no_code_context_gives_consistency_one():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_doc_consistency', return_value=_PASS_TEXT_QC):
        result = generate_text('introduction', 'Topic', {'task': 'no code'}, 'formal')
    assert result['doc_consistency_score'] == 1.0

def test_generate_text_with_code_context_uses_consistency_check():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_doc_consistency', return_value=_FAIL_TEXT_QC):
        result = generate_text('methodology', 'Topic', {'task': 'with code', 'code': _GOOD_CODE}, 'technical')
    assert result['doc_consistency_score'] == _FAIL_TEXT_QC['score']

def test_generate_text_prompt_used_nonempty():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('evaluation', 'Metrics', {'task': 'eval'}, 'formal')
    assert len(result['prompt_used']) > 0

def test_generate_text_metadata_has_timestamp():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder):
        result = generate_text('introduction', 'Intro', {'task': 't'}, 'formal')
    assert 'timestamp' in result['metadata']

def test_refine_content_returns_all_expected_keys():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = refine_content('x = 1', {'issues': ['bug'], 'suggestions': ['refactor'], 'priority': 'high', 'target': 'code'}, ['clean'])
    expected_keys = {'refined', 'improved', 'original_score', 'refined_score', 'attempts_used', 'remaining_issues', 'verification_after', 'constraints_satisfied', 'metadata'}
    assert expected_keys == set(result.keys())

def test_refine_content_value_types():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = refine_content('def f(): pass', {'issues': ['missing docstring'], 'suggestions': ['add docs'], 'priority': 'medium', 'target': 'code'}, ['use type hints'])
    assert isinstance(result['refined'], str)
    assert isinstance(result['improved'], bool)
    assert isinstance(result['original_score'], float)
    assert isinstance(result['refined_score'], float)
    assert isinstance(result['attempts_used'], int)
    assert isinstance(result['remaining_issues'], list)
    assert isinstance(result['verification_after'], dict)
    assert isinstance(result['metadata'], dict)

def test_refine_content_score_range():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = refine_content('def f(): pass', {'issues': ['no doc'], 'suggestions': ['improve']}, [])
    assert 0.0 <= result['original_score'] <= 1.0
    assert 0.0 <= result['refined_score'] <= 1.0

def test_refine_content_attempts_within_limit():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_FAIL_QC):
        result = refine_content('bad code', {'issues': ['many errors'], 'suggestions': ['rewrite']}, ['fix all'])
    assert 1 <= result['attempts_used'] <= MAX_REFINEMENT_ATTEMPTS

def test_refine_content_remaining_issues_are_strings():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = refine_content('code', {'issues': ['issue1', 'issue2'], 'suggestions': ['sug1']}, [])
    assert isinstance(result['remaining_issues'], list)
    assert all((isinstance(r, str) for r in result['remaining_issues']))

def test_refine_content_with_verification_result_passing():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'run_unit_tests', return_value=_PASS_UT):
        result = refine_content('def add(a, b): return a + b', {'issues': ['missing tests'], 'suggestions': ['add test cases'], 'verification_result': _PASS_UT, 'target': 'code', 'priority': 'high'}, ['pass all tests'])
    assert result['attempts_used'] <= MAX_REFINEMENT_ATTEMPTS
    assert result['attempts_used'] >= 1

def test_refine_content_with_verification_result_failing_exhausts():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'run_unit_tests', return_value=_FAIL_UT):
        result = refine_content('broken code', {'issues': ['3 tests fail'], 'suggestions': ['fix logic'], 'verification_result': _FAIL_UT, 'target': 'code', 'priority': 'high'}, ['all green'])
    assert result['attempts_used'] <= MAX_REFINEMENT_ATTEMPTS

def test_refine_content_metadata_has_timestamp():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = refine_content('code', {'issues': ['bug'], 'suggestions': ['fix']}, [])
    assert 'timestamp' in result['metadata']

def test_refine_content_constraints_satisfied_is_list():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = refine_content('code', {'issues': ['a'], 'suggestions': ['b']}, ['constraint1'])
    assert isinstance(result['constraints_satisfied'], bool)

def test_refine_content_text_target():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_doc_consistency', return_value=_PASS_TEXT_QC):
        result = refine_content('This paper discusses AI.', {'issues': ['too vague'], 'suggestions': ['be specific'], 'target': 'text', 'priority': 'medium'}, ['more detail'])
    assert isinstance(result['refined'], str)
    assert result['attempts_used'] >= 1

def test_refine_content_improved_consistent_with_scores():
    with patch.object(content_generator, 'PromptBuilder', _MockBuilder), patch.object(content_generator, 'check_code_quality', return_value=_PASS_QC):
        result = refine_content('x = 1', {'issues': ['no comments'], 'suggestions': ['add comments']}, ['improve readability'])
    assert result['improved'] == (result['refined_score'] > result['original_score'])
