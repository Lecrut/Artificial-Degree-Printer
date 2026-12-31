"""Entrypoint that orchestrates the full federated learning experiment by calling run_experiment from the evaluate module, computing four declared metrics — final_accuracy, mean_round_accuracy, accuracy_variance, and final_loss — from per-round arrays for each (method, alpha) combination across repetitions, and writing tidy results.csv to the workspace root. Compares hypothesis method 'fed_prox' against baseline 'fed_avg'. Conditions varied: Dirichlet concentration alpha. The 'setting' column key is 'alpha'. Metrics produced for each method: 'final_accuracy', 'mean_round_accuracy', 'accuracy_variance', 'final_loss'."""
import evaluate
import numpy as np
import pandas as pd
import params
from params import DIRICHLET_LEVELS, N_REPS
from typing import Any

N_METRICS: int = 4
N_METHODS: int = 2


def run() -> None:
    """Orchestrates the complete experiment and writes results.csv."""
    results: list[dict[str, Any]] = evaluate.run_experiment()
    groups: dict[tuple[str, float], list[dict[str, Any]]] = {}
    for record in results:
        key = (str(record['method']), float(record['alpha']))
        if key not in groups:
            groups[key] = []
        groups[key].append(record)

    methods_sorted: list[str] = sorted({k[0] for k in groups.keys()})
    alphas_sorted: list[float] = sorted(set(k[1] for k in groups.keys()))

    rows: list[dict[str, Any]] = []
    for method in methods_sorted:
        per_method_final_acc: list[float] = []
        per_method_mean_round: list[float] = []
        per_method_final_loss: list[float] = []

        for alpha in alphas_sorted:
            group: list[dict[str, Any]] = groups.get((method, alpha), [])
            if not group:
                continue

            final_accs: list[float] = [
                float(r['per_round_accuracies'][-1]) for r in group
            ]
            mean_per_rep: list[float] = [
                float(np.mean([float(v) for v in r['per_round_accuracies']]))
                for r in group
            ]
            final_losses: list[float] = [
                float(r['final_test_loss']) for r in group
            ]

            setting_val: str = f'alpha={alpha}'

            mean_final_acc: float = float(np.mean(final_accs))
            mean_mean_round: float = float(np.mean(mean_per_rep))
            var_final_acc: float = float(np.var(final_accs))
            mean_loss: float = float(np.mean(final_losses))

            std_final_acc: float = float(np.std(final_accs))
            std_mean_round: float = float(np.std(mean_per_rep))
            deviations: np.ndarray = np.array(final_accs) - mean_final_acc
            std_var_final_acc: float = float(np.std(deviations ** 2))
            std_loss: float = float(np.std(final_losses))

            rows.append({
                'method': method,
                'metric': 'final_accuracy',
                'value': mean_final_acc,
                'std_dev': std_final_acc,
                'n_runs': len(group),
                'setting': setting_val,
            })
            rows.append({
                'method': method,
                'metric': 'mean_round_accuracy',
                'value': mean_mean_round,
                'std_dev': std_mean_round,
                'n_runs': len(group),
                'setting': setting_val,
            })
            rows.append({
                'method': method,
                'metric': 'accuracy_variance',
                'value': var_final_acc,
                'std_dev': std_var_final_acc,
                'n_runs': len(group),
                'setting': setting_val,
            })
            rows.append({
                'method': method,
                'metric': 'final_loss',
                'value': mean_loss,
                'std_dev': std_loss,
                'n_runs': len(group),
                'setting': setting_val,
            })

            per_method_final_acc.extend(final_accs)
            per_method_mean_round.extend(mean_per_rep)
            per_method_final_loss.extend(final_losses)

        if per_method_final_acc:
            agg_mean_final_acc: float = float(np.mean(per_method_final_acc))
            agg_mean_mean_round: float = float(np.mean(per_method_mean_round))
            agg_var_final_acc: float = float(np.var(per_method_final_acc))
            agg_mean_loss: float = float(np.mean(per_method_final_loss))

            agg_std_final_acc: float = float(np.std(per_method_final_acc))
            agg_std_mean_round: float = float(np.std(per_method_mean_round))
            agg_dev: np.ndarray = (
                np.array(per_method_final_acc) - agg_mean_final_acc
            )
            agg_std_var_final_acc: float = float(np.std(agg_dev ** 2))
            agg_std_loss: float = float(np.std(per_method_final_loss))

            rows.append({
                'method': method,
                'metric': 'final_accuracy',
                'value': agg_mean_final_acc,
                'std_dev': agg_std_final_acc,
                'n_runs': len(per_method_final_acc),
                'setting': '',
            })
            rows.append({
                'method': method,
                'metric': 'mean_round_accuracy',
                'value': agg_mean_mean_round,
                'std_dev': agg_std_mean_round,
                'n_runs': len(per_method_mean_round),
                'setting': '',
            })
            rows.append({
                'method': method,
                'metric': 'accuracy_variance',
                'value': agg_var_final_acc,
                'std_dev': agg_std_var_final_acc,
                'n_runs': len(per_method_final_acc),
                'setting': '',
            })
            rows.append({
                'method': method,
                'metric': 'final_loss',
                'value': agg_mean_loss,
                'std_dev': agg_std_loss,
                'n_runs': len(per_method_final_loss),
                'setting': '',
            })

    df: pd.DataFrame = pd.DataFrame(rows)
    df.to_csv('results.csv', index=False)
