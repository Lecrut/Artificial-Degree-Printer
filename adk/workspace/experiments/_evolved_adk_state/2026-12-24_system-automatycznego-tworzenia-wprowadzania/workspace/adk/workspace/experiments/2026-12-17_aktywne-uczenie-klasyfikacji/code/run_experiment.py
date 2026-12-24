"""Entrypoint that runs all active learning experiments, computes summary metrics and per-budget detail rows, and writes results.csv."""
import pandas as pd
import numpy as np
from academic_blueprint.parameters import STRATEGY_LEVELS, DATASET_NAMES, SEEDS
from experiment_runner import run_all_experiments
from evaluate import evaluate_experiment_results

def _convert_raw_results(raw_results: list[dict]) -> list[dict]:
    """Convert the flat list of per-experiment dicts from experiment_runner.run_all_experiments into the grouped format expected by evaluate.evaluate_experiment_results and also used internally by run() to build per-budget detail rows."""
    converted: list[dict] = []
    for entry in raw_results:
        rounds = entry['results']
        converted.append({'method': entry['strategy_name'], 'dataset': entry['dataset_name'], 'seed': entry['seed'], 'full_model_accuracy': entry['full_model_accuracy'], 'budgets': [r['labels_used'] for r in rounds], 'accuracy': [r['accuracy'] for r in rounds], 'f1_macro': [r['f1_macro'] for r in rounds]})
    return converted

def run() -> None:
    """Main entrypoint that orchestrates the full active learning experiment pipeline and writes results.csv to the workspace root."""
    overrides: dict = {'STRATEGY_LEVELS': STRATEGY_LEVELS, 'DATASET_NAMES': DATASET_NAMES, 'SEEDS': SEEDS}
    raw_results: list[dict] = run_all_experiments(overrides)
    converted_results: list[dict] = _convert_raw_results(raw_results)
    summary_rows: list[dict] = evaluate_experiment_results(converted_results)
    pairs: set[tuple[str, str]] = {(e['method'], e['dataset']) for e in converted_results}
    detail_rows: list[dict] = []
    for method, dataset in sorted(pairs):
        entries = [e for e in converted_results if e['method'] == method and e['dataset'] == dataset]
        n_seeds = len(entries)
        n_rounds = len(entries[0]['budgets'])
        for j in range(n_rounds):
            budget = entries[0]['budgets'][j]
            accs = [entries[k]['accuracy'][j] for k in range(n_seeds)]
            f1s = [entries[k]['f1_macro'][j] for k in range(n_seeds)]
            setting = f'dataset={dataset};budget={budget}'
            detail_rows.append({'method': method, 'metric': 'accuracy', 'value': float(np.mean(accs)), 'std_dev': float(np.std(accs)), 'n_runs': n_seeds, 'setting': setting})
            detail_rows.append({'method': method, 'metric': 'f1_macro', 'value': float(np.mean(f1s)), 'std_dev': float(np.std(f1s)), 'n_runs': n_seeds, 'setting': setting})
    _COLUMNS = ['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']
    all_rows: list[dict] = list(summary_rows) + detail_rows
    df = pd.DataFrame(all_rows, columns=_COLUMNS)
    df.to_csv('results.csv', index=False)
