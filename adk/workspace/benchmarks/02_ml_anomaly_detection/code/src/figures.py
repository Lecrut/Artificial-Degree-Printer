"""Generates publication-quality figures for the thesis from the experiment results file."""
import os

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from src.parameters import ANOMALY_RATES, FIGURE_SIZE, FIGURE_DPI

BAR_WIDTH_FACTOR: float = 0.8
CAPSIZE: int = 0.5
TICK_ROTATION: int = 15
GRID_ALPHA: float = 0.3
LEGEND_NCOL: int = 2
OFFSET_CENTER_FACTOR: float = 0.5
PIPELINE_PAD: float = 0.3
PIPELINE_FONTSIZE: int = 10
PIPELINE_BOX_COLOR: str = "#4A90E2"
PIPELINE_BOX_TEXT_COLOR: str = "white"
PIPELINE_EDGE_COLOR: str = "#333333"
PIPELINE_EDGE_WIDTH: float = 2.0
PIPELINE_ARROW_WIDTH: float = 1.5

PIPELINE_X_MAX: int = 10
PIPELINE_Y_MAX: int = 6
PIPELINE_STAGE_1_X: float = 1.5
PIPELINE_STAGE_2_X: float = 3.5
PIPELINE_STAGE_3_X: float = 5.5
PIPELINE_STAGE_4_X: float = 7.5
PIPELINE_BOX_WIDTH: float = 1.8
PIPELINE_BOX_HEIGHT: float = 1.2
PIPELINE_Y_CENTER: float = 3.0
PIPELINE_HALF_WIDTH: int = 2
PIPELINE_TITLE_X: float = 5.0
PIPELINE_TITLE_Y: float = 0.8
PIPELINE_ANNOT_X: float = 5.0
PIPELINE_ANNOT_Y: float = 5.2
FONT_SIZE_OFFSET: int = 2


def create_figures() -> None:
    """Reads the results.csv file located in the current working directory and generates publication-quality figures saved in the figures/ directory. It creates a bar chart comparing the mean values of the metrics (f1, precision, recall, auc) for each method across the different anomaly_rate settings (0.01, 0.03, 0.05), using FIGURE_SIZE and FIGURE_DPI. The error bars represent the standard deviation of the metrics across repetitions. It does not return anything."""
    results_path = os.path.join(os.getcwd(), "results.csv")
    figures_dir = os.path.join(os.getcwd(), "figures")
    os.makedirs(figures_dir, exist_ok=True)

    _create_pipeline_figure(figures_dir)

    if not os.path.exists(results_path):
        return

    df = pd.read_csv(results_path)

    mask_setting = df["setting"].isna() | (df["setting"] == "")
    df_aggregate = df[mask_setting]

    if df_aggregate.empty:
        df_aggregate = (
            df.groupby(["method", "metric"])
            .agg({"value": "mean", "std_dev": "mean"})
            .reset_index()
        )

    metrics = ["f1", "precision", "recall", "auc"]

    fig, ax = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI)
    methods = df_aggregate["method"].unique().tolist()
    n_methods = len(methods)
    n_metrics = len(metrics)
    width = BAR_WIDTH_FACTOR / n_metrics
    x = range(n_methods)

    for i, metric in enumerate(metrics):
        means = []
        stds = []
        for method in methods:
            row = df_aggregate[
                (df_aggregate["method"] == method)
                & (df_aggregate["metric"] == metric)
            ]
            if not row.empty:
                val = row["value"].iloc[0]
                std = row["std_dev"].iloc[0]
                std = 0.0 if pd.isna(std) else std
                means.append(val)
                stds.append(std)
            else:
                means.append(0.0)
                stds.append(0.0)

        offsets = [j + (i - (n_metrics - 1) * OFFSET_CENTER_FACTOR) * width for j in x]
        ax.bar(offsets, means, width, label=metric, yerr=stds, capsize=CAPSIZE)

    ax.set_xlabel("Method")
    ax.set_ylabel("Value")
    ax.set_title("Performance Metrics Comparison (Aggregate)")
    ax.set_xticks(list(x))
    ax.set_xticklabels(methods, rotation=TICK_ROTATION)
    ax.legend()
    ax.grid(axis="y", alpha=GRID_ALPHA)
    fig.tight_layout()
    fig.savefig(os.path.join(figures_dir, "metric_comparison.png"), bbox_inches="tight")
    plt.close(fig)

    fig, ax = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI)

    for i, metric in enumerate(metrics):
        stds = []
        for method in methods:
            row = df_aggregate[
                (df_aggregate["method"] == method)
                & (df_aggregate["metric"] == metric)
            ]
            if not row.empty:
                std = row["std_dev"].iloc[0]
                stds.append(0.0 if pd.isna(std) else std)
            else:
                stds.append(0.0)

        offsets = [j + (i - (n_metrics - 1) * OFFSET_CENTER_FACTOR) * width for j in x]
        ax.bar(offsets, stds, width, label=metric)

    ax.set_xlabel("Method")
    ax.set_ylabel("Standard Deviation")
    ax.set_title("Metric Variance (Standard Deviation) Across Repetitions")
    ax.set_xticks(list(x))
    ax.set_xticklabels(methods, rotation=TICK_ROTATION)
    ax.legend()
    ax.grid(axis="y", alpha=GRID_ALPHA)
    fig.tight_layout()
    fig.savefig(os.path.join(figures_dir, "variance_comparison.png"), bbox_inches="tight")
    plt.close(fig)

    df_rates = df[~mask_setting]

    if not df_rates.empty:
        rates = sorted(df_rates["setting"].apply(
            lambda s: float(s.split("=")[1].split(";")[0])
        ).unique())
        rates = [r for r in rates if r in ANOMALY_RATES]

        if rates:
            fig, ax = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI)

            for i, metric in enumerate(metrics):
                for method in methods:
                    means = []
                    stds = []
                    for rate in rates:
                        row = df_rates[
                            (df_rates["method"] == method)
                            & (df_rates["metric"] == metric)
                            & (df_rates["setting"].str.contains(
                                f"rate={rate}", na=False
                            ))
                        ]
                        if not row.empty:
                            val = row["value"].iloc[0]
                            std = row["std_dev"].iloc[0]
                            std = 0.0 if pd.isna(std) else std
                            means.append(val)
                            stds.append(std)
                        else:
                            means.append(0.0)
                            stds.append(0.0)

                    ax.errorbar(
                        rates, means, yerr=stds, marker="o",
                        label=f"{method} ({metric})", capsize=CAPSIZE
                    )

            ax.set_xlabel("Anomaly Rate")
            ax.set_ylabel("Value")
            ax.set_title("Metrics vs Anomaly Rate")
            ax.set_xticks(rates)
            ax.legend(loc="upper left", ncol=LEGEND_NCOL)
            ax.grid(axis="y", alpha=GRID_ALPHA)
            fig.tight_layout()
            fig.savefig(os.path.join(figures_dir, "metrics_by_rate.png"), bbox_inches="tight")
            plt.close(fig)


def _create_pipeline_figure(figures_dir: str) -> None:
    """Generates a pipeline diagram showing the data generation and detection workflow, saved as figures/generator_pipeline.png."""
    fig, ax = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI)
    ax.set_xlim(0, PIPELINE_X_MAX)
    ax.set_ylim(0, PIPELINE_Y_MAX)
    ax.axis("off")

    stages = [
        ("1. Generate\nSynthetic\nPhysiological\nTelemetry", PIPELINE_STAGE_1_X),
        ("2. Inject\nAnomalies at\nKnown\nPositions", PIPELINE_STAGE_2_X),
        ("3. Baseline\nDetector\n(Z-score)", PIPELINE_STAGE_3_X),
        ("4. Random\nSubspace\nEnsemble\nDetector", PIPELINE_STAGE_4_X),
    ]

    for text, x_center in stages:
        ax.add_patch(
            plt.Rectangle(
                (x_center - PIPELINE_BOX_WIDTH / PIPELINE_HALF_WIDTH, PIPELINE_Y_CENTER - PIPELINE_BOX_HEIGHT / PIPELINE_HALF_WIDTH),
                PIPELINE_BOX_WIDTH,
                PIPELINE_BOX_HEIGHT,
                facecolor=PIPELINE_BOX_COLOR,
                edgecolor=PIPELINE_EDGE_COLOR,
                linewidth=PIPELINE_EDGE_WIDTH,
            )
        )
        ax.text(
            x_center, PIPELINE_Y_CENTER, text,
            ha="center", va="center",
            fontsize=PIPELINE_FONTSIZE,
            color=PIPELINE_BOX_TEXT_COLOR,
            fontweight="bold",
        )

    for i in range(len(stages) - 1):
        x_start = stages[i][1] + PIPELINE_BOX_WIDTH / PIPELINE_HALF_WIDTH
        x_end = stages[i + 1][1] - PIPELINE_BOX_WIDTH / PIPELINE_HALF_WIDTH
        ax.annotate(
            "",
            xy=(x_end, PIPELINE_Y_CENTER),
            xytext=(x_start, PIPELINE_Y_CENTER),
            arrowprops=dict(
                arrowstyle="->",
                color=PIPELINE_EDGE_COLOR,
                lw=PIPELINE_ARROW_WIDTH,
            ),
        )

    ax.set_title(
        "Anomaly Detection Pipeline:\nSynthetic Physiological Telemetry",
        fontsize=PIPELINE_FONTSIZE + FONT_SIZE_OFFSET,
        fontweight="bold",
    )

    ax.text(
        PIPELINE_TITLE_X, PIPELINE_TITLE_Y,
        "Output: F1, Precision, Recall, AUC per method and anomaly rate",
        ha="center", va="center",
        fontsize=PIPELINE_FONTSIZE - FONT_SIZE_OFFSET,
        style="italic",
        color=PIPELINE_EDGE_COLOR,
    )

    ax.text(
        PIPELINE_ANNOT_X, PIPELINE_ANNOT_Y,
        "Ground truth: known anomaly positions for evaluation",
        ha="center", va="center",
        fontsize=PIPELINE_FONTSIZE - FONT_SIZE_OFFSET,
        style="italic",
        color=PIPELINE_EDGE_COLOR,
    )

    fig.savefig(os.path.join(figures_dir, "generator_pipeline.png"), bbox_inches="tight")
    plt.close(fig)
