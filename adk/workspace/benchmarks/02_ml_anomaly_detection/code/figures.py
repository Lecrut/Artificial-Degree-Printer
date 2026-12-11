"""Reads results.csv and produces all thesis figures comparing anomaly detection methods across metrics, showing performance distributions and subspace ensemble behavior."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pathlib

_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_FIG_DPI: int = 150
_RESULTS_CSV: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_COLOR_PALETTE: str = 'Set1'
_METRICS: tuple[str, ...] = ('precision', 'recall', 'f1_score', 'detection_delay')
_METHOD_ORDER: tuple[str, ...] = ('random_subspace', 'zscore')
_BOX_WIDTH: float = 0.5
_BAR_WIDTH: float = 0.35


def create_figures() -> None:
    """Read results.csv, create figures/ directory, and write all thesis figures into it.

    Reads the tidy CSV with columns method, metric, value and optionally std_dev,
    n_runs, setting. Produces box-plot comparison figures per metric with overlaid
    data points, and a bar-chart F1 comparison with error bars. Saves PNGs.
    """
    results_path = pathlib.Path(_RESULTS_CSV)
    if not results_path.exists():
        return
    df = pd.read_csv(results_path)
    if df.empty:
        return
    pathlib.Path(_FIGURES_DIR).mkdir(parents=True, exist_ok=True)
    sns.set_style('whitegrid')
    sns.set_context('talk')
    metrics_present = [m for m in _METRICS if m in df['metric'].unique()]
    if not metrics_present:
        return
    methods_present = [m for m in _METHOD_ORDER if m in df['method'].unique()]
    if len(methods_present) < 2:
        methods_present = sorted(df['method'].unique())
    for metric in metrics_present:
        _plot_boxplot_metric(df, metric, methods_present)
    _plot_bar_chart(df, methods_present)


def _plot_boxplot_metric(df: pd.DataFrame, metric: str, methods_present: list[str]) -> None:
    """Produce box-plot with overlaid data points comparing methods for one metric."""
    metric_df = df[df['metric'] == metric].copy()
    if metric_df.empty:
        return
    fig, ax = plt.subplots(1, 1, figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    plot_data = metric_df[metric_df['method'].isin(methods_present)]
    if plot_data.empty:
        plt.close(fig)
        return
    sns.boxplot(data=plot_data, x='method', y='value', hue='method',
                ax=ax, palette=_COLOR_PALETTE, width=_BOX_WIDTH,
                legend=False, fliersize=0, order=methods_present)
    sns.stripplot(data=plot_data, x='method', y='value',
                  ax=ax, color='black', size=4, alpha=0.5, jitter=True,
                  order=methods_present)
    ax.set_xlabel('Method')
    ax.set_ylabel(metric)
    ax.set_title(f'{metric} distribution by method', fontweight='bold')
    sns.despine()
    fig.tight_layout()
    out_path = pathlib.Path(_FIGURES_DIR) / f'boxplot_{metric}.png'
    fig.savefig(out_path, dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)


def _plot_bar_chart(df: pd.DataFrame, methods_present: list[str]) -> None:
    """Bar chart comparing mean f1_score with std_dev error bars across methods."""
    f1_agg = df[(df['metric'] == 'f1_score') & df['setting'].isna()].copy()
    if f1_agg.empty:
        return
    methods_in_data = [m for m in methods_present if m in f1_agg['method'].unique()]
    if not methods_in_data:
        return
    f1_plot = f1_agg[f1_agg['method'].isin(methods_in_data)]
    fig, ax = plt.subplots(1, 1, figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x_pos = np.arange(len(methods_in_data))
    means = []
    std_devs = []
    for method in methods_in_data:
        row = f1_plot[f1_plot['method'] == method].iloc[0]
        means.append(float(row['value']))
        std_val = row.get('std_dev', 0.0)
        std_devs.append(float(std_val) if not pd.isna(std_val) else 0.0)
    colors = sns.color_palette(_COLOR_PALETTE, len(methods_in_data))
    ax.bar(x_pos, means, yerr=std_devs, capsize=5, width=_BAR_WIDTH,
           color=colors, edgecolor='black', linewidth=0.8, zorder=3)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(methods_in_data)
    ax.set_xlabel('Method')
    ax.set_ylabel('F1-score')
    ax.set_title('F1-score comparison (mean ± std)', fontweight='bold')
    ax.set_ylim(0, 1.05)
    sns.despine()
    fig.tight_layout()
    out_path = pathlib.Path(_FIGURES_DIR) / 'f1_comparison.png'
    fig.savefig(out_path, dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)
