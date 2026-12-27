"""Reads results.csv and generates comparison figures (bar charts, radar charts) for the thesis visualising evaluation metrics of the ADK system and qualitative descriptions of ablation components."""
import os
import sys
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import networkx as nx
METRIC_LIST: list[str] = ['test_pass_rate', 'code_quality', 'text_consistency', 'overall_quality']
RESULTS_CSV: str = 'results.csv'
FIGURES_DIR: str = 'figures'
FIG_DPI: int = 150
FIG_WIDTH: float = 10.0
FIG_HEIGHT: float = 6.0
RANDOM_SEED: int = 42
N_REPEATS: int = 1
BAR_FIG_WIDTH: float = 12.0
RADAR_FIG_SIZE: float = 8.0


def _plot_grouped_bar(
    df: pd.DataFrame,
    metric: str,
    methods: list[str],
    has_setting: bool,
    by_setting: bool,
    path: str,
    title: str,
) -> None:
    """Save a grouped bar chart for one metric."""
    fig_w = BAR_FIG_WIDTH if by_setting else FIG_WIDTH
    fig, ax = plt.subplots(figsize=(fig_w, FIG_HEIGHT))

    metric_rows = df[df["metric"] == metric].copy()

    if by_setting and has_setting:
        settings = sorted(metric_rows["setting"].dropna().unique().tolist())
        n_methods = len(methods)
        n_settings = len(settings)
        bar_width = 0.8 / (n_methods + 0.5)
        x = np.arange(n_settings)
        colors = plt.cm.Set2(np.linspace(0, 1, max(n_methods, 3)))
        for i, method in enumerate(methods):
            vals = []
            errs = []
            for s in settings:
                row = metric_rows[(metric_rows["method"] == method) & (metric_rows["setting"] == s)]
                vals.append(float(row["value"].mean()) if not row.empty else 0.0)
                errs.append(float(row["std_dev"].mean()) if "std_dev" in row.columns and not row.empty else 0.0)
            offset = (i - n_methods / 2 + 0.5) * bar_width
            ax.bar(x + offset, vals, bar_width, label=method, color=colors[i], yerr=errs, capsize=2)
        ax.set_xticks(x)
        ax.set_xticklabels(settings, rotation=30, ha="right", fontsize=8)
        ax.set_xlabel("Setting")
    else:
        agg = metric_rows[metric_rows["setting"].isna() | (metric_rows["setting"] == "")]
        if agg.empty:
            agg = metric_rows
        vals = []
        errs = []
        for method in methods:
            row = agg[agg["method"] == method]
            vals.append(float(row["value"].mean()) if not row.empty else 0.0)
            errs.append(float(row["std_dev"].mean()) if "std_dev" in row.columns and not row.empty else 0.0)
        x = np.arange(len(methods))
        colors = plt.cm.Set2(np.linspace(0, 1, max(len(methods), 3)))
        ax.bar(x, vals, 0.6, yerr=errs, capsize=4, tick_label=methods, color=colors[:len(methods)])
        ax.set_xlabel("Method")

    ax.set_ylabel("Value")
    ax.set_title(title)
    ax.legend(loc="best")
    fig.tight_layout()
    fig.savefig(path, dpi=FIG_DPI)
    plt.close(fig)


def _plot_radar(
    df: pd.DataFrame,
    methods: list[str],
    metrics: list[str],
) -> None:
    """Save a radar chart overlaying all metrics for each method."""
    n_metrics = len(metrics)
    if n_metrics < 3:
        return

    angles = np.linspace(0, 2 * np.pi, n_metrics, endpoint=False).tolist()
    angles += angles[:1]

    fig, ax = plt.subplots(
        figsize=(RADAR_FIG_SIZE, RADAR_FIG_SIZE),
        subplot_kw=dict(polar=True),
    )

    agg_df = df[df["setting"].isna() | (df["setting"] == "")] if "setting" in df.columns else df
    if agg_df.empty:
        agg_df = df

    colors = plt.cm.Set2(np.linspace(0, 1, max(len(methods), 3)))

    for i, method in enumerate(methods):
        values = []
        for metric in metrics:
            row = agg_df[(agg_df["method"] == method) & (agg_df["metric"] == metric)]
            values.append(float(row["value"].mean()) if not row.empty else 0.0)
        values += values[:1]
        ax.plot(angles, values, "o-", linewidth=2, label=method, color=colors[i])
        ax.fill(angles, values, alpha=0.1, color=colors[i])

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(metrics, fontsize=9)
    ax.set_title("Radar Chart — Method Comparison Across Metrics", pad=20)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1))
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "radar_all_metrics.png"), dpi=FIG_DPI, bbox_inches="tight")
    plt.close(fig)


def _plot_heatmap(
    df: pd.DataFrame,
    methods: list[str],
    metrics: list[str],
) -> None:
    """Save a heatmap of methods x metrics aggregate values."""
    agg_df = df[df["setting"].isna() | (df["setting"] == "")] if "setting" in df.columns else df
    if agg_df.empty:
        agg_df = df

    matrix = []
    for method in methods:
        row_vals = []
        for metric in metrics:
            row = agg_df[(agg_df["method"] == method) & (agg_df["metric"] == metric)]
            row_vals.append(float(row["value"].mean()) if not row.empty else 0.0)
        matrix.append(row_vals)

    matrix_arr = np.array(matrix)

    fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
    im = ax.imshow(matrix_arr, cmap="YlOrRd", aspect="auto")

    ax.set_xticks(np.arange(len(metrics)))
    ax.set_yticks(np.arange(len(methods)))
    ax.set_xticklabels(metrics, rotation=30, ha="right", fontsize=9)
    ax.set_yticklabels(methods, fontsize=9)
    ax.set_title("Heatmap — Methods x Metrics (Aggregate)")

    for i_row in range(len(methods)):
        for i_col in range(len(metrics)):
            val = matrix_arr[i_row, i_col]
            text_color = "white" if val < (matrix_arr.min() + matrix_arr.max()) / 2 else "black"
            ax.text(i_col, i_row, f"{val:.3f}", ha="center", va="center", fontsize=8, color=text_color)

    fig.colorbar(im, ax=ax, shrink=0.8, label="Value")
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, "heatmap_summary.png"), dpi=FIG_DPI)
    plt.close(fig)


def generate_figures() -> None:
    """Read results.csv and write comparison figures (bar, radar, heatmap) into FIGURES_DIR."""
    if not os.path.isfile(RESULTS_CSV):
        print(f"Warning: {RESULTS_CSV} not found, skipping figure generation.", file=sys.stderr)
        return

    try:
        df = pd.read_csv(RESULTS_CSV)
    except Exception as exc:
        print(f"Warning: could not read {RESULTS_CSV}: {exc}", file=sys.stderr)
        return

    if df.empty:
        print(f"Warning: {RESULTS_CSV} is empty, skipping figure generation.", file=sys.stderr)
        return

    os.makedirs(FIGURES_DIR, exist_ok=True)

    methods = sorted(df["method"].unique().tolist())
    metrics = [m for m in METRIC_LIST if m in df["metric"].unique()]

    if not metrics:
        print(f"Warning: no expected metrics found in {RESULTS_CSV}.", file=sys.stderr)
        return

    has_setting = "setting" in df.columns and df["setting"].notna().any()

    for metric in metrics:
        _plot_grouped_bar(
            df, metric, methods, has_setting, False,
            os.path.join(FIGURES_DIR, f"metrics_bar_{metric}.png"),
            f"{metric} — Aggregate Comparison",
        )

    if has_setting:
        for metric in metrics:
            _plot_grouped_bar(
                df, metric, methods, True, True,
                os.path.join(FIGURES_DIR, f"metrics_by_setting_{metric}.png"),
                f"{metric} — By Experimental Setting",
            )

    _plot_radar(df, methods, metrics)
    _plot_heatmap(df, methods, metrics)
