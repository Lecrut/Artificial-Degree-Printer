import pytest
from error_handler import ErrorHandler, RETRY_BACKOFF_BASE, MAX_RETRY_DELAY_S
from parameters import MAX_RETRIES

VALID_CATEGORIES = {'syntax', 'semantic', 'timeout', 'resource', 'validation', 'unknown'}


class TestConstants:
    """Verify module-level constants have correct types and expected values."""

    def test_retry_backoff_base_is_float(self):
        assert isinstance(RETRY_BACKOFF_BASE, float)
        assert RETRY_BACKOFF_BASE == 2.0

    def test_max_retry_delay_s_is_float(self):
        assert isinstance(MAX_RETRY_DELAY_S, float)
        assert MAX_RETRY_DELAY_S == 60.0


class TestErrorHandlerInit:
    """Verify ErrorHandler instance attributes are properly initialized."""

    def test_default_max_retries_matches_parameter(self):
        handler = ErrorHandler()
        assert handler.max_retries == MAX_RETRIES

    def test_custom_max_retries(self):
        handler = ErrorHandler(max_retries=10)
        assert handler.max_retries == 10

    def test_escalation_log_is_empty_list_on_init(self):
        handler = ErrorHandler()
        assert isinstance(handler.escalation_log, list)
        assert len(handler.escalation_log) == 0


class TestClassify:
    """Verify classify() returns valid category strings for various exceptions."""

    def test_classify_syntax_error(self):
        handler = ErrorHandler()
        error = SyntaxError('invalid syntax')
        result = handler.classify(error)
        assert result == 'syntax'

    def test_classify_timeout_exception(self):
        handler = ErrorHandler()
        error = TimeoutError('operation timed out')
        result = handler.classify(error)
        assert result == 'timeout'

    def test_classify_resource_error(self):
        handler = ErrorHandler()
        error = MemoryError('out of memory')
        result = handler.classify(error)
        assert result == 'resource'

    def test_classify_validation_error(self):
        handler = ErrorHandler()
        error = AssertionError('assertion failed')
        result = handler.classify(error)
        assert result == 'validation'

    def test_classify_type_error_as_semantic(self):
        handler = ErrorHandler()
        error = TypeError('unsupported operand type')
        result = handler.classify(error)
        assert result == 'semantic'

    def test_classify_name_error_as_semantic(self):
        handler = ErrorHandler()
        error = NameError('name is not defined')
        result = handler.classify(error)
        assert result == 'semantic'

    def test_classify_unknown_exception(self):
        handler = ErrorHandler()

        class CustomError(Exception):
            pass

        error = CustomError('completely unknown error type')
        result = handler.classify(error)
        assert result == 'unknown'

    def test_classify_deterministic(self):
        handler = ErrorHandler()
        error = ValueError('some problem')
        result1 = handler.classify(error)
        result2 = handler.classify(error)
        assert result1 == result2

    def test_classify_returns_lowercase_string(self):
        handler = ErrorHandler()
        error = RuntimeError('resource exhausted')
        result = handler.classify(error)
        assert isinstance(result, str)
        assert result == result.lower()
        assert len(result) > 0

    def test_classify_returns_valid_category(self):
        handler = ErrorHandler()
        for exc in [SyntaxError('bad'), TimeoutError('timeout'),
                    MemoryError('mem'), AssertionError('fail'),
                    ValueError('val'), Exception('generic')]:
            result = handler.classify(exc)
            assert result in VALID_CATEGORIES


class TestSelectStrategy:
    """Verify select_strategy() maps error categories to repair strategies."""

    def test_select_strategy_syntax(self):
        handler = ErrorHandler()
        assert handler.select_strategy('syntax') == 'regenerate'

    def test_select_strategy_semantic(self):
        handler = ErrorHandler()
        assert handler.select_strategy('semantic') == 'retry_with_context'

    def test_select_strategy_timeout(self):
        handler = ErrorHandler()
        assert handler.select_strategy('timeout') == 'retry_with_backoff'

    def test_select_strategy_resource(self):
        handler = ErrorHandler()
        assert handler.select_strategy('resource') == 'reduce_scope'

    def test_select_strategy_validation(self):
        handler = ErrorHandler()
        assert handler.select_strategy('validation') == 'refine_with_feedback'

    def test_select_strategy_unknown(self):
        handler = ErrorHandler()
        assert handler.select_strategy('unknown') == 'escalate'

    def test_select_strategy_nonexistent_fallback_escalate(self):
        handler = ErrorHandler()
        assert handler.select_strategy('nonexistent_category_xyz') == 'escalate'

    def test_select_strategy_returns_string(self):
        handler = ErrorHandler()
        result = handler.select_strategy('timeout')
        assert isinstance(result, str)
        assert len(result) > 0


class TestRetryOrEscalate:
    """Verify retry_or_escalate() behavior with various inputs."""

    def test_returns_dict_with_required_keys(self):
        handler = ErrorHandler()

        def op():
            return {'output': 'success'}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=1)
        assert isinstance(result, dict)
        required_keys = {'status', 'strategy', 'attempt', 'error_type',
                         'delay_s', 'escalation_reason', 'result'}
        assert required_keys.issubset(set(result.keys()))

    def test_status_is_retry_or_escalate(self):
        handler = ErrorHandler()

        def op():
            return {'output': 'ok'}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=1)
        assert result['status'] in ('retry', 'escalate')

    def test_attempt_number_in_result(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {'data': True}

        error = ValueError('bad value')
        result = handler.retry_or_escalate(op, error, attempt=3)
        assert result['attempt'] == 3

    def test_error_type_is_classified(self):
        handler = ErrorHandler()

        def op():
            return {}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=1)
        expected_type = handler.classify(error)
        assert result['error_type'] == expected_type

    def test_strategy_matches_select_strategy(self):
        handler = ErrorHandler()

        def op():
            return {}

        error = ValueError('invalid')
        result = handler.retry_or_escalate(op, error, attempt=1)
        expected_strategy = handler.select_strategy(result['error_type'])
        assert result['strategy'] == expected_strategy

    def test_success_returns_operation_result(self):
        handler = ErrorHandler()

        def op():
            return {'computed': 42, 'label': 'done'}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=1)
        if result['status'] == 'retry':
            assert result['result'] == {'computed': 42, 'label': 'done'}
        else:
            assert result['result'] is None

    def test_escalation_when_max_retries_exhausted(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {'data': 1}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=handler.max_retries)
        assert result['status'] == 'escalate'
        assert result['result'] is None

    def test_escalation_beyond_max_retries(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {'data': 1}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=handler.max_retries + 5)
        assert result['status'] == 'escalate'
        assert result['result'] is None

    def test_escalation_populates_escalation_reason(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {'data': 1}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=handler.max_retries)
        assert result['status'] == 'escalate'
        assert isinstance(result['escalation_reason'], str)
        assert len(result['escalation_reason']) > 0

    def test_retry_has_empty_escalation_reason(self):
        handler = ErrorHandler()

        def op():
            return {'output': True}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=1)
        if result['status'] == 'retry':
            assert result['escalation_reason'] == ''

    def test_backoff_delay_positive_for_retry(self):
        handler = ErrorHandler()

        def op():
            return {'output': True}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=2)
        if result['status'] == 'retry':
            assert isinstance(result['delay_s'], float)
            assert result['delay_s'] > 0.0

    def test_delay_zero_when_attempt_zero(self):
        handler = ErrorHandler()

        def op():
            return {'output': True}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=0)
        assert result['delay_s'] == 0.0

    def test_delay_zero_when_escalating(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {'output': True}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=handler.max_retries)
        assert result['status'] == 'escalate'
        assert result['delay_s'] == 0.0

    def test_exponential_backoff_increases(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {}

        error = TimeoutError('timed out')
        delay1 = handler.retry_or_escalate(op, error, attempt=1)['delay_s']
        delay2 = handler.retry_or_escalate(op, error, attempt=2)['delay_s']
        delay3 = handler.retry_or_escalate(op, error, attempt=3)['delay_s']
        if delay1 > 0 and delay2 > 0:
            assert delay2 >= delay1
        if delay2 > 0 and delay3 > 0:
            assert delay3 >= delay2

    def test_delay_capped_at_max(self):
        handler = ErrorHandler()

        def op():
            return {}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=handler.max_retries - 1)
        if result['status'] == 'retry':
            assert result['delay_s'] <= MAX_RETRY_DELAY_S

    def test_appends_to_escalation_log_on_escalation(self):
        handler = ErrorHandler()
        handler.escalation_log = []
        initial_log_len = len(handler.escalation_log)

        def op():
            return {}

        error = TimeoutError('timed out')
        handler.retry_or_escalate(op, error, attempt=handler.max_retries)
        assert len(handler.escalation_log) == initial_log_len + 1

    def test_escalation_log_entry_is_dict(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {}

        error = TimeoutError('timed out')
        handler.retry_or_escalate(op, error, attempt=handler.max_retries)
        entry = handler.escalation_log[-1]
        assert isinstance(entry, dict)
        assert len(entry) > 0

    def test_no_log_append_on_retry(self):
        handler = ErrorHandler()
        handler.escalation_log = []
        initial_log_len = len(handler.escalation_log)

        def op():
            return {'ok': True}

        error = TimeoutError('timed out')
        handler.retry_or_escalate(op, error, attempt=1)
        assert len(handler.escalation_log) == initial_log_len

    def test_catches_exception_during_retry(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def failing_op():
            raise RuntimeError('nested failure during retry')

        error = TimeoutError('original timeout')
        result = handler.retry_or_escalate(failing_op, error, attempt=1)
        assert isinstance(result, dict)
        assert 'status' in result
        assert result['status'] in ('retry', 'escalate')

    def test_multiple_escalations_accumulate_log(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def op():
            return {}

        error = TimeoutError('timed out')
        for _ in range(3):
            handler.retry_or_escalate(op, error, attempt=handler.max_retries)
        assert len(handler.escalation_log) >= 3

    def test_delay_type_is_float(self):
        handler = ErrorHandler()

        def op():
            return {}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=1)
        assert isinstance(result['delay_s'], float)

    def test_attempt_type_is_int(self):
        handler = ErrorHandler()

        def op():
            return {}

        error = TimeoutError('timed out')
        result = handler.retry_or_escalate(op, error, attempt=2)
        assert isinstance(result['attempt'], int)

    def test_escalation_log_operation_field_not_none(self):
        handler = ErrorHandler()
        handler.escalation_log = []

        def my_special_op():
            return {}

        error = TimeoutError('timed out')
        handler.retry_or_escalate(my_special_op, error, attempt=handler.max_retries)
        entry = handler.escalation_log[-1]
        assert entry['operation'] is not None
