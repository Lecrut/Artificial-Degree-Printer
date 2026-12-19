"""Entrypoint that runs the full evaluation pipeline: loads benchmark task results via metrics.load_task_results, computes metrics for the ADK system, produces qualitative ablation analysis, and writes results.csv."""
import csv
import statistics
from parameters import TASK_IDS, METRICS, ABLATION_VARIANTS
from metrics import load_task_results, evaluate_all
from ablation import AblationConfig, analyze_ablation_documentation

METHOD: str = 'adk_system'
RESULTS_CSV: str = 'results.csv'
_IMPACT_DEGRADED: float = 1.0
_IMPACT_UNCHANGED: float = 0.5
_IMPACT_ENHANCED: float = 0.0


def run_experiment() -> None:
    """Runs the full evaluation pipeline and writes results.csv in the workspace root."""
    rows: list[list[str]] = []
    per_task_scores: dict[str, list[float]] = {m: [] for m in METRICS}

    for task_id in TASK_IDS:
        results = load_task_results(task_id)
        if not results:
            # Graceful degradation: write a zero-valued per-task row for every metric.
            for metric in METRICS:
                rows.append([METHOD, metric, '0.000000', '0.000000', '0', f'task_id={task_id}'])
            continue

        scores_list = [evaluate_all(r) for r in results]
        for metric in METRICS:
            values = [s[metric] for s in scores_list]
            mean_val = statistics.mean(values)
            std_val = statistics.stdev(values) if len(values) > 1 else 0.0
            rows.append([
                METHOD,
                metric,
                f'{mean_val:.6f}',
                f'{std_val:.6f}',
                str(len(values)),
                f'task_id={task_id}',
            ])
            per_task_scores[metric].append(mean_val)

    # Aggregate row per metric (empty setting).
    for metric in METRICS:
        agg = per_task_scores[metric]
        if not agg:
            rows.append([METHOD, metric, '0.000000', '0.000000', '0', ''])
            continue
        mean_val = statistics.mean(agg)
        std_val = statistics.stdev(agg) if len(agg) > 1 else 0.0
        rows.append([
            METHOD,
            metric,
            f'{mean_val:.6f}',
            f'{std_val:.6f}',
            str(len(agg)),
            '',
        ])

    # Supplementary ablation impact rows (method 'none', one per non-full-system variant).
    if ABLATION_VARIANTS:
        AblationConfig(ABLATION_VARIANTS)
        for variant in ABLATION_VARIANTS:
            if variant == 'full_system':
                continue
            analysis = analyze_ablation_documentation(variant)
            direction = analysis['impact_direction']
            if direction == 'degraded':
                impact_val = _IMPACT_DEGRADED
            elif direction == 'enhanced':
                impact_val = _IMPACT_ENHANCED
            else:
                impact_val = _IMPACT_UNCHANGED
            rows.append(['none', 'ablation_impact', f'{impact_val:.6f}', '0.000000', '0', f'variant={variant}'])

    fieldnames = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    with open(RESULTS_CSV, 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(fieldnames)
        writer.writerows(rows)
