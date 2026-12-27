"""Provides qualitative and descriptive analysis of ablation variants documented in existing ADK system documentation, describing the role and expected impact of each component (hypergraph, self-evolution, harness engineering) without quantitative run data."""
from dataclasses import dataclass
from parameters import METRICS, ABLATION_VARIANTS
_ROLE_DESCRIPTIONS: dict[str, str] = {'full_system': 'Complete ADK pipeline with all architectural components active: hypergraph-driven task planning, self-evolution of rules and strategies, harness engineering for state management, tool selection, error handling, and result verification.', 'no_hypergraph': 'Variant without the hypergraph as the sole project structure representation. Task planning and dependency tracking would rely on alternative mechanisms (e.g. flat task lists or matrix-based representations). Expected impact: reduced coherence in cross-artifact dependency management and less precise task routing.', 'no_self_evolution': 'Variant without the self-evolution mechanism that adapts rules, strategies, and agent behaviours during execution. Expected impact: static rule sets lead to repeated failure patterns and inability to improve over multiple benchmark tasks.', 'no_harness_engineering': 'Variant without harness engineering (state management, tool selection, run control, error handling, verification gates). Expected impact: degraded error recovery, missing verification of intermediate artefacts, and reduced reproducibility.'}
_IMPACT_AREAS: dict[str, list[str]] = {'full_system': ['task_planning', 'dependency_management', 'rule_adaptation', 'error_recovery', 'result_verification', 'documentation_consistency'], 'no_hypergraph': ['task_planning', 'dependency_management', 'documentation_consistency'], 'no_self_evolution': ['rule_adaptation', 'repeated_failure_handling'], 'no_harness_engineering': ['state_management', 'error_recovery', 'result_verification', 'tool_selection']}
_AFFECTED_METRICS: dict[str, list[str]] = {'full_system': ['test_pass_rate', 'code_quality', 'text_consistency', 'overall_quality'], 'no_hypergraph': ['test_pass_rate', 'text_consistency', 'overall_quality'], 'no_self_evolution': ['test_pass_rate', 'code_quality', 'overall_quality'], 'no_harness_engineering': ['test_pass_rate', 'code_quality', 'text_consistency', 'overall_quality']}

@dataclass
class AblationConfig:
    """Holds the configuration for the ablation analysis: the list of variant names (sourced from parameters.ABLATION_VARIANTS) and a mapping from variant name to its qualitative analysis dictionary."""
    variants: list[str]
    analyses: dict[str, dict]

    def __init__(self, variants: list[str]) -> None:
        """Initialises AblationConfig with the given list of variant names. Populates self.analyses by calling analyze_ablation_documentation for each variant in the list. self.variants is set to the provided list. self.analyses maps each variant name to the dict returned by analyze_ablation_documentation for that variant. Raises ValueError if variants is empty."""
        if not variants:
            raise ValueError('variants list must not be empty')
        self.variants = variants
        self.analyses = {v: analyze_ablation_documentation(v) for v in variants}

    def get_analysis(self, variant_name: str) -> dict:
        """Returns the pre-computed analysis dictionary for the given variant_name. The dictionary has the same keys as the return value of analyze_ablation_documentation. Raises KeyError if variant_name is not among self.variants."""
        if variant_name not in self.variants:
            raise KeyError(f"Variant '{variant_name}' is not among the configured variants: {self.variants}")
        return self.analyses[variant_name]

    def get_all_analyses(self) -> dict[str, dict]:
        """Returns the full mapping from variant name to analysis dictionary (same structure as self.analyses). Keys are variant names from the variants list; values are the analysis dicts produced during __init__. This is a reference to the internal dict, not a copy."""
        return self.analyses

def analyze_ablation_documentation(variant_name: str) -> dict:
    """Returns a descriptive analysis dictionary for the named ablation variant based on existing ADK system documentation."""
    if variant_name not in ABLATION_VARIANTS:
        return {'variant': variant_name, 'exists': False, 'role': f"Variant '{variant_name}' is undocumented in the existing ADK system documentation.", 'affected_areas': [], 'affected_metrics': [], 'impact_direction': 'unchanged'}
    if variant_name == 'full_system':
        impact_direction = 'unchanged'
    else:
        full_areas = set(_IMPACT_AREAS.get('full_system', []))
        var_areas = set(_IMPACT_AREAS.get(variant_name, []))
        extra_areas = var_areas - full_areas
        if extra_areas:
            impact_direction = 'enhanced'
        else:
            impact_direction = 'degraded'
    return {'variant': variant_name, 'exists': True, 'role': _ROLE_DESCRIPTIONS[variant_name], 'affected_areas': _IMPACT_AREAS[variant_name], 'affected_metrics': [m for m in _AFFECTED_METRICS[variant_name] if m in METRICS], 'impact_direction': impact_direction}
