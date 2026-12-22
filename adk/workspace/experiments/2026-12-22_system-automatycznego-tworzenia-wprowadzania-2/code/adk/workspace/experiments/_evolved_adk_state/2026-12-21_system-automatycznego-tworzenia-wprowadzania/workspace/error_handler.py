"""Implements structured error recovery by classifying failures, selecting repair strategies, retrying operations within bounds, and escalating unrecoverable errors."""
from parameters import MAX_RETRIES
from typing import Callable

RETRY_BACKOFF_BASE: float = 2.0
MAX_RETRY_DELAY_S: float = 60.0

_STRATEGY_MAP: dict[str, str] = {
    'syntax': 'regenerate',
    'semantic': 'retry_with_context',
    'timeout': 'retry_with_backoff',
    'resource': 'reduce_scope',
    'validation': 'refine_with_feedback',
    'unknown': 'escalate',
}


def _matches(exc_type_name: str, error_msg: str, keywords: list[str]) -> bool:
    """Returns True if any keyword matches the exception type name or message."""
    return any(kw in exc_type_name or kw in error_msg for kw in keywords)


_SYNTAX_KEYWORDS: list[str] = [
    'syntaxerror', 'indentationerror', 'taberror',
    'syntax', 'indentation', 'unexpected token',
    'invalid syntax', 'unexpected eof', 'unindent',
]
_SEMANTIC_KEYWORDS: list[str] = [
    'nameerror', 'attributeerror', 'typeerror', 'valueerror',
    'semanticherror', 'semantic', 'meaning', 'undefined',
    'scope', 'resolution', 'context', 'invalid operation',
    'illegal', 'forbidden',
]
_TIMEOUT_KEYWORDS: list[str] = [
    'timeouterror', 'timeout', 'timed out', 'deadline',
    'deadlineexceeded', 'interruptederror', 'interrupted',
    'signal', 'sigalrm',
]
_RESOURCE_KEYWORDS: list[str] = [
    'memoryerror', 'resourceerror', 'oserror', 'permissionerror',
    'filenotfounderror', 'memory', 'resource', 'connectionerror',
    'connection', 'quota', 'limit', 'overflow', 'overflowerror',
    'arithmeticerror', 'arithmetic', 'recursionerror', 'recursion',
]
_VALIDATION_KEYWORDS: list[str] = [
    'assertionerror', 'importerror', 'modulenotfounderror',
    'validationerror', 'validation', 'constraint', 'invariant',
    'assert', 'assertion', 'contradiction', 'impossible',
    'unreachable', 'illegalargument',
]
_CLASSIFY_CHECKS: list[tuple[str, list[str]]] = [
    ('syntax', _SYNTAX_KEYWORDS),
    ('semantic', _SEMANTIC_KEYWORDS),
    ('timeout', _TIMEOUT_KEYWORDS),
    ('resource', _RESOURCE_KEYWORDS),
    ('validation', _VALIDATION_KEYWORDS),
]


class ErrorHandler:
    """Manages error classification, repair-strategy selection, bounded retries with exponential backoff, and escalation of unrecoverable failures within a pipeline execution."""
    max_retries: int
    escalation_log: list[dict]

    def __init__(self, max_retries: int = MAX_RETRIES) -> None:
        """Initialises the ErrorHandler with the given retry budget and an empty escalation log."""
        self.max_retries: int = max_retries
        self.escalation_log = []

    def classify(self, error: Exception) -> str:
        """Classifies an exception into one of six categories based on type and message content."""
        exc_type_name: str = type(error).__name__.lower()
        error_msg: str = str(error).lower()
        for category, keywords in _CLASSIFY_CHECKS:
            if _matches(exc_type_name, error_msg, keywords):
                return category
        return 'unknown'

    def select_strategy(self, error_type: str) -> str:
        """Returns the repair strategy for the given error category, falling back to 'escalate'."""
        return _STRATEGY_MAP.get(error_type, 'escalate')

    def retry_or_escalate(self, operation: Callable[[], dict], error: Exception, attempt: int) -> dict:
        """Attempts to retry a failed operation or escalates if the retry budget is exhausted."""
        error_type: str = self.classify(error)
        strategy: str = self.select_strategy(error_type)

        if attempt >= self.max_retries:
            escalation_reason: str = (
                f'Retry budget exhausted after {attempt} attempts '
                f'(max_retries={self.max_retries})'
            )
            summary: dict = {
                'operation': str(operation),
                'error_type': error_type,
                'attempts_exhausted': attempt,
                'original_error': str(error),
            }
            self.escalation_log.append(summary)
            return {
                'status': 'escalate',
                'strategy': strategy,
                'attempt': attempt,
                'error_type': error_type,
                'delay_s': 0.0,
                'escalation_reason': escalation_reason,
                'result': None,
            }

        delay_s: float = (
            min(RETRY_BACKOFF_BASE ** attempt, MAX_RETRY_DELAY_S)
            if attempt > 0
            else 0.0
        )

        try:
            result: dict = operation()
            return {
                'status': 'retry',
                'strategy': strategy,
                'attempt': attempt,
                'error_type': error_type,
                'delay_s': delay_s,
                'escalation_reason': '',
                'result': result,
            }
        except Exception as retry_error:
            new_error_type: str = self.classify(retry_error)
            escalation_reason = (
                f'Retry failed with new error '
                f'[{new_error_type}]: {retry_error}'
            )
            summary = {
                'operation': str(operation),
                'error_type': new_error_type,
                'attempts_exhausted': attempt,
                'original_error': str(retry_error),
            }
            self.escalation_log.append(summary)
            return {
                'status': 'escalate',
                'strategy': self.select_strategy(new_error_type),
                'attempt': attempt,
                'error_type': new_error_type,
                'delay_s': 0.0,
                'escalation_reason': escalation_reason,
                'result': None,
            }
