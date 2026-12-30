"""Reads results.csv and produces comparison figures (accuracy bar charts with standard deviations, loss comparison) for each metric into the figures/ directory."""
import os
import re
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from params import LABELS


def make_plots() -> None:
    """Reads results.csv from the workspace root and writes comparison figures into the figures/ directory, creating the directory if it does not exist."""
    os.makedirs("figures", exist_ok=True)
    df = pd.read_csv("results.csv")

    detail = df[
        df["setting"].notna()
        & (df["setting"].astype(str).str.strip() != "")
    ].copy()
    if detail.empty:
        return

    def _extract_alpha(s: str) -> float | None:
        m = re.search(r"alpha=([\d.]+)", str(s))
        return float(m.group(1)) if m else None

    detail["alpha"] = detail["setting"].apply(_extract_alpha)
    detail = detail.dropna(subset=["alpha"])
    if detail.empty:
        return

    metrics = ["final_accuracy", "mean_round_accuracy", "accuracy_variance", "final_loss"]
    alphas = sorted(detail["alpha"].unique())

    _FIG_WIDTH = 7
    _FIG_HEIGHT = 4
    _BAR_ALPHA = 0.7

    for metric in metrics:
        metric_df = detail[detail["metric"] == metric]
        if metric_df.empty:
            continue

        method_names = sorted(metric_df["method"].unique())
        n_methods = len(method_names)

        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        x = np.arange(len(alphas))
        bar_width = 0.8 / max(n_methods, 1)
        any_drawn = False

        for i, method in enumerate(method_names):
            means: list[float] = []
            stds: list[float] = []
            for alpha_val in alphas:
                subset = metric_df[
                    (metric_df["method"] == method)
                    & (metric_df["alpha"] == alpha_val)
                ]
                if subset.empty:
                    means.append(0.0)
                    stds.append(0.0)
                else:
                    row = subset.iloc[0]
                    means.append(float(row["value"]))
                    std_col = (
                        "std_dev"
                        if "std_dev" in subset.columns
                        else "value"
                    )
                    stds.append(float(row[std_col]))

            means_arr = np.asarray(means, dtype=float)
            stds_arr = np.asarray(stds, dtype=float)

            if not np.any(means_arr != 0.0):
                continue

            offset = (i - (n_methods - 1) / 2.0) * bar_width
            ax.bar(
                x + offset,
                means_arr,
                bar_width,
                label=LABELS.get(method, method.replace("_", " ")),
                yerr=stds_arr,
                capsize=3,
                alpha=_BAR_ALPHA,
            )
            any_drawn = True

        if not any_drawn:
            plt.close(fig)
            continue

        ax.set_xlabel(
            LABELS.get("dirichlet_alpha", "dirichlet alpha")
        )
        ax.set_ylabel(
            LABELS.get(metric, metric.replace("_", " "))
        )
        ax.set_xticks(x)
        ax.set_xticklabels([str(a) for a in alphas])
        ax.legend()
        fig.tight_layout()
        fig.savefig(
            os.path.join("figures", f"{metric}.png"),
            bbox_inches="tight",
        )
        plt.close(fig)
