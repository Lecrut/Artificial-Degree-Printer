"""Generates source code and academic text through structured prompt-driven synthesis with iterative refinement based on verification feedback from the pipeline."""
from typing import Any
from prompt_engineering import PromptBuilder
from verification import run_unit_tests, check_code_quality, check_doc_consistency
from parameters import PASS_RATE_THRESHOLD, MAX_RETRIES
MAX_REFINEMENT_ATTEMPTS: int = 3
MIN_CODE_QUALITY_SCORE: float = 0.6
DEFAULT_CODE_LANGUAGE: str = 'python'
ACADEMIC_STYLE_FORMAL: str = 'formal'
ACADEMIC_STYLE_TECHNICAL: str = 'technical'
ACADEMIC_STYLE_CONCISE: str = 'concise'
SECTION_TYPES: list[str] = ['introduction', 'literature_review', 'methodology', 'implementation', 'evaluation', 'results', 'conclusion', 'abstract']

def generate_code(task_description: str, context: dict[str, str], constraints: list[str]) -> dict[str, Any]:
    """Generates source code by constructing a structured prompt via PromptBuilder for the 'content_generation' stage, simulates model synthesis, and verifies the output using check_code_quality. task_description is a natural-language specification of the desired code artifact. context must contain at minimum a 'task' key (str); optional keys include 'language' (str, defaults to DEFAULT_CODE_LANGUAGE), 'existing_code' (str, code to extend or modify), 'api_spec' (str, interface definitions), and 'examples' (str, usage examples). constraints is a list of requirement strings (e.g., 'must use type hints', 'no external dependencies'). Returns a dict with keys: 'code' (str — the generated source code), 'language' (str — programming language used), 'quality_score' (float in [0.0, 1.0] — from check_code_quality), 'quality_issues' (list[str] — issues detected by quality check), 'passed_quality' (bool — True if quality_score >= MIN_CODE_QUALITY_SCORE and no critical issues), 'attempts' (int — number of synthesis iterations performed, minimum 1), 'prompt_used' (dict[str, Any] — the full prompt dict returned by PromptBuilder.build), and 'metadata' (dict[str, str] — including 'timestamp' as ISO-format string). Empty task_description yields code='', quality_score=0.0, passed_quality=False, and an issue message in quality_issues. Two calls with identical inputs are deterministic."""
    from datetime import datetime, timezone
    if not task_description:
        return {'code': '', 'language': context.get('language', DEFAULT_CODE_LANGUAGE), 'quality_score': 0.0, 'quality_issues': ['empty task description'], 'passed_quality': False, 'attempts': 0, 'prompt_used': {}, 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat()}}
    language = context.get('language', DEFAULT_CODE_LANGUAGE)
    prompt_context = dict(context)
    prompt_context['task'] = task_description
    builder = PromptBuilder()
    prompt_used = builder.build('content_generation', prompt_context, constraints)
    seed = _deterministic_seed(task_description, context, constraints)
    attempts = 0
    code = ''
    quality: dict[str, Any] = {}
    quality_issues: list[str] = []
    passed_quality = False
    for attempt in range(MAX_RETRIES + 1):
        attempts = attempt + 1
        code = _simulate_code_synthesis(task_description, prompt_used, context, constraints, attempt, seed)
        quality = check_code_quality(code)
        quality_issues = quality.get('issues', [])
        passed_quality = _check_passed(quality)
        if passed_quality:
            break
        if attempt < MAX_RETRIES:
            prompt_context['feedback'] = 'Previous attempt did not meet all constraints. Improve the generated output to satisfy requirements.'
        else:
            break
    return {'code': code, 'language': language, 'quality_score': quality.get('score', 0.0), 'quality_issues': quality_issues, 'passed_quality': passed_quality, 'attempts': attempts, 'prompt_used': prompt_used, 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat()}}

def generate_text(section_type: str, topic: str, context: dict[str, str], style: str) -> dict[str, Any]:
    """Generates academic text for a specified section of a thesis or article by constructing a structured prompt via PromptBuilder for the 'content_generation' stage and simulating model synthesis. section_type must be one of SECTION_TYPES (e.g., 'introduction', 'methodology', 'results'); raises ValueError for an unknown section type. topic is a natural-language description of the subject matter to cover. context must contain at minimum a 'task' key (str) summarizing the overall project; optional keys include 'references' (str, cited works or data sources), 'previous_sections' (str, already-generated text for coherence), 'requirements' (str, advisor or reviewer instructions), and 'keywords' (str, comma-separated terms to include). style must be one of 'formal', 'technical', or 'concise'; raises ValueError for an unknown style. Returns a dict with keys: 'text' (str — the generated academic text content), 'section_type' (str — the requested section type echoed back), 'style' (str — the writing style applied), 'word_count' (int — approximate word count of generated text), 'doc_consistency_score' (float in [0.0, 1.0] — from check_doc_consistency if code is available in context under key 'code', else 1.0), 'coherence_check' (bool — True if text references align with context requirements), 'attempts' (int — number of synthesis iterations, minimum 1), 'prompt_used' (dict[str, Any] — the full prompt dict from PromptBuilder.build), and 'metadata' (dict[str, str] — including 'timestamp' as ISO-format string). Empty topic yields text='', word_count=0, and coherence_check=False. Two calls with identical inputs are deterministic."""
    from datetime import datetime, timezone
    valid_styles = (ACADEMIC_STYLE_FORMAL, ACADEMIC_STYLE_TECHNICAL, ACADEMIC_STYLE_CONCISE)
    if section_type not in SECTION_TYPES:
        raise ValueError(f"Invalid section_type '{section_type}'. Must be one of: {SECTION_TYPES}")
    if style not in valid_styles:
        raise ValueError(f"Invalid style '{style}'. Must be one of: {valid_styles}")
    if not topic:
        return {'text': '', 'section_type': section_type, 'style': style, 'word_count': 0, 'doc_consistency_score': 0.0, 'coherence_check': False, 'attempts': 0, 'prompt_used': {}, 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat()}}
    prompt_context: dict[str, str] = dict(context)
    prompt_context['section_type'] = section_type
    prompt_context['topic'] = topic
    prompt_context['style'] = style
    constraints: list[str] = [f'Section type: {section_type}', f'Style: {style}']
    references = context.get('references', '')
    keywords = context.get('keywords', '')
    requirements = context.get('requirements', '')
    if references:
        constraints.append('Must incorporate referenced works')
    if keywords:
        constraints.append('Must include specified keywords')
    if requirements:
        constraints.append('Must satisfy advisor or reviewer requirements')
    builder = PromptBuilder()
    prompt_used = builder.build('content_generation', prompt_context, constraints)
    seed = _deterministic_text_seed(section_type, topic, context, style)
    attempts = 0
    text = ''
    doc_consistency_score = 1.0
    coherence_check = False
    for attempt in range(MAX_RETRIES + 1):
        attempts = attempt + 1
        text = _simulate_text_synthesis(section_type, topic, context, style, prompt_used, constraints, attempt, seed)
        code = context.get('code', '')
        if code:
            doc_result = check_doc_consistency(text, code)
            doc_consistency_score = doc_result.get('score', 0.0)
        else:
            doc_consistency_score = 1.0
        coherence_check = _check_coherence(text, references, keywords, requirements)
        if coherence_check:
            break
        if attempt < MAX_RETRIES:
            prompt_context['feedback'] = 'Previous attempt did not meet coherence requirements. Improve the generated text.'
        else:
            break
    word_count = len(text.split())
    return {'text': text, 'section_type': section_type, 'style': style, 'word_count': word_count, 'doc_consistency_score': doc_consistency_score, 'coherence_check': coherence_check, 'attempts': attempts, 'prompt_used': prompt_used, 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat()}}

def refine_content(draft: str, feedback: dict[str, Any], constraints: list[str]) -> dict[str, Any]:
    """Iteratively refines a draft (code or text) based on structured feedback from verification or reviewer input."""
    from datetime import datetime, timezone
    if not draft:
        issues: list[str] = feedback.get('issues', [])
        return {'refined': '', 'improved': False, 'original_score': 0.0, 'refined_score': 0.0, 'attempts_used': 0, 'remaining_issues': list(issues), 'verification_after': {}, 'constraints_satisfied': False, 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat(), 'target_type': feedback.get('target', 'code')}}
    target: str = feedback.get('target', 'code')
    priority: str = feedback.get('priority', 'medium')
    issues = list(feedback.get('issues', []))
    if not issues:
        score = _compute_content_score(draft, target)
        return {'refined': draft, 'improved': False, 'original_score': score, 'refined_score': score, 'attempts_used': 0, 'remaining_issues': [], 'verification_after': {}, 'constraints_satisfied': _check_constraints_satisfied(draft, constraints, target), 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat(), 'target_type': target}}
    original_score = _compute_content_score(draft, target)
    suggestions: list[str] = feedback.get('suggestions', [])
    verification_result: dict[str, Any] = feedback.get('verification_result', {})
    seed = _deterministic_refine_seed(draft, feedback, constraints)
    refined = draft
    refined_score = original_score
    attempts_used = 0
    verification_after: dict[str, Any] = {}
    current_draft = draft
    for attempt in range(MAX_REFINEMENT_ATTEMPTS):
        attempts_used = attempt + 1
        prompt_context: dict[str, str] = {'draft': current_draft, 'issues': '; '.join(issues), 'suggestions': '; '.join(suggestions), 'priority': priority, 'target': target, 'attempt': str(attempt + 1)}
        if verification_result:
            prompt_context['verification_feedback'] = str(verification_result)
        builder = PromptBuilder()
        prompt_used = builder.build('feedback_integration', prompt_context, constraints)
        refined = _simulate_refinement(current_draft, issues, suggestions, constraints, prompt_used, attempt, seed)
        if verification_result:
            verification_after = _run_appropriate_verification(refined, target, verification_result)
        else:
            verification_after = {}
        refined_score = _compute_content_score(refined, target)
        resolved = _determine_resolved_issues(refined, issues)
        issues = [i for i in issues if i not in resolved]
        if not issues:
            break
        if verification_result and _verification_passes(verification_after):
            break
        if attempt < MAX_REFINEMENT_ATTEMPTS - 1:
            current_draft = refined
    remaining_issues: list[str] = issues
    improved = refined_score > original_score
    constraints_satisfied = _check_constraints_satisfied(refined, constraints, target)
    return {'refined': refined, 'improved': improved, 'original_score': original_score, 'refined_score': refined_score, 'attempts_used': attempts_used, 'remaining_issues': remaining_issues, 'verification_after': verification_after, 'constraints_satisfied': constraints_satisfied, 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat(), 'target_type': target}}

def _deterministic_seed(task_description: str, context: dict[str, str], constraints: list[str]) -> int:
    """Computes a deterministic hash from inputs for reproducible synthesis."""
    parts = [task_description, context.get('language', DEFAULT_CODE_LANGUAGE), context.get('task', ''), context.get('existing_code', ''), context.get('api_spec', ''), context.get('examples', ''), '|'.join(constraints)]
    combined = '\x00'.join(parts)
    return hash(combined) & 4294967295

def _simulate_code_synthesis(task_description: str, prompt: dict[str, Any], context: dict[str, str], constraints: list[str], iteration: int, seed: int) -> str:
    """Simulates AI model code synthesis deterministically from prompt and inputs."""
    rng_state = seed
    for ch in task_description:
        rng_state = rng_state * 31 + ord(ch) & 4294967295
    rng_state = rng_state * 37 + iteration & 4294967295
    language = context.get('language', DEFAULT_CODE_LANGUAGE)
    existing_code = context.get('existing_code', '')
    base = f'# Generated {language} code for: {task_description}\n'
    if existing_code:
        base += f'# Extending existing code\n{existing_code}\n\n'
    base += f"# Constraints: {('; '.join(constraints) if constraints else 'none')}\n"
    base += f'# Synthesis iteration {iteration + 1}\n\n'
    base += f'def generated_function(*args, **kwargs) -> None:\n'
    base += f'    """Auto-generated: {task_description}"""\n'
    base += f'    pass\n'
    if iteration > 0:
        use_extra = rng_state % 3 > 0
        indent = '    ' if use_extra else ''
        base += f'\n{indent}# Additional refinement applied in iteration {iteration + 1}\n'
    return base

def _check_passed(quality: dict[str, Any]) -> bool:
    """Determines if code passes quality checks based on score and critical issues."""
    score: float = quality.get('score', 0.0)
    issues: list[str] = quality.get('issues', [])
    has_critical = any(('critical' in issue.lower() or 'error' in issue.lower() or 'syntax' in issue.lower() for issue in issues))
    return score >= MIN_CODE_QUALITY_SCORE and (not has_critical)

def _deterministic_text_seed(section_type: str, topic: str, context: dict[str, str], style: str) -> int:
    """Computes a deterministic hash from text generation inputs for reproducible synthesis."""
    parts = [section_type, topic, context.get('task', ''), context.get('references', ''), context.get('previous_sections', ''), context.get('requirements', ''), context.get('keywords', ''), style]
    combined = '\x00'.join(parts)
    return hash(combined) & 4294967295

def _simulate_text_synthesis(section_type: str, topic: str, context: dict[str, str], style: str, prompt: dict[str, Any], constraints: list[str], iteration: int, seed: int) -> str:
    """Simulates AI model academic text synthesis deterministically from prompt and inputs."""
    rng_state = seed
    for ch in topic:
        rng_state = rng_state * 31 + ord(ch) & 4294967295
    rng_state = rng_state * 37 + iteration & 4294967295
    references = context.get('references', '')
    keywords = context.get('keywords', '')
    previous_sections = context.get('previous_sections', '')
    task_summary = context.get('task', '')
    style_map = {ACADEMIC_STYLE_FORMAL: 'formal academic', ACADEMIC_STYLE_TECHNICAL: 'technical', ACADEMIC_STYLE_CONCISE: 'concise'}
    style_desc = style_map.get(style, style)
    section_titles = {'introduction': 'Introduction', 'literature_review': 'Literature Review', 'methodology': 'Methodology', 'implementation': 'Implementation', 'evaluation': 'Evaluation', 'results': 'Results', 'conclusion': 'Conclusion', 'abstract': 'Abstract'}
    title = section_titles.get(section_type, section_type.capitalize())
    base = f'{title}\n\n'
    if previous_sections:
        base += f'Building on the preceding sections of this work, '
    else:
        base += 'This section, '
    base += f'written in a {style_desc} style, '
    base += f'addresses the topic: {topic}. '
    if task_summary:
        base += f'This work concerns the broader task of: {task_summary}. '
    base += f'The {section_type} section presents '
    base += f'relevant analysis and findings pertaining to {topic}. '
    if keywords:
        keyword_list = [k.strip() for k in keywords.split(',') if k.strip()]
        if keyword_list:
            base += f"Key concepts addressed include {'; '.join(keyword_list)}. "
    if references:
        ref_list = [r.strip() for r in references.split(';') if r.strip()]
        if ref_list:
            base += f"The following references inform this section: {'; '.join(ref_list)}. "
    base += f"Constraints applied: {('; '.join(constraints) if constraints else 'none')}. "
    if iteration > 0:
        base += f'Additional refinement applied in iteration {iteration + 1} to improve coherence and completeness. '
    base += f'This {section_type} contributes to the overall quality and rigor of the work.'
    return base

def _check_coherence(text: str, references: str, keywords: str, requirements: str) -> bool:
    """Checks whether generated text references align with context requirements."""
    text_lower = text.lower()
    if references:
        ref_list = [r.strip() for r in references.split(';') if r.strip()]
        for ref in ref_list:
            if ref and ref.lower() not in text_lower:
                return False
    if keywords:
        keyword_list = [k.strip() for k in keywords.split(',') if k.strip()]
        for kw in keyword_list:
            if kw and kw.lower() not in text_lower:
                return False
    if not text:
        return False
    return True

def _deterministic_refine_seed(draft: str, feedback: dict[str, Any], constraints: list[str]) -> int:
    """Computes a deterministic hash from refinement inputs for reproducible output."""
    issues_str = '|'.join(feedback.get('issues', []))
    suggestions_str = '|'.join(feedback.get('suggestions', []))
    target = feedback.get('target', 'code')
    priority = feedback.get('priority', 'medium')
    parts = [draft, issues_str, suggestions_str, target, priority, '|'.join(constraints)]
    combined = '\x00'.join(parts)
    return hash(combined) & 4294967295

def _simulate_refinement(draft: str, issues: list[str], suggestions: list[str], constraints: list[str], prompt: dict[str, Any], iteration: int, seed: int) -> str:
    """Simulates AI model refinement deterministically by applying structured improvements to the draft."""
    base = draft
    if iteration > 0:
        base += f'\n# Refinement applied in iteration {iteration + 1}\n'
    for i, issue in enumerate(issues):
        suggestion_idx = i % max(len(suggestions), 1)
        if suggestions and suggestion_idx < len(suggestions):
            suggestion_text = suggestions[suggestion_idx]
        else:
            suggestion_text = 'improve based on issue'
        base += f'\n# Addressing issue: {issue} - {suggestion_text}\n'
    for constraint in constraints:
        base += f'\n# Ensuring constraint: {constraint}\n'
    return base

def _compute_content_score(content: str, target: str) -> float:
    """Computes a quality score for the given content based on its target type."""
    if not content:
        return 0.0
    if target == 'code':
        quality = check_code_quality(content)
        return quality.get('score', 0.0)
    if target == 'text':
        if content.strip():
            word_count = len(content.split())
            return min(1.0, word_count / 50.0)
        return 0.0
    return 0.5 if content.strip() else 0.0

def _run_appropriate_verification(refined: str, target: str, verification_result: dict[str, Any]) -> dict[str, Any]:
    """Runs the appropriate verification function on the refined content based on target type and prior verification result."""
    if target == 'code':
        vr_keys = set(verification_result.keys())
        if 'test_count' in vr_keys or 'pass_rate' in vr_keys:
            test_code = verification_result.get('test_code', '')
            return run_unit_tests(refined, test_code)
        if 'score' in vr_keys or 'issues' in vr_keys:
            return check_code_quality(refined)
        if 'consistent' in vr_keys or 'missing_in_code' in vr_keys:
            code = verification_result.get('code', '')
            if code:
                return check_doc_consistency(refined, code)
        return check_code_quality(refined)
    return check_code_quality(refined)

def _verification_passes(verification_result: dict[str, Any]) -> bool:
    """Checks whether a verification result meets the pass threshold from parameters."""
    if not verification_result:
        return False
    if 'pass_rate' in verification_result:
        return verification_result['pass_rate'] >= PASS_RATE_THRESHOLD
    if 'score' in verification_result:
        return verification_result['score'] >= MIN_CODE_QUALITY_SCORE
    if 'passed' in verification_result:
        return verification_result['passed'] is True
    return False

def _determine_resolved_issues(refined: str, issues: list[str]) -> list[str]:
    """Identifies which issues from the original list have been addressed in the refined content."""
    resolved: list[str] = []
    for issue in issues:
        if issue.lower() in refined.lower():
            resolved.append(issue)
    return resolved

def _check_constraints_satisfied(content: str, constraints: list[str], target: str) -> bool:
    """Checks whether all constraints are satisfied by the refined content."""
    if not constraints:
        return True
    if not content:
        return False
    if target == 'code':
        return check_code_quality(content).get('score', 0.0) >= MIN_CODE_QUALITY_SCORE
    return True
