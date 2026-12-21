"""Unit tests for ablation.py – AblationConfig and analyze_ablation_documentation."""
import pytest
import parameters
from ablation import AblationConfig, analyze_ablation_documentation
_FALLBACK_VARIANTS: list[str] = ['full_system', 'no_hypergraph', 'no_self_evolution', 'no_harness_engineering']

def _variants() -> list[str]:
    """Return parameters.ABLATION_VARIANTS if non-empty, else the fallback."""
    v = parameters.ABLATION_VARIANTS
    if v:
        return list(v)
    return list(_FALLBACK_VARIANTS)

class TestAblationConfigInit:
    """Tests for AblationConfig.__init__."""

    def test_raises_value_error_on_empty_variants(self) -> None:
        with pytest.raises(ValueError):
            AblationConfig(variants=[])

    def test_variants_stored(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        assert cfg.variants == variants

    def test_analyses_populated_for_every_variant(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        assert set(cfg.analyses.keys()) == set(variants)

    def test_analyses_values_are_dicts(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        for value in cfg.analyses.values():
            assert isinstance(value, dict)

    def test_analyses_match_analyze_function(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        for v in variants:
            assert cfg.analyses[v] == analyze_ablation_documentation(v)

class TestAblationConfigGetAnalysis:
    """Tests for AblationConfig.get_analysis."""

    def test_returns_dict_for_known_variant(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        result = cfg.get_analysis(variants[0])
        assert isinstance(result, dict)

    def test_returns_same_as_analyses_attr(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        v = variants[0]
        assert cfg.get_analysis(v) == cfg.analyses[v]

    def test_raises_key_error_for_unknown_variant(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        with pytest.raises(KeyError):
            cfg.get_analysis('nonexistent_variant_xyz')

class TestAblationConfigGetAllAnalyses:
    """Tests for AblationConfig.get_all_analyses."""

    def test_returns_all_variant_keys(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        result = cfg.get_all_analyses()
        assert set(result.keys()) == set(variants)

    def test_returns_reference_not_copy(self) -> None:
        variants = _variants()
        cfg = AblationConfig(variants=variants)
        assert cfg.get_all_analyses() is cfg.analyses

class TestAnalyzeAblationDocumentation:
    """Tests for analyze_ablation_documentation."""

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_returned_dict_has_all_required_keys(self, variant: str) -> None:
        result = analyze_ablation_documentation(variant)
        expected_keys = {'variant', 'exists', 'role', 'affected_areas', 'affected_metrics', 'impact_direction'}
        assert set(result.keys()) == expected_keys

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_variant_field_matches_input(self, variant: str) -> None:
        result = analyze_ablation_documentation(variant)
        assert result['variant'] == variant

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_exists_matches_parameters_ablation_variants(self, variant: str) -> None:
        """exists is True iff variant_name is in parameters.ABLATION_VARIANTS."""
        result = analyze_ablation_documentation(variant)
        expected = variant in parameters.ABLATION_VARIANTS
        assert result['exists'] is expected

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_role_is_nonempty_string(self, variant: str) -> None:
        result = analyze_ablation_documentation(variant)
        assert isinstance(result['role'], str)
        assert len(result['role']) > 0

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_affected_areas_is_list_of_strings(self, variant: str) -> None:
        result = analyze_ablation_documentation(variant)
        assert isinstance(result['affected_areas'], list)
        assert all((isinstance(a, str) for a in result['affected_areas']))

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_affected_metrics_is_list_of_strings(self, variant: str) -> None:
        result = analyze_ablation_documentation(variant)
        assert isinstance(result['affected_metrics'], list)
        assert all((isinstance(m, str) for m in result['affected_metrics']))

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_affected_metrics_drawn_from_parameters(self, variant: str) -> None:
        result = analyze_ablation_documentation(variant)
        if parameters.METRICS:
            assert all((m in parameters.METRICS for m in result['affected_metrics']))

    @pytest.mark.parametrize('variant', _FALLBACK_VARIANTS)
    def test_impact_direction_valid_value(self, variant: str) -> None:
        result = analyze_ablation_documentation(variant)
        assert result['impact_direction'] in ('degraded', 'unchanged', 'enhanced')

    def test_full_system_impact_unchanged(self) -> None:
        result = analyze_ablation_documentation('full_system')
        assert result['impact_direction'] == 'unchanged'

    def test_nonfull_variant_impact_not_unchanged(self) -> None:
        for v in _variants():
            if v != 'full_system':
                assert analyze_ablation_documentation(v)['impact_direction'] != 'unchanged'

    def test_unknown_variant_exists_false(self) -> None:
        result = analyze_ablation_documentation('totally_unknown_variant')
        assert result['exists'] is False

    def test_unknown_variant_has_empty_areas_and_metrics(self) -> None:
        result = analyze_ablation_documentation('totally_unknown_variant')
        assert result['affected_areas'] == []
        assert result['affected_metrics'] == []

    def test_unknown_variant_impact_unchanged(self) -> None:
        result = analyze_ablation_documentation('totally_unknown_variant')
        assert result['impact_direction'] == 'unchanged'

    def test_known_variants_have_different_impact_areas(self) -> None:
        """Different ablation variants must not share the same affected_areas list."""
        areas = [tuple(analyze_ablation_documentation(v)['affected_areas']) for v in _variants()]
        assert len(set(areas)) == len(areas)
