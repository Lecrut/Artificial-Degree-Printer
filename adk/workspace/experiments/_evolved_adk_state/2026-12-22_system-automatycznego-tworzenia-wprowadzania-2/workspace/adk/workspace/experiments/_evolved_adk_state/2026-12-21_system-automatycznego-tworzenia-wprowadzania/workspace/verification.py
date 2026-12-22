"""Executes unit tests and structural quality checks on generated code and documentation, returning pass/fail results with diagnostic metrics for pipeline verification."""
import ast as _ast
import json
import os
import re
import subprocess
import sys
import tempfile
import parameters
MAX_RETRIES: int = parameters.MAX_RETRIES
PASS_RATE_THRESHOLD: float = parameters.PASS_RATE_THRESHOLD
CONTEXT_WINDOW: int = parameters.CONTEXT_WINDOW
MIN_DOCSTRING_COVERAGE: float = getattr(parameters, 'MIN_DOCSTRING_COVERAGE', 0.6)
MAX_LINE_LENGTH: int = getattr(parameters, 'MAX_LINE_LENGTH', 120)
MIN_COMPLEXITY_SCORE: float = getattr(parameters, 'MIN_COMPLEXITY_SCORE', 0.7)
_TIMEOUT_S: int = getattr(parameters, 'TIMEOUT_S', 30)


def _run_pytest_via_json(tmpdir: str, test_path: str, code_path: str, env: dict) -> tuple[bool, int, list[dict], float]:
    """Runs pytest using the json-report plugin and returns (passed, total, failures, pass_rate)."""
    results_file = os.path.join(tmpdir, 'test_results.json')
    pytest_cmd = [sys.executable, '-m', 'pytest', test_path, '--tb=short', '-v', '--json-report', f'--json-report-file={results_file}', '-p', 'jsonreport']
    try:
        proc = subprocess.run(pytest_cmd, capture_output=True, text=True, timeout=_TIMEOUT_S, cwd=tmpdir, env=env)
    except subprocess.TimeoutExpired:
        return (False, 0, [{'name': 'timeout', 'message': 'Test execution timed out'}], 0.0)
    passed = proc.returncode == 0
    total = 0
    failures: list[dict] = []
    try:
        with open(results_file, 'r', encoding='utf-8') as f:
            report = json.load(f)
        summary = report.get('summary', {})
        total = sum((summary.get(k, 0) for k in ('passed', 'failed', 'error')))
        for test in report.get('tests', []):
            if test.get('outcome') in ('failed', 'error'):
                msg = ''
                for phase in ('longrepr', 'message'):
                    crash = test.get('crash', {})
                    if phase in crash:
                        msg = str(crash[phase])
                        break
                failures.append({'name': test.get('nodeid', 'unknown'), 'message': msg})
    except Exception:
        for line in proc.stdout.splitlines():
            m = re.match('^FAILED\\s+(\\S+)', line)
            if m:
                failures.append({'name': m.group(1), 'message': ''})
                total += 1
            elif re.match('^PASSED\\s+', line):
                total += 1
    pass_rate = (total - len(failures)) / total if total > 0 else 0.0
    return (passed and (not failures), total, failures, pass_rate)


def _run_pytest_direct(tmpdir: str, test_path: str, code_path: str, env: dict) -> tuple[bool, int, list[dict], float]:
    """Runs pytest directly and parses stdout to determine pass/fail results."""
    try:
        proc = subprocess.run([sys.executable, '-m', 'pytest', test_path, '--tb=short', '-v'], capture_output=True, text=True, timeout=_TIMEOUT_S, cwd=tmpdir, env=env)
    except subprocess.TimeoutExpired:
        return (False, 0, [{'name': 'timeout', 'message': 'Test execution timed out'}], 0.0)
    total = 0
    passed_count = 0
    failures: list[dict] = []
    for line in proc.stdout.splitlines():
        if re.search('::.* PASSED\\b', line):
            total += 1
            passed_count += 1
        elif re.search('::.* FAILED\\b', line):
            total += 1
            parts = line.strip().split('::')
            name = '::'.join(parts) if len(parts) >= 2 else line.strip()
            failures.append({'name': name, 'message': line.strip()})
        elif re.search('::.* ERROR\\b', line):
            total += 1
            parts = line.strip().split('::')
            name = '::'.join(parts) if len(parts) >= 2 else line.strip()
            failures.append({'name': name, 'message': line.strip()})
    if total == 0:
        error_count = re.search('(\\d+) error', proc.stdout)
        if error_count:
            total = int(error_count.group(1))
            failures.append({'name': 'collection_error', 'message': proc.stdout[-500:]})
    pass_rate = passed_count / total if total > 0 else 0.0
    all_passed = proc.returncode == 0 and total > 0 and (passed_count == total)
    return (all_passed, total, failures, pass_rate)


def run_unit_tests(code: str, test_code: str) -> dict:
    """Executes pytest on test_code against code in an isolated subprocess and returns results."""
    if not code or not test_code:
        errors: list[str] = []
        if not code:
            errors.append('Empty code provided for unit testing')
        if not test_code:
            errors.append('Empty test code provided')
        return {'passed': False, 'test_count': 0, 'failures': [], 'pass_rate': 0.0, 'errors': errors}
    with tempfile.TemporaryDirectory() as tmpdir:
        code_path = os.path.join(tmpdir, 'code_under_test.py')
        test_path = os.path.join(tmpdir, 'test_generated.py')
        with open(code_path, 'w', encoding='utf-8') as f:
            f.write(code)
        with open(test_path, 'w', encoding='utf-8') as f:
            f.write(test_code)
        env = os.environ.copy()
        env['PYTHONPATH'] = (tmpdir + os.pathsep + env.get('PYTHONPATH', '')).rstrip(os.pathsep)
        passed, total, failures, pass_rate = _run_pytest_via_json(tmpdir, test_path, code_path, env)
        if total == 0:
            passed, total, failures, pass_rate = _run_pytest_direct(tmpdir, test_path, code_path, env)
    errors: list[str] = []
    if total == 0:
        errors.append('No tests were collected or executed')
    return {'passed': passed, 'test_count': total, 'failures': failures, 'pass_rate': pass_rate, 'errors': errors}


def _build_parent_map(tree: _ast.AST) -> dict:
    """Builds a mapping from every AST node to its parent node."""
    parent_map: dict = {}
    for parent in _ast.walk(tree):
        for child in _ast.iter_child_nodes(parent):
            parent_map[id(child)] = parent
    return parent_map


def _check_docstring_coverage(tree: _ast.Module, issues: list[str]) -> bool:
    """Checks that every public function, class, and method has a docstring."""
    _min_coverage: float = getattr(parameters, 'MIN_DOCSTRING_COVERAGE', MIN_DOCSTRING_COVERAGE)
    parent_map = _build_parent_map(tree)
    public_items: list[str] = []
    documented: list[str] = []
    for node in _ast.walk(tree):
        if isinstance(node, _ast.ClassDef):
            name = node.name
            if not name.startswith('_'):
                public_items.append(name)
                if _ast.get_docstring(node):
                    documented.append(name)
        elif isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
            parent = parent_map.get(id(node))
            if isinstance(parent, _ast.ClassDef):
                method_name = node.name
                if not method_name.startswith('_'):
                    public_items.append(f'{parent.name}.{method_name}')
                    if _ast.get_docstring(node):
                        documented.append(f'{parent.name}.{method_name}')
            else:
                name = node.name
                if not name.startswith('_'):
                    public_items.append(name)
                    if _ast.get_docstring(node):
                        documented.append(name)
    if not public_items:
        return True
    coverage = len(documented) / len(public_items)
    if coverage < _min_coverage:
        missing = [n for n in public_items if n not in documented]
        for name in missing:
            issues.append(f'missing docstring: {name}')
        return False
    return True


def _check_line_lengths(code: str, issues: list[str]) -> bool:
    """Checks that no line in code exceeds MAX_LINE_LENGTH characters."""
    _max_len: int = getattr(parameters, 'MAX_LINE_LENGTH', MAX_LINE_LENGTH)
    all_ok = True
    for lineno, line in enumerate(code.splitlines(), start=1):
        if len(line) > _max_len:
            issues.append(f'line {lineno} exceeds {_max_len} characters (length {len(line)})')
            all_ok = False
    return all_ok


def _cyclomatic_complexity(node: _ast.AST) -> int:
    """Computes the cyclomatic complexity of an AST node by counting decision points."""
    complexity = 1
    for child in _ast.walk(node):
        if isinstance(child, (_ast.If, _ast.While, _ast.For, _ast.AsyncFor, _ast.ExceptHandler)):
            complexity += 1
        elif isinstance(child, _ast.BoolOp):
            complexity += len(child.values) - 1
        elif isinstance(child, _ast.comprehension):
            complexity += len(child.ifs)
        elif isinstance(child, _ast.IfExp):
            complexity += 1
    return complexity


def _check_complexity(tree: _ast.Module, issues: list[str]) -> bool:
    """Checks that cyclomatic complexity per function does not exceed a configurable threshold.

    Computes a quality score as 1.0 minus the complexity-to-statement ratio.
    A higher MIN_COMPLEXITY_SCORE demands a lower complexity ratio (stricter check).
    """
    _min_score: float = getattr(parameters, 'MIN_COMPLEXITY_SCORE', MIN_COMPLEXITY_SCORE)
    all_ok = True
    for node in _ast.walk(tree):
        if isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
            if node.name.startswith('_'):
                continue
            complexity = _cyclomatic_complexity(node)
            stmt_count = sum((1 for n in _ast.walk(node) if isinstance(n, _ast.stmt)))
            max_ratio = 1.0 - _min_score
            if stmt_count > 0:
                ratio = complexity / stmt_count
            else:
                ratio = float('inf') if complexity > 1 else 0.0
            if ratio > max_ratio:
                issues.append(
                    f'high complexity in {node.name}: complexity {complexity} '
                    f'(ratio {ratio:.2f} exceeds max ratio {max_ratio:.2f}, '
                    f'threshold score {_min_score})'
                )
                all_ok = False
    return all_ok


def check_code_quality(code: str) -> dict:
    """Performs static structural quality checks on code and returns quality metrics."""
    if not code or not code.strip():
        return {'score': 0.0, 'has_docstrings': False, 'line_length_ok': False, 'complexity_ok': False, 'issues': ['empty code']}
    try:
        tree = _ast.parse(code)
    except SyntaxError as exc:
        return {'score': 0.0, 'has_docstrings': False, 'line_length_ok': False, 'complexity_ok': False, 'issues': [f'syntax error: {exc}']}
    issues: list[str] = []
    has_docstrings = _check_docstring_coverage(tree, issues)
    line_length_ok = _check_line_lengths(code, issues)
    complexity_ok = _check_complexity(tree, issues)
    checks_passed = sum([has_docstrings, line_length_ok, complexity_ok])
    score = checks_passed / 3.0
    return {'score': score, 'has_docstrings': has_docstrings, 'line_length_ok': line_length_ok, 'complexity_ok': complexity_ok, 'issues': issues}


def check_doc_consistency(doc: str, code: str) -> dict:
    """Checks whether doc references elements defined in code."""
    if not doc or not doc.strip():
        code_symbols = _extract_code_symbols(code) if code else []
        return {'consistent': False, 'score': 0.0, 'missing_in_code': [], 'missing_in_doc': code_symbols}
    if not code or not code.strip():
        doc_identifiers = _extract_doc_identifiers(doc)
        return {'consistent': False, 'score': 0.0, 'missing_in_code': doc_identifiers, 'missing_in_doc': []}
    doc_identifiers = _extract_doc_identifiers(doc)
    code_symbols = _extract_code_symbols(code)
    missing_in_code = [ident for ident in doc_identifiers if ident not in code_symbols]
    missing_in_doc = [sym for sym in code_symbols if sym not in doc_identifiers]
    total_identifiers = len(doc_identifiers) + len(code_symbols)
    if total_identifiers == 0:
        score = 0.0
    else:
        found_in_code = len(doc_identifiers) - len(missing_in_code)
        found_in_doc = len(code_symbols) - len(missing_in_doc)
        score = (found_in_code + found_in_doc) / total_identifiers
    consistent = len(missing_in_code) == 0 and len(missing_in_doc) == 0
    return {'consistent': consistent, 'score': score, 'missing_in_code': missing_in_code, 'missing_in_doc': missing_in_doc}


def _extract_doc_identifiers(doc: str) -> list[str]:
    """Extracts backtick-quoted, CamelCase, snake_case, dotted-path, and simple lowercase identifiers from documentation text."""
    identifiers: list[str] = []
    seen: set[str] = set()
    for match in re.finditer('`([A-Za-z_][A-Za-z0-9_.]*(?:\\([^)]*\\))?)`', doc):
        raw = match.group(1)
        name = raw.split('(')[0].strip()
        if name and name not in seen:
            seen.add(name)
            identifiers.append(name)
    for match in re.finditer('\\b([A-Z][A-Za-z0-9_]{2,})\\b', doc):
        name = match.group(1)
        if name not in seen and (not name.isupper()):
            seen.add(name)
            identifiers.append(name)
    for match in re.finditer('\\b([a-z][a-z0-9]*(?:_[a-z0-9]+){1,})\\b', doc):
        name = match.group(1)
        if name not in seen:
            seen.add(name)
            identifiers.append(name)
    for match in re.finditer('\\b([a-z][A-Za-z0-9]*(?:\\.[a-z][A-Za-z0-9]*){1,})\\b', doc):
        name = match.group(1)
        if name not in seen:
            seen.add(name)
            identifiers.append(name)
    _STOP_WORDS: set[str] = {
        'the', 'and', 'for', 'with', 'that', 'this', 'from', 'are', 'was', 'has',
        'have', 'not', 'but', 'can', 'all', 'its', 'each', 'into', 'also', 'then',
        'than', 'them', 'some', 'will', 'when', 'what', 'where', 'which', 'while',
        'about', 'there', 'these', 'those', 'would', 'could', 'should', 'does',
        'done', 'been', 'being', 'more', 'such', 'only', 'over', 'same', 'very',
        'just', 'like', 'after', 'before', 'between', 'both', 'during', 'through',
        'above', 'below', 'under', 'again', 'further', 'once', 'here', 'every',
        'other', 'most', 'own', 'too', 'out', 'off', 'nor', 'any', 'own', 'way',
    }
    for match in re.finditer('\\b([a-z][a-z]+)\\b', doc):
        name = match.group(1)
        if name not in seen and name not in _STOP_WORDS and (len(name) >= 3):
            seen.add(name)
            identifiers.append(name)
    return identifiers


def _extract_code_symbols(code: str) -> list[str]:
    """Extracts public function and class names defined in code."""
    try:
        tree = _ast.parse(code)
    except SyntaxError:
        return []
    symbols: list[str] = []
    for node in _ast.walk(tree):
        if isinstance(node, (_ast.FunctionDef, _ast.AsyncFunctionDef)):
            if not node.name.startswith('_'):
                symbols.append(node.name)
        elif isinstance(node, _ast.ClassDef):
            if not node.name.startswith('_'):
                symbols.append(node.name)
    return symbols


def verify_pipeline_output(output: dict) -> dict:
    """Aggregates verification results from all pipeline checks."""
    checks_executed: list[str] = []
    details: dict = {}
    failure_reasons: list[str] = []
    pass_rates: list[float] = []
    code = output.get('code', '')
    test_code = output.get('test_code', '')
    doc = output.get('doc', '')
    figures = output.get('figures', [])
    if code and test_code:
        checks_executed.append('run_unit_tests')
        test_result = run_unit_tests(code, test_code)
        details['run_unit_tests'] = test_result
        pass_rates.append(test_result.get('pass_rate', 0.0))
        if not test_result.get('passed', False):
            for failure in test_result.get('failures', []):
                failure_reasons.append('test failure: ' + failure.get('name', 'unknown'))
            for error in test_result.get('errors', []):
                failure_reasons.append('test error: ' + error)
    if code:
        checks_executed.append('check_code_quality')
        quality_result = check_code_quality(code)
        details['check_code_quality'] = quality_result
        pass_rates.append(quality_result.get('score', 0.0))
        if quality_result.get('score', 0.0) < PASS_RATE_THRESHOLD:
            for issue in quality_result.get('issues', []):
                failure_reasons.append('quality issue: ' + issue)
    if doc and code:
        checks_executed.append('check_doc_consistency')
        consistency_result = check_doc_consistency(doc, code)
        details['check_doc_consistency'] = consistency_result
        pass_rates.append(consistency_result.get('score', 0.0))
        if not consistency_result.get('consistent', False):
            for ident in consistency_result.get('missing_in_code', []):
                failure_reasons.append('missing in code: ' + ident)
            for ident in consistency_result.get('missing_in_doc', []):
                failure_reasons.append('missing in doc: ' + ident)
    if figures and isinstance(figures, list):
        checks_executed.append('check_figures')
        fig_passed = all((isinstance(f, dict) and f.get('path') for f in figures))
        fig_rate = 1.0 if fig_passed else 0.0
        details['check_figures'] = {'passed': fig_passed, 'figure_count': len(figures)}
        pass_rates.append(fig_rate)
        if not fig_passed:
            failure_reasons.append('figures validation failed')
    if not checks_executed:
        return {'passed': False, 'verification_pass_rate': 0.0, 'checks_executed': [], 'details': {}, 'failure_reasons': ['no verifiable content provided']}
    verification_pass_rate = sum(pass_rates) / len(pass_rates) if pass_rates else 0.0
    passed = verification_pass_rate >= PASS_RATE_THRESHOLD
    return {'passed': passed, 'verification_pass_rate': verification_pass_rate, 'checks_executed': checks_executed, 'details': details, 'failure_reasons': failure_reasons}
