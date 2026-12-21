"""Reads results.csv and generates publication-quality figures into figures/."""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

_RESULTS_FILENAME: str = "results.csv"
_FIGURES_DIRNAME: str = "figures"
_DPI: int = 150

_METRIC_DISPLAY: dict[str, str] = {
    "f1": "F1 Score",
    "auc_pr": "AUC-PR",
    "precision": "Precision",
    "recall": "Recall",
}

_METHOD_DISPLAY: dict[str, str] = {
    "random_subspace_if": "Random Subspace iForest",
    "zscore_baseline": "Z-Score Baseline",
    "craftiif_baseline": "CRATiIF Baseline",
}

_METHOD_ORDER: list[str] = [
    "random_subspace_if",
    "zscore_baseline",
    "craftiif_baseline",
]

_PALETTE: list[str] = ["#4878D0", "#E24A33", "#33A02C"]


def _display_name(raw: str, mapping: dict[str, str]) -> str:
    """Maps an internal name to a display name, falling back to the raw name."""
    return mapping.get(raw, raw.replace("_", " ").title())


def _ordered_categories(values: list[str], preferred_order: list[str]) -> list[str]:
    """Returns categories in preferred order followed by any remaining values."""
    seen = set(preferred_order)
    ordered = [v for v in preferred_order if v in values]
    extra = sorted(v for v in values if v not in seen)
    return ordered + extra


def plot_figures() -> None:
    """Reads results.csv and generates publication-quality figures into figures/."""
    sns.set_theme(style="whitegrid", context="paper")
    sns.set_palette(_PALETTE)

    results_path = Path.cwd() / _RESULTS_FILENAME
    if not results_path.exists():
        print(
            f"Error: '{_RESULTS_FILENAME}' not found in {Path.cwd()}. "
            "Run the experiment entrypoint first.",
            file=sys.stderr,
        )
        return

    df = pd.read_csv(results_path)
    if df.empty:
        print(f"Error: '{_RESULTS_FILENAME}' is empty.", file=sys.stderr)
        return

    has_setting = "setting" in df.columns
    methods = _ordered_categories(
        sorted(df["method"].unique().tolist()), _METHOD_ORDER
    )
    metrics = sorted(df["metric"].unique().tolist())

    out_dir = Path.cwd() / _FIGURES_DIRNAME
    out_dir.mkdir(parents=True, exist_ok=True)

    # --- Figure 1 & 2: boxplot comparison for each primary metric ---
    for metric in ("f1", "auc_pr"):
        if metric not in metrics:
            continue
        metric_df = df[df["metric"] == metric]
        y_col = "mean_value" if "mean_value" in metric_df.columns else "value"
        plot_metric_boxplot(
            metric_df, metric, y_col, methods, out_dir, has_setting
        )

    # --- Figure 3: per-anomaly-type breakdown ---
    if has_setting:
        setting_df = df[df["setting"] != ""].copy()  # type: ignore[comparison-overlap]
    else:
        setting_df = df.copy()
        setting_df["setting"] = ""

    if "f1" in metrics and not setting_df["setting"].eq("").all():
        plot_anomaly_type_breakdown(setting_df, methods, out_dir)

    # --- Figure 4: variability across all metrics ---
    if len(metrics) > 1 or len(methods) > 1:
        plot_variability(df, metrics, methods, out_dir, has_setting)


def plot_metric_boxplot(
    metric_df: pd.DataFrame,
    metric: str,
    y_col: str,
    methods: list[str],
    out_dir: Path,
    has_setting: bool,
) -> None:
    """Generates a boxplot comparing a single metric across methods."""
    fig, ax = plt.subplots(figsize=(8, 5))

    plot_data = metric_df[metric_df["method"].isin(methods)].copy()
    plot_data["method"] = pd.Categorical(
        plot_data["method"], categories=methods, ordered=True
    )
    plot_data = plot_data.sort_values("method")

    sns.boxplot(
        data=plot_data,
        x="method",
        y=y_col,
        order=methods,
        ax=ax,
        width=0.5,
        fliersize=4,
        palette=_PALETTE[: len(methods)],
    )
    sns.stripplot(
        data=plot_data,
        x="method",
        y=y_col,
        order=methods,
        ax=ax,
        color="black",
        size=3,
        jitter=True,
        alpha=0.45,
    )

    display = _display_name(metric, _METRIC_DISPLAY)
    ax.set_xlabel("Detector Method", fontsize=12)
    ax.set_ylabel(display, fontsize=12)
    ax.set_title(
        f"{display} Comparison Across Detection Methods",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_xticklabels(
        [_display_name(m, _METHOD_DISPLAY) for m in methods],
        rotation=15,
        ha="right",
        fontsize=10,
    )

    fig.tight_layout()
    suffix = "_by_condition" if has_setting else ""
    out_path = out_dir / f"fig_{metric}_comparison{suffix}.png"
    fig.savefig(out_path, dpi=_DPI, bbox_inches="tight")
    plt.close(fig)


def plot_anomaly_type_breakdown(
    setting_df: pd.DataFrame,
    methods: list[str],
    out_dir: Path,
) -> None:
    """Generates a grouped bar chart of mean F1 per method per anomaly-type condition."""
    f1_df = setting_df[setting_df["metric"] == "f1"].copy()
    if f1_df.empty:
        return

    # Extract anomaly_type from the setting column
    def _extract_setting_value(row: pd.Series, key: str) -> str:
        setting_str = str(row.get("setting", ""))
        for pair in setting_str.split(";"):
            k, _, v = pair.partition("=")
            if k.strip() == key:
                return v.strip()
        return ""

    f1_df["anomaly_type"] = f1_df.apply(
        lambda r: _extract_setting_value(r, "anomaly_type"), axis=1
    )
    valid_mask = f1_df["anomaly_type"] != ""
    if not valid_mask.any():
        # Fallback: try to use setting column directly as condition label
        f1_df["anomaly_type"] = f1_df["setting"].replace("", "all")

    f1_valid = f1_df[valid_mask] if valid_mask.any() else f1_df

    # Compute mean value per method × anomaly_type
    y_col = "mean_value" if "mean_value" in f1_valid.columns else "value"
    if y_col not in f1_valid.columns:
        y_col = "value"

    grouped = (
        f1_valid.groupby(["anomaly_type", "method"])[y_col]
        .mean()
        .reset_index()
    )

    anomaly_types = sorted(grouped["anomaly_type"].unique().tolist())
    present_methods = [m for m in methods if m in grouped["method"].unique()]

    fig, ax = plt.subplots(figsize=(9, 5))
    x = np.arange(len(anomaly_types))
    bar_width = 0.7 / max(len(present_methods), 1)

    for i, method in enumerate(present_methods):
        subset = grouped[grouped["method"] == method]
        values = []
        for at in anomaly_types:
            row = subset[subset["anomaly_type"] == at]
            values.append(row[y_col].values[0] if len(row) > 0 else 0.0)
        offset = (i - len(present_methods) / 2 + 0.5) * bar_width
        bars = ax.bar(
            x + offset,
            values,
            bar_width,
            label=_display_name(method, _METHOD_DISPLAY),
            color=_PALETTE[i % len(_PALETTE)],
            edgecolor="white",
            linewidth=0.5,
        )
        ax.bar_label(bars, fmt="%.3f", fontsize=7, padding=2)

    ax.set_xlabel("Anomaly Type", fontsize=12)
    ax.set_ylabel("Mean F1 Score", fontsize=12)
    ax.set_title(
        "F1 Score Breakdown by Anomaly Type",
        fontsize=13,
        fontweight="bold",
    )
    ax.set_xticks(x)
    ax.set_xticklabels(
        [_display_name(a, _METHOD_DISPLAY) for a in anomaly_types],
        fontsize=10,
    )
    ax.legend(title="Detector", fontsize=9, title_fontsize=10)
    ax.set_ylim(0, min(1.05, max(ax.get_ylim()[1] * 1.15, 1.05)))

    fig.tight_layout()
    out_path = out_dir / "fig_anomaly_type_breakdown.png"
    fig.savefig(out_path, dpi=_DPI, bbox_inches="tight")
    plt.close(fig)


def plot_variability(
    df: pd.DataFrame,
    metrics: list[str],
    methods: list[str],
    out_dir: Path,
    has_setting: bool,
) -> None:
    """Generates violin/box plots showing spread of all metrics for each method."""
    y_col = "mean_value" if "mean_value" in df.columns else "value"
    n_metrics = len(metrics)
    fig, axes = plt.subplots(1, max(n_metrics, 1), figsize=(6 * max(n_metrics, 1), 5))
    if n_metrics == 1:
        axes = [axes]  # type: ignore[list-item]

    plot_data = df[df["method"].isin(methods)].copy()
    plot_data["method"] = pd.Categorical(
        plot_data["method"], categories=methods, ordered=True
    )
    plot_data["metric"] = pd.Categorical(
        plot_data["metric"], categories=metrics, ordered=True
    )

    for idx, metric in enumerate(metrics):
        ax = axes[idx]
        metric_data = plot_data[plot_data["metric"] == metric]

        sns.violinplot(
            data=metric_data,
            x="method",
            y=y_col,
            order=methods,
            ax=ax,
            inner=None,
            alpha=0.4,
            palette=_PALETTE[: len(methods)],
        )
        sns.boxplot(
            data=metric_data,
            x="method",
            y=y_col,
            order=methods,
            ax=ax,
            width=0.15,
            fliersize=2,
            boxprops={"facecolor": "white", "alpha": 0.7},
            medianprops={"color": "black", "linewidth": 1.5},
            whiskerprops={"color": "black"},
            showcaps=True,
        )
        sns.stripplot(
            data=metric_data,
            x="method",
            y=y_col,
            order=methods,
            ax=ax,
            color="black",
            size=2,
            jitter=True,
            alpha=0.35,
        )

        display = _METRIC_DISPLAY.get(metric, metric)
        ax.set_title(display, fontsize=12, fontweight="bold")
        ax.set_xlabel("Detector Method", fontsize=10)
        ax.set_ylabel(display, fontsize=10)
        ax.set_xticklabels(
            [_display_name(m, _METHOD_DISPLAY) for m in methods],
            rotation=20,
            ha="right",
            fontsize=9,
        )

    fig.suptitle(
        "Performance Variability Across Detection Methods",
        fontsize=14,
        fontweight="bold",
        y=1.03,
    )
    fig.tight_layout()
    out_path = out_dir / "fig_variability.png"
    fig.savefig(out_path, dpi=_DPI, bbox_inches="tight")
    plt.close(fig)
