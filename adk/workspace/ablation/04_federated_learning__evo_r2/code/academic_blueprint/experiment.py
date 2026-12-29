"""Experiment entrypoint: sweeps over all configured conditions (methods, every level of DIRICHLET_LEVELS, every level of STRAGGLER_FRACTIONS, all seeds), calls evaluate.run_with_tuning for each, delegates aggregation through evaluate.aggregate_runs, and writes results.csv with tidy rows (method, metric, value, std_dev, n_runs, setting) covering both composite-condition summaries, per-round convergence data, and per-factor single-level summaries."""
import os
import numpy as np
import pandas as pd
from academic_blueprint.parameters import (
    DIRICHLET_LEVELS,
    STRAGGLER_FRACTIONS,
    SEEDS,
    N_REPETITIONS,
    FEDPROX_MU_GRID,
    METRIC_NAMES,
)
from academic_blueprint.evaluate import run_with_tuning, aggregate_runs

REPETITION_SEED_OFFSET: int = 500000
_METRICS: list[str] = [m for m in METRIC_NAMES if m != 'test_accuracy_per_round']


def run() -> None:
    """Execute the full experimental sweep and write results.csv in the workspace root."""
    dirichlet_levels: list[float] = [float(a) for a in DIRICHLET_LEVELS]
    straggler_fractions: list[float] = [float(s) for s in STRAGGLER_FRACTIONS]
    method_names: list[str] = ['fedavg', 'fedprox']
    seeds: list[int] = list(SEEDS)
    n_rep: int = int(N_REPETITIONS)
    workspace_root: str = os.path.join(
        os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    )
    rows: list[dict] = []

    # Per-factor accumulators: (method, factor_value) -> {metric -> [values]}
    by_dirichlet: dict[tuple[str, float], dict[str, list[float]]] = {}
    by_straggler: dict[tuple[str, float], dict[str, list[float]]] = {}

    for method in method_names:
        cond_accuracies: list[float] = []
        cond_stds: list[float] = []
        cond_var_means: list[float] = []
        all_n_runs: int = 0

        # --- Cartesian sweep over alpha x straggler_fraction x seeds ---
        for alpha in dirichlet_levels:
            for sf in straggler_fractions:
                runs: list[dict] = []
                for base_seed in seeds:
                    for rep_idx in range(n_rep):
                        seed: int = int(base_seed) + rep_idx * REPETITION_SEED_OFFSET
                        result: dict = run_with_tuning(method, alpha, sf, seed)
                        runs.append(result)
                if not runs:
                    continue
                agg: dict = aggregate_runs(runs)

                # --- Composite-condition rows ---
                setting_combo: str = f'alpha={alpha};straggler_fraction={sf}'
                for metric_name in _METRICS:
                    rows.append(
                        {
                            'method': method,
                            'metric': metric_name,
                            'value': agg[metric_name],
                            'std_dev': 0.0,
                            'n_runs': agg['n_runs'],
                            'setting': setting_combo,
                        }
                    )

                # --- Per-round convergence rows ---
                for round_entry in agg['test_accuracy_per_round']:
                    rows.append(
                        {
                            'method': method,
                            'metric': 'test_accuracy_mean',
                            'value': round_entry['mean_test_accuracy'],
                            'std_dev': round_entry['std_test_accuracy'],
                            'n_runs': agg['n_runs'],
                            'setting': (
                                f"alpha={alpha};straggler_fraction={sf}"
                                f";round={round_entry['round']}"
                            ),
                        }
                    )

                # --- Per-mu rows for fedprox ---
                if method == 'fedprox':
                    for mu in FEDPROX_MU_GRID:
                        mu_runs: list[dict] = [
                            r for r in runs if r.get('tuned_mu') == mu
                        ]
                        if not mu_runs:
                            continue
                        mu_agg: dict = aggregate_runs(mu_runs)
                        mu_setting: str = (
                            f'alpha={alpha};straggler_fraction={sf};mu={mu}'
                        )
                        for metric_name in _METRICS:
                            rows.append(
                                {
                                    'method': method,
                                    'metric': metric_name,
                                    'value': mu_agg[metric_name],
                                    'std_dev': 0.0,
                                    'n_runs': mu_agg['n_runs'],
                                    'setting': mu_setting,
                                }
                            )

                # --- Accumulate raw per-run values for per-factor summaries ---
                dkey: tuple[str, float] = (method, alpha)
                skey: tuple[str, float] = (method, sf)
                if dkey not in by_dirichlet:
                    by_dirichlet[dkey] = {m: [] for m in _METRICS}
                if skey not in by_straggler:
                    by_straggler[skey] = {m: [] for m in _METRICS}
                for r in runs:
                    by_dirichlet[dkey]['test_accuracy_mean'].append(
                        r['final_test_accuracy']
                    )
                    by_dirichlet[dkey]['test_accuracy_std_across_seeds'].append(
                        r['final_test_accuracy']
                    )
                    by_dirichlet[dkey]['client_loss_variance_mean'].append(
                        r['final_client_loss_variance']
                    )
                    by_straggler[skey]['test_accuracy_mean'].append(
                        r['final_test_accuracy']
                    )
                    by_straggler[skey]['test_accuracy_std_across_seeds'].append(
                        r['final_test_accuracy']
                    )
                    by_straggler[skey]['client_loss_variance_mean'].append(
                        r['final_client_loss_variance']
                    )

                cond_accuracies.append(agg['test_accuracy_mean'])
                cond_stds.append(agg['test_accuracy_std_across_seeds'])
                cond_var_means.append(agg['client_loss_variance_mean'])
                all_n_runs += agg['n_runs']

        # --- Per-Dirichlet-level aggregate rows ---
        # One row per metric per alpha level with setting exactly 'alpha=<level>'.
        for alpha in dirichlet_levels:
            dkey = (method, float(alpha))
            d_data = by_dirichlet.get(dkey, {})
            if not d_data:
                continue
            setting_alpha: str = f'alpha={alpha}'
            for metric_name in _METRICS:
                vals: list[float] = d_data.get(metric_name, [])
                if not vals:
                    continue
                n_d: int = len(vals)
                val_mean: float = float(np.mean(vals))
                val_std: float = float(np.std(vals, ddof=1)) if n_d > 1 else 0.0
                rows.append(
                    {
                        'method': method,
                        'metric': metric_name,
                        'value': val_mean,
                        'std_dev': val_std,
                        'n_runs': n_d,
                        'setting': setting_alpha,
                    }
                )

        # --- Per-straggler-fraction aggregate rows ---
        # One row per metric per straggler_fraction level.
        for sf in straggler_fractions:
            skey = (method, float(sf))
            s_data = by_straggler.get(skey, {})
            if not s_data:
                continue
            setting_sf: str = f'straggler_fraction={sf}'
            for metric_name in _METRICS:
                vals = s_data.get(metric_name, [])
                if not vals:
                    continue
                n_s: int = len(vals)
                val_mean = float(np.mean(vals))
                val_std = float(np.std(vals, ddof=1)) if n_s > 1 else 0.0
                rows.append(
                    {
                        'method': method,
                        'metric': metric_name,
                        'value': val_mean,
                        'std_dev': val_std,
                        'n_runs': n_s,
                        'setting': setting_sf,
                    }
                )

        # --- Method-wide aggregate rows (empty setting) ---
        if cond_accuracies:
            for metric_name, values in [
                ('test_accuracy_mean', cond_accuracies),
                ('test_accuracy_std_across_seeds', cond_stds),
                ('client_loss_variance_mean', cond_var_means),
            ]:
                rows.append(
                    {
                        'method': method,
                        'metric': metric_name,
                        'value': float(np.mean(values)),
                        'std_dev': 0.0,
                        'n_runs': all_n_runs,
                        'setting': '',
                    }
                )

    # --- Write CSV ---
    df: pd.DataFrame = pd.DataFrame(
        rows,
        columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'],
    )
    csv_path: str = os.path.join(workspace_root, 'results.csv')
    df.to_csv(csv_path, index=False)

    # --- Print unique setting values for verification ---
    unique_settings: list[str] = sorted(df['setting'].dropna().unique())
    print(f"results.csv written to {csv_path} with {len(df)} rows")
    print(f"Unique settings ({len(unique_settings)}):")
    for s in unique_settings:
        print(f"  {s!r}")
