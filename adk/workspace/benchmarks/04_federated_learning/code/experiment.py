"""Entrypoint that runs the full federated learning experiment across all methods, Dirichlet settings, straggler rates, repetitions and seeds, and writes results.csv."""
import itertools
import math

import numpy as np
import pandas as pd

from parameters import (
    N_REPETITIONS,
    SEEDS,
    DIRICHLET_ALPHAS,
    STRAGGLER_RATES,
    MU_VALUES,
    TARGET_ACCURACY,
)
from federated_engine import run_federated_experiment

_CSV_COLUMNS: list[str] = [
    "method", "metric", "value", "std_dev", "n_runs", "setting",
]

_METRICS: tuple[str, ...] = (
    "test_accuracy", "accuracy_std", "rounds_to_target",
)

_REPETITION_SEED_OFFSET: int = 1000


def main() -> None:
    """Runs the full federated learning experiment and writes results.csv."""
    if N_REPETITIONS == 0 or not SEEDS:
        pd.DataFrame(columns=_CSV_COLUMNS).to_csv("results.csv", index=False)
        return

    rows: list[dict] = []

    method_specs: list[tuple[str, str, float | None]] = []
    method_specs.append(("fedavg", "fedavg", None))
    for mu in MU_VALUES:
        method_specs.append(("fedprox_fixed", "fedprox", float(mu)))
    method_specs.append(("adaptive_fedprox", "adaptive_fedprox", None))

    for csv_method, engine_method, mu in method_specs:
        if csv_method == "fedprox_fixed" and mu is None:
            continue

        all_results: list[dict] = []

        for alpha, straggler_rate in itertools.product(
            DIRICHLET_ALPHAS, STRAGGLER_RATES
        ):
            setting_parts: list[str] = [f"alpha={alpha}"]
            setting_parts.append(f"straggler_rate={straggler_rate}")
            if mu is not None:
                setting_parts.append(f"mu={mu}")
            setting = ";".join(setting_parts)

            acc_vals: list[float] = []
            r2t_vals: list[float] = []

            for rep in range(N_REPETITIONS):
                seed = SEEDS[rep % len(SEEDS)] + rep * _REPETITION_SEED_OFFSET
                kwargs: dict[str, object] = {
                    "method": engine_method,
                    "alpha": alpha,
                    "straggler_rate": straggler_rate,
                    "seed": seed,
                }
                if mu is not None:
                    kwargs["mu"] = mu
                result = run_federated_experiment(**kwargs)
                all_results.append(result)
                acc_vals.append(float(result["test_accuracy"]))
                if result.get("reached_target", False):
                    r2t_vals.append(
                        float(result.get("rounds_to_target", float("nan")))
                    )

            for metric in _METRICS:
                if metric == "rounds_to_target":
                    vals = r2t_vals
                else:
                    vals = acc_vals
                if vals:
                    mv = float(np.mean(vals))
                    sd = float(np.std(vals, ddof=0))
                else:
                    mv = float("nan")
                    sd = float("nan")
                nr = len(vals)
                rows.append({
                    "method": csv_method,
                    "metric": metric,
                    "value": mv,
                    "std_dev": sd,
                    "n_runs": nr,
                    "setting": setting,
                })

        if all_results:
            agg_acc = [float(r["test_accuracy"]) for r in all_results]
            agg_r2t = [
                float(r["rounds_to_target"])
                for r in all_results
                if r.get("reached_target", False)
            ]
            for metric in _METRICS:
                if metric == "rounds_to_target":
                    vals = agg_r2t
                else:
                    vals = agg_acc
                if vals:
                    mv = float(np.mean(vals))
                    sd = float(np.std(vals, ddof=0))
                else:
                    mv = float("nan")
                    sd = float("nan")
                nr = len(vals)
                rows.append({
                    "method": csv_method,
                    "metric": metric,
                    "value": mv,
                    "std_dev": sd,
                    "n_runs": nr,
                    "setting": "",
                })

    if rows:
        df = pd.DataFrame(rows, columns=_CSV_COLUMNS)
        df.to_csv("results.csv", index=False)
    else:
        pd.DataFrame(columns=_CSV_COLUMNS).to_csv("results.csv", index=False)
