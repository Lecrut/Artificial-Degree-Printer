"""Entrypoint that iterates over all factor combinations (method × Dirichlet alpha level × repetition seeds), invokes the federated loop for each, collects final accuracy into results.csv with two metrics (test_accuracy, accuracy_variance), and writes aggregate rows per method and metric."""
import numpy as np
import pandas as pd
import parameters
from federated_loop import run_federated

RESULTS_PATH: str = 'results.csv'


def run_experiment() -> None:
    """Run the full federated-learning experiment and write results.csv into the workspace root."""
    smoke = bool(parameters.SMOKE_OVERRIDES)
    seeds: list[int] = list(parameters.SMOKE_SEEDS) if smoke else list(parameters.SEEDS)
    orig_clients: int | None = None
    orig_rounds: int | None = None
    rows: list[dict[str, object]] = []
    try:
        if smoke:
            orig_clients = parameters.N_CLIENTS
            orig_rounds = parameters.N_ROUNDS
            parameters.N_CLIENTS = parameters.SMOKE_N_CLIENTS
            parameters.N_ROUNDS = parameters.SMOKE_N_ROUNDS

        raw_runs: list[dict[str, object]] = []
        for method in parameters.METHOD_LEVELS:
            for alpha in parameters.DIRICHLET_ALPHA_LEVELS:
                for seed in seeds:
                    result = run_federated(method, float(alpha), seed)
                    raw_runs.append({
                        'method': method,
                        'alpha': float(alpha),
                        'seed': seed,
                        'final_acc': float(result['final_acc'])
                    })

        for method in parameters.METHOD_LEVELS:
            pooled_acc: list[float] = []
            for alpha in parameters.DIRICHLET_ALPHA_LEVELS:
                alpha_val = float(alpha)
                accs = [
                    float(r['final_acc'])
                    for r in raw_runs
                    if r['method'] == method and float(r['alpha']) == alpha_val
                ]
                pooled_acc.extend(accs)
                setting_str = f'dirichlet_alpha={alpha_val}'
                rows.append({
                    'method': method,
                    'metric': 'test_accuracy',
                    'value': float(np.mean(accs)) if accs else 0.0,
                    'std_dev': float(np.std(accs, ddof=1)) if len(accs) > 1 else 0.0,
                    'n_runs': len(accs),
                    'setting': setting_str
                })
                rows.append({
                    'method': method,
                    'metric': 'accuracy_variance',
                    'value': float(np.var(accs, ddof=1)) if len(accs) > 1 else 0.0,
                    'std_dev': np.nan,
                    'n_runs': len(accs),
                    'setting': setting_str
                })

            rows.append({
                'method': method,
                'metric': 'test_accuracy',
                'value': float(np.mean(pooled_acc)) if pooled_acc else 0.0,
                'std_dev': float(np.std(pooled_acc, ddof=1)) if len(pooled_acc) > 1 else 0.0,
                'n_runs': len(pooled_acc),
                'setting': ''
            })
            rows.append({
                'method': method,
                'metric': 'accuracy_variance',
                'value': float(np.var(pooled_acc, ddof=1)) if len(pooled_acc) > 1 else 0.0,
                'std_dev': np.nan,
                'n_runs': len(pooled_acc),
                'setting': ''
            })
    finally:
        if orig_clients is not None:
            parameters.N_CLIENTS = orig_clients
        if orig_rounds is not None:
            parameters.N_ROUNDS = orig_rounds

    df = pd.DataFrame(rows)
    df['_is_aggregate'] = (df['setting'] == '').astype(int)
    df = df.sort_values(
        ['method', 'metric', '_is_aggregate', 'setting']
    ).reset_index(drop=True)
    df = df.drop(columns=['_is_aggregate'])
    df = df[['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting']]
    df.to_csv(RESULTS_PATH, index=False)
