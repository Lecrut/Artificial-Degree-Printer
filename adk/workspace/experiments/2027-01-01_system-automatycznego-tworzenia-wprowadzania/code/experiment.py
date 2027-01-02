"""Experiment entrypoint that loads both benchmark result files, assigns all ablation-file records to without_hypergraph and all benchmark-file records to full_harness by source file, computes four declared research metrics per variant, and writes results.csv in tidy method,metric,value format."""
import csv
import statistics
from parameters import VARIANTS_LEVELS, EXTRACTABLE_METRICS, SMOKE_OVERRIDES
from data_loader import ABLATION_RESULTS_PATH, BENCHMARK_RESULTS_PATH, load_ablation_results, load_benchmark_results, extract_task_record
from metrics_computer import compute_all_metrics
MAX_TASKS_PER_VARIANT: int = 10
VARIANT_FULL_HARNESS: str = 'full_harness'
VARIANT_WITHOUT_HYPERGRAPH: str = 'without_hypergraph'

def run() -> None:
    """Entrypoint that loads the author's existing benchmark result files, assigns variants strictly by source file (all records from the ablation file become without_hypergraph, all records from the benchmark file become full_harness), computes the four declared research metrics per variant, and writes results.csv in the workspace root."""
    limit = SMOKE_OVERRIDES.get('MAX_TASKS_PER_VARIANT', SMOKE_OVERRIDES.get('MAX_TASKS', MAX_TASKS_PER_VARIANT))
    raw_ablation = load_ablation_results(ABLATION_RESULTS_PATH)
    raw_benchmark = load_benchmark_results(BENCHMARK_RESULTS_PATH)
    ablation_records = [extract_task_record(e) for e in raw_ablation]
    benchmark_records = [extract_task_record(e) for e in raw_benchmark]
    variant_groups: dict[str, list[dict]] = {VARIANT_WITHOUT_HYPERGRAPH: ablation_records, VARIANT_FULL_HARNESS: benchmark_records}
    rows: list[dict[str, str]] = []
    for variant in VARIANTS_LEVELS:
        records = variant_groups[variant][:limit]
        n_runs = len(records)
        if n_runs == 0:
            for metric in EXTRACTABLE_METRICS:
                rows.append({'method': variant, 'metric': metric, 'value': '0.0', 'std_dev': '0.0', 'n_runs': '0', 'setting': ''})
            continue
        agg = compute_all_metrics(records, variant)
        token_vals = [float(r['total_tokens']) for r in records]
        replan_vals = [float(r['replan_cycles']) for r in records]
        pass_rates = [r['tests_passed'] / r['tests_total'] for r in records if r['tests_total'] > 0]
        completion_vals = [float(int(r['completed'])) for r in records]
        raw_lists: dict[str, list[float]] = {'tokens_per_task': token_vals, 'replan_cycles': replan_vals, 'test_pass_rate': pass_rates, 'completion_rate': completion_vals}
        for metric in EXTRACTABLE_METRICS:
            vals = raw_lists[metric]
            std = statistics.stdev(vals) if len(vals) >= 2 else 0.0
            rows.append({'method': variant, 'metric': metric, 'value': f'{agg[metric]:.6f}', 'std_dev': f'{std:.6f}', 'n_runs': str(n_runs), 'setting': ''})
    fieldnames = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    with open('results.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
