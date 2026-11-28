"""Reads experiment results from CSV and generates comparative bar charts for the thesis."""

import pathlib
import typing

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

FIG_WIDTH: float = 10.0
FIG_HEIGHT: float = 6.0
BAR_WIDTH: float = 0.35
LINE_WIDTH: int = 2
OPACITY: float = 0.8
BACKGROUND_ALPHA: float = 0.1
ERROR_COLOR: str = "black"
CAPSIZE_SIZE: int = 5
DPI_VALUE: int = 150

def plot_results() -> None:
    """Reads the 'results.csv' file from the workspace root, which must contain columns 'method', 'metric', and 'value'. Generates comparative bar charts showing mean F1_score, Precision, and Recall for each method (baseline vs. proposed) with error bars representing standard deviation across repetitions. Saves the figures into the 'figures/' directory. Does not return any values."""
    base_dir: pathlib.Path = pathlib.Path.cwd()
    results_path: pathlib.Path = base_dir / "results.csv"
    save_dir: pathlib.Path = base_dir / "figures"

    if not results_path.exists():
        raise FileNotFoundError(f"Results file not found: {results_path}")

    df: pd.DataFrame = pd.read_csv(results_path)

    required_cols: typing.List[str] = ["method", "metric", "value"]
    if not all(col in df.columns for col in required_cols):
        raise ValueError(f"Results file must contain columns: {required_cols}")

    save_dir.mkdir(parents=True, exist_ok=True)

    metrics: typing.List[str] = ["F1_score", "Precision", "Recall"]

    for metric in metrics:
        metric_df: pd.DataFrame = df[df["metric"] == metric].copy()

        if metric_df.empty:
            continue

        grouped: pd.DataFrame = metric_df.groupby("method").agg(
            mean=("value", "mean"),
            std=("value", "std")
        ).reset_index()

        labels: typing.List[str] = grouped["method"].tolist()
        means: typing.List[float] = grouped["mean"].tolist()
        stds: typing.List[float] = grouped["std"].fillna(0.0).tolist()

        n_methods: int = len(labels)
        x_indices: typing.List[int] = list(range(n_methods))

        fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))

        bars_colors: typing.List[str] = []
        for m in labels:
            if "baseline" in m.lower():
                bars_colors.append("#1f77b4")
            elif "proposed" in m.lower():
                bars_colors.append("#ff7f0e")
            else:
                bars_colors.append("#1f77b4" if not bars_colors else "#ff7f0e")

        ax.bar(
            x_indices,
            means,
            yerr=stds,
            width=BAR_WIDTH,
            color=bars_colors,
            capsize=CAPSIZE_SIZE,
            edgecolor="white",
            linewidth=LINE_WIDTH,
            alpha=OPACITY
        )

        ax.set_xticks(x_indices)
        ax.set_xticklabels(labels)
        ax.set_ylabel(metric)
        ax.set_title(f"Comparative {metric} Results")
        ax.grid(axis="y", linestyle="--", alpha=BACKGROUND_ALPHA)

        fig.tight_layout()

        output_filename: str = f"{metric.lower()}_comparison.png"
        output_path: pathlib.Path = save_dir / output_filename
        fig.savefig(output_path, dpi=DPI_VALUE)
        plt.close(fig)