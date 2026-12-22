"""Builds structured prompts from templates, injects context windows, and applies prompt engineering techniques including role assignment, chain-of-thought scaffolding, and output format constraints for the automation pipeline."""
from datetime import datetime, timezone
from typing import Any
from parameters import CONTEXT_WINDOW, STAGES
DEFAULT_ROLE: str = 'system'
DEFAULT_OUTPUT_FORMAT: str = 'structured_text'
DEFAULT_CHARS_PER_TOKEN: int = 4
DEFAULT_COVERAGE_RATIO: float = 0.9
STAGE_ROLE_TEMPLATES: dict[str, str] = {'planning': 'You are a project planning assistant. Break down requirements into actionable steps.', 'prompt_building': 'You are a prompt engineering specialist. Construct effective prompts for downstream tasks.', 'content_generation': 'You are an expert code and academic text generator. Produce high-quality, well-structured output.', 'verification': 'You are a verification assistant. Analyze outputs for correctness and consistency.', 'figure_creation': 'You are a data visualization specialist. Create clear, informative figures with accurate captions.', 'feedback_integration': 'You are a feedback integration specialist. Analyze feedback and determine targeted improvements.'}
STAGE_COT_TEMPLATES: dict[str, str] = {'planning': 'Think step by step: first identify the goal, then decompose into sub-tasks, then order by dependencies.', 'prompt_building': 'Think step by step: first identify the target audience and task, then select techniques, then compose the prompt.', 'content_generation': 'Think step by step: first outline the structure, then draft each section, then review for completeness and coherence.', 'verification': 'Think step by step: first check syntax, then verify semantics, then assess consistency with the specification.', 'figure_creation': 'Think step by step: first identify the data structure, then choose the chart type, then render and caption.', 'feedback_integration': 'Think step by step: first categorize each feedback item, then map to affected artifacts, then plan changes.'}
STAGE_FORMAT_CONSTRAINTS: dict[str, str] = {'planning': 'Output a JSON object with keys: steps (list of strings), dependencies (list of pairs).', 'prompt_building': 'Output a JSON object with keys: system_prompt (str), user_prompt (str), constraints (list of str).', 'content_generation': 'Output the requested content as valid code or well-structured academic text with proper formatting.', 'verification': 'Output a JSON object with keys: passed (bool), issues (list of str), score (float in 0-1).', 'figure_creation': 'Output a JSON object with keys: figure_path (str), caption (str), source (str).', 'feedback_integration': 'Output a JSON object with keys: changes (list of dicts with keys target and action), priority (str).'}

class PromptBuilder:
    """Constructs structured prompts by combining role assignment, context injection, chain-of-thought scaffolding, and output format constraints for a given pipeline stage, and manages context window budgets."""
    templates: dict[str, dict[str, str]]
    default_role: str = DEFAULT_ROLE
    default_format: str = DEFAULT_OUTPUT_FORMAT

    def build(self, stage_type: str, context: dict[str, str], constraints: list[str]) -> dict[str, Any]:
        """Builds a structured prompt for the given pipeline stage.

    Args:
        stage_type: The pipeline stage identifier.
        context: Context dictionary with task information.
        constraints: List of additional constraints to apply.

    Returns:
        A dictionary containing messages, stage_type, role, context, constraints, format, and metadata.
    """
        if stage_type not in STAGES:
            raise ValueError(f'Unknown stage_type: {stage_type!r}. Must be one of {STAGES}.')
        role_content = STAGE_ROLE_TEMPLATES.get(stage_type, 'You are a helpful assistant working on the {stage_type} stage.'.format(stage_type=stage_type))
        cot_preamble = STAGE_COT_TEMPLATES.get(stage_type, 'Think step by step about the task and produce a well-structured response.')
        format_directive = STAGE_FORMAT_CONSTRAINTS.get(stage_type, self.default_format)
        user_parts: list[str] = []
        user_parts.append(f'[Reasoning Instructions]\n{cot_preamble}')
        task_desc = context.get('task', '')
        if task_desc:
            user_parts.append(f'[Task]\n{task_desc}')
        style = context.get('style', '')
        if style:
            user_parts.append(f'[Style]\nApply a {style} writing style.')
        prior_output = context.get('prior_output', '')
        if prior_output:
            user_parts.append(f'[Prior Output]\n{prior_output}')
        known_keys = {'task', 'style', 'prior_output'}
        for key, value in context.items():
            if key not in known_keys and value:
                user_parts.append(f'[{key}]\n{value}')
        if constraints:
            user_parts.append('[Constraints]\n' + '\n'.join((f'- {c}' for c in constraints)))
        user_parts.append(f'[Output Format]\n{format_directive}')
        user_content = '\n\n'.join(user_parts)
        messages: list[dict[str, str]] = [{'role': self.default_role, 'content': role_content}, {'role': 'user', 'content': user_content}]
        return {'messages': messages, 'stage_type': stage_type, 'role': self.default_role, 'context': dict(context), 'constraints': list(constraints), 'format': format_directive, 'metadata': {'timestamp': datetime.now(timezone.utc).isoformat()}}

    def apply_context_window(self, raw_messages: list[dict[str, str]], budget: int=CONTEXT_WINDOW) -> list[dict[str, str]]:
        """Selects and trims messages to fit within the token budget.

        Args:
            raw_messages: List of message dicts with 'role' and 'content' keys.
            budget: Maximum number of tokens allowed.

        Returns:
            A list of message dicts trimmed to fit within budget * DEFAULT_CHARS_PER_TOKEN characters.
        """
        _TRUNCATION_MARKER: str = '...'
        if not raw_messages:
            return []
        effective_char_budget: int = budget * DEFAULT_CHARS_PER_TOKEN
        system_msgs: list[dict[str, str]] = [m for m in raw_messages if m.get('role') == 'system']
        non_system_msgs: list[dict[str, str]] = [m for m in raw_messages if m.get('role') != 'system']
        system_char_count: int = sum((len(m.get('content', '')) for m in system_msgs))
        if system_char_count > effective_char_budget:
            remaining: int = effective_char_budget
            truncated_system: list[dict[str, str]] = []
            for msg in system_msgs:
                if remaining <= 0:
                    break
                content_len: int = len(msg.get('content', ''))
                if remaining >= content_len:
                    truncated_system.append({'role': msg.get('role', ''), 'content': msg.get('content', '')})
                    remaining -= content_len
                else:
                    trunc_len: int = max(0, remaining - len(_TRUNCATION_MARKER))
                    truncated_content: str = msg.get('content', '')[:trunc_len] + _TRUNCATION_MARKER
                    truncated_system.append({'role': msg.get('role', ''), 'content': truncated_content})
                    remaining = 0
            return truncated_system
        remaining_budget: int = effective_char_budget - system_char_count
        non_system_msgs_reversed: list[dict[str, str]] = list(reversed(non_system_msgs))
        selected_non_system: list[dict[str, str]] = []
        for msg in non_system_msgs_reversed:
            content_len: int = len(msg.get('content', ''))
            if remaining_budget >= content_len:
                selected_non_system.append({'role': msg.get('role', ''), 'content': msg.get('content', '')})
                remaining_budget -= content_len
            elif remaining_budget > 0:
                trunc_len: int = max(0, remaining_budget - len(_TRUNCATION_MARKER))
                truncated_content: str = msg.get('content', '')[:trunc_len] + _TRUNCATION_MARKER
                selected_non_system.append({'role': msg.get('role', ''), 'content': truncated_content})
                remaining_budget = 0
            else:
                break
        selected_non_system_chrono: list[dict[str, str]] = list(reversed(selected_non_system))
        result: list[dict[str, str]] = system_msgs + selected_non_system_chrono
        return result
