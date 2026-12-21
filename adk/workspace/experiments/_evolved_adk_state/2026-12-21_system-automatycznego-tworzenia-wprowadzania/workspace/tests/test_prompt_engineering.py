import pytest
from prompt_engineering import PromptBuilder, DEFAULT_ROLE, DEFAULT_OUTPUT_FORMAT, DEFAULT_CHARS_PER_TOKEN, DEFAULT_COVERAGE_RATIO, STAGE_ROLE_TEMPLATES, STAGE_COT_TEMPLATES, STAGE_FORMAT_CONSTRAINTS
from parameters import CONTEXT_WINDOW, STAGES

class TestPromptBuilderAttributes:

    def test_default_role_is_system(self):
        builder = PromptBuilder()
        assert builder.default_role == DEFAULT_ROLE
        assert builder.default_role == 'system'

    def test_default_format_is_structured_text(self):
        builder = PromptBuilder()
        assert builder.default_format == DEFAULT_OUTPUT_FORMAT
        assert builder.default_format == 'structured_text'

    def test_default_coverage_matches_parameter(self):
        assert DEFAULT_COVERAGE_RATIO == 0.9
        assert isinstance(DEFAULT_COVERAGE_RATIO, float)

    def test_build_returns_nonempty_dict(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='planning', context={'topic': 'database design'}, constraints=['use PostgreSQL'])
        assert isinstance(result, dict)
        assert len(result) > 0

    def test_templates_have_stage_keys(self):
        builder = PromptBuilder()
        for stage in STAGES:
            result = builder.build(stage_type=stage, context={'info': 'test'}, constraints=['be concise'])
            assert isinstance(result, dict)


def test_stage_role_templates_keys_match_stages():
    assert set(STAGE_ROLE_TEMPLATES.keys()) == set(STAGES)


def test_stage_cot_templates_keys_match_stages():
    assert set(STAGE_COT_TEMPLATES.keys()) == set(STAGES)


def test_stage_format_constraints_keys_match_stages():
    assert set(STAGE_FORMAT_CONSTRAINTS.keys()) == set(STAGES)


class TestPromptBuilderBuild:

    def test_build_returns_dict(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='planning', context={'topic': 'database design'}, constraints=['use PostgreSQL'])
        assert isinstance(result, dict)

    def test_build_result_contains_key_fields(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='planning', context={'topic': 'API design'}, constraints=['follow REST'])
        assert 'role' in result
        assert 'messages' in result
        assert 'stage_type' in result
        assert 'constraints' in result

    def test_build_role_matches_default(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='verification', context={'item': 'code snippet'}, constraints=['check syntax'])
        assert result['role'] == DEFAULT_ROLE

    def test_build_stage_matches_input(self):
        builder = PromptBuilder()
        for stage in STAGES:
            result = builder.build(stage_type=stage, context={'info': 'test'}, constraints=['be concise'])
            assert result['stage_type'] == stage

    def test_build_includes_role_template_content(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='content_generation', context={'task': 'write introduction'}, constraints=['academic tone'])
        messages = result['messages']
        system_msg = messages[0]
        assert isinstance(system_msg['content'], str)
        assert len(system_msg['content']) > 0
        expected_fragment = STAGE_ROLE_TEMPLATES['content_generation'][:30]
        assert expected_fragment in system_msg['content']

    def test_build_includes_cot_scaffold(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='planning', context={'goal': 'deploy app'}, constraints=['minimize downtime'])
        messages = result['messages']
        full_text = ' '.join((m['content'] for m in messages))
        cot_text = STAGE_COT_TEMPLATES['planning'][:30]
        assert cot_text in full_text

    def test_build_includes_format_constraint(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='verification', context={'target': 'output file'}, constraints=['must pass lint'])
        messages = result['messages']
        user_content = messages[1]['content']
        fmt_text = STAGE_FORMAT_CONSTRAINTS['verification'][:30]
        assert fmt_text in user_content

    def test_build_incorporates_context(self):
        builder = PromptBuilder()
        unique_context_value = 'UNIQUE_CONTEXT_TOKEN_42'
        result = builder.build(stage_type='prompt_building', context={'key': unique_context_value}, constraints=['none'])
        assert 'context' in result
        assert result['context']['key'] == unique_context_value

    def test_build_incorporates_constraints(self):
        builder = PromptBuilder()
        unique_constraint = 'UNIQUE_CONSTRAINT_XYZ'
        result = builder.build(stage_type='figure_creation', context={'data': 'sales'}, constraints=[unique_constraint])
        full_text = ' '.join((m['content'] for m in result['messages'])) + str(result.get('constraints', []))
        assert unique_constraint in full_text

    def test_build_with_empty_context(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='feedback_integration', context={}, constraints=['be brief'])
        assert isinstance(result, dict)
        assert 'messages' in result
        assert isinstance(result['messages'], list)

    def test_build_with_empty_constraints(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='planning', context={'task': 'plan sprint'}, constraints=[])
        assert isinstance(result, dict)
        assert 'messages' in result

    def test_build_system_prompt_is_nonempty_string(self):
        builder = PromptBuilder()
        for stage in STAGES:
            result = builder.build(stage_type=stage, context={'x': 'y'}, constraints=['c'])
            messages = result['messages']
            assert isinstance(messages[0]['content'], str)
            assert len(messages[0]['content']) > 0

    def test_build_user_prompt_is_nonempty_string(self):
        builder = PromptBuilder()
        for stage in STAGES:
            result = builder.build(stage_type=stage, context={'data': 'sample'}, constraints=['limit'])
            messages = result['messages']
            non_system = [m for m in messages if m['role'] != 'system']
            assert len(non_system) > 0
            for msg in non_system:
                assert isinstance(msg['content'], str)
                assert len(msg['content']) > 0

    def test_build_constraints_is_list(self):
        builder = PromptBuilder()
        result = builder.build(stage_type='content_generation', context={'section': 'methods'}, constraints=['use LaTeX', 'cite sources'])
        assert isinstance(result['constraints'], list)
        assert len(result['constraints']) == 2

    def test_build_invalid_stage_raises_key_error(self):
        builder = PromptBuilder()
        with pytest.raises((KeyError, ValueError)):
            builder.build(stage_type='nonexistent_stage', context={'x': 'y'}, constraints=['c'])


class TestPromptBuilderApplyContextWindow:

    def test_apply_context_window_returns_list(self):
        builder = PromptBuilder()
        messages = [{'role': 'system', 'content': 'You are a helpful assistant.'}, {'role': 'user', 'content': 'Hello, how are you?'}, {'role': 'assistant', 'content': 'I am doing well, thank you!'}]
        result = builder.apply_context_window(messages)
        assert isinstance(result, list)

    def test_apply_context_window_preserves_all_when_under_budget(self):
        builder = PromptBuilder()
        messages = [{'role': 'system', 'content': 'Short system prompt.'}, {'role': 'user', 'content': 'Short user message.'}]
        budget = 10000
        result = builder.apply_context_window(messages, budget=budget)
        assert len(result) == len(messages)

    def test_apply_context_window_trims_when_over_budget(self):
        builder = PromptBuilder()
        long_content = 'x' * 5000
        messages = [{'role': 'system', 'content': long_content}, {'role': 'user', 'content': long_content}, {'role': 'assistant', 'content': long_content}, {'role': 'user', 'content': long_content}]
        budget = 1
        result = builder.apply_context_window(messages, budget=budget)
        assert len(result) < len(messages)

    def test_apply_context_window_total_chars_within_budget(self):
        builder = PromptBuilder()
        messages = [{'role': 'system', 'content': 'a' * 3000}, {'role': 'user', 'content': 'b' * 3000}, {'role': 'assistant', 'content': 'c' * 3000}]
        budget = 10
        max_chars = budget * DEFAULT_CHARS_PER_TOKEN
        result = builder.apply_context_window(messages, budget=budget)
        total_chars = sum((len(m['content']) for m in result))
        assert total_chars <= max_chars

    def test_apply_context_window_preserves_message_structure(self):
        builder = PromptBuilder()
        messages = [{'role': 'system', 'content': 'System msg.'}, {'role': 'user', 'content': 'User msg.'}]
        result = builder.apply_context_window(messages, budget=10000)
        for msg in result:
            assert isinstance(msg, dict)
            assert 'role' in msg
            assert 'content' in msg
            assert isinstance(msg['role'], str)
            assert isinstance(msg['content'], str)

    def test_apply_context_window_keeps_system_message_first(self):
        builder = PromptBuilder()
        long_content = 'z' * 5000
        messages = [{'role': 'system', 'content': 'Important system instruction.'}, {'role': 'user', 'content': long_content}, {'role': 'assistant', 'content': long_content}, {'role': 'user', 'content': 'Final question.'}]
        budget = 1
        result = builder.apply_context_window(messages, budget=budget)
        if len(result) > 0:
            assert result[0]['role'] == 'system'

    def test_apply_context_window_empty_list(self):
        builder = PromptBuilder()
        result = builder.apply_context_window([], budget=100)
        assert result == []

    def test_apply_context_window_uses_default_budget(self):
        builder = PromptBuilder()
        messages = [{'role': 'system', 'content': 'a' * 100}, {'role': 'user', 'content': 'b' * 100}]
        result_default = builder.apply_context_window(messages)
        result_explicit = builder.apply_context_window(messages, budget=CONTEXT_WINDOW)
        assert len(result_default) == len(result_explicit)

    def test_apply_context_window_does_not_exceed_budget_chars(self):
        builder = PromptBuilder()
        messages = []
        for i in range(10):
            messages.append({'role': 'user', 'content': f'Message {i}: ' + 'lo' * 500})
        budget = 5
        max_chars = budget * DEFAULT_CHARS_PER_TOKEN
        result = builder.apply_context_window(messages, budget=budget)
        total_chars = sum((len(m['content']) for m in result))
        assert total_chars <= max_chars
        assert len(result) > 0
        non_system_contents = [m['content'] for m in result if m['role'] != 'system']
        if non_system_contents:
            has_truncation = any('...' in c for c in non_system_contents)
            assert has_truncation, "Expected at least one truncated message containing '...' marker"
