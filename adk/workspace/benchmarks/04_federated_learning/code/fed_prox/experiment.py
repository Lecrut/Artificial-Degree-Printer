"""Runs the federated learning experiment comparing FedAvg and FedProx, aggregating results over seeds and exporting a tidy summary to results.csv."""
from fed_prox.parameters import SEEDS
from fed_prox.trainer import run_simulation
import numpy as np
import pandas as pd

def run_experiments() -> None:
    """Runs the simulation for the 'fedavg' and 'fedprox' methods over all seeds in SEEDS and writes the aggregated results to 'results.csv' in the workspace root."""
    from fed_prox.parameters import CONVERGENCE_TAIL_FRACTION
    import os
    methods = ['fedavg', 'fedprox']
    rows = []
    for method in methods:
        final_losses = []
        convergence_variances = []
        for seed in SEEDS:
            results = run_simulation(method, seed)
            test_loss_history = results['test_loss_history']
            if len(test_loss_history) == 0:
                continue
            final_losses.append(float(test_loss_history[-1]))
            n_rounds = len(test_loss_history)
            tail_size = max(1, int(n_rounds * CONVERGENCE_TAIL_FRACTION))
            tail_losses = test_loss_history[-tail_size:]
            if len(tail_losses) > 0:
                convergence_variances.append(float(np.var(tail_losses)))
            else:
                convergence_variances.append(0.0)
        for metric, values in [('final_test_loss', final_losses), ('convergence_variance', convergence_variances)]:
            if len(values) == 0:
                continue
            mean_val = float(np.mean(values))
            std_val = float(np.std(values))
            rows.append({'method': method, 'metric': metric, 'value': mean_val, 'std_dev': std_val, 'n_runs': len(values), 'setting': ''})
    df = pd.DataFrame(rows)
    output_path = os.path.join(os.getcwd(), 'results.csv')
    df.to_csv(output_path, index=False)
