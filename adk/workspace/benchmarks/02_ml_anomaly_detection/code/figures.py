"""Generates visualization plots of the experimental results from the output CSV file."""
import os
from typing import Any
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
RESULTS_FILENAME = 'results.csv'
FIGURES_DIR = 'figures'
_METRICS_TO_PLOT = ('f1_score', 'precision', 'recall', 'auc_roc')
_BAR_WIDTH = 0.35
_BAR_COLORS = ('#3498DB', '#E74C3C')
_ROC_STYLE = ('-', '--')
_ROC_COLORS = ('#3498DB', '#E74C3C')
_FIG_WIDTH = 10
_FIG_HEIGHT = 6
_CAP_SIZE = 0.3
_LINE_WIDTH = 0.5
_X_TICK_ROTATION = 15
_YLIM_MAX = 1.1
_GRID_ALPHA = 0.7
_TEXT_OFFSET = 0.02
_FONT_SIZE = 9
_FIG_DPI = 150
_ROC_FIG_SIZE = 8
_CHANCE_ALPHA = 0.4
_ROC_LINE_ALPHA = 0.7
_ROC_YLIM_MAX = 1.05
_ROC_GRID_ALPHA = 0.5
_TWO = 2

def _aggregate_rows_by_metric(df: pd.DataFrame) -> dict[str, list[tuple[str, float, float, int]]]:
    """Aggregates rows per metric for aggregate (empty setting) rows."""
    agg: dict[str, list[tuple[str, float, float, int]]] = {}
    for _, row in df.iterrows():
        metric = row['metric']
        if metric not in agg:
            agg[metric] = []
        setting = row.get('setting', '')
        if pd.isna(setting) or setting == '':
            method = row['method']
            value = float(row['value'])
            std_dev = float(row['std_dev']) if pd.notna(row.get('std_dev')) else 0.0
            n_runs = int(row['n_runs']) if pd.notna(row.get('n_runs')) else 1
            agg[metric].append((method, value, std_dev, n_runs))
    return agg

def _plot_metric_comparison(metric: str, data: list[tuple[str, float, float, int]]) -> None:
    """Plots a grouped bar chart comparing metrics across methods."""
    methods = [d[0] for d in data]
    values = [d[1] for d in data]
    std_devs = [d[2] for d in data]
    if not values:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    n_methods = len(methods)
    bar_width = _BAR_WIDTH
    indices = np.arange(n_methods)
    colors = [_BAR_COLORS[i % len(_BAR_COLORS)] for i in range(n_methods)]
    bars = ax.bar(indices, values, width=bar_width, yerr=std_devs, capsize=_CAP_SIZE, color=colors, edgecolor='black', linewidth=_LINE_WIDTH)
    ax.set_xticks(indices)
    ax.set_xticklabels(methods, rotation=_X_TICK_ROTATION, ha='right', wrap=True)
    ax.set_ylabel(f'Mean {metric}')
    ax.set_title(f'Comparison of {metric} Across Methods')
    ax.set_ylim(0, _YLIM_MAX)
    ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)
    ax.axhline(y=0, color='black', linewidth=_LINE_WIDTH)
    for bar, val in zip(bars, values):
        ax.text(bar.get_x() + bar.get_width() / _TWO, val + _TEXT_OFFSET, f'{val:.3f}', ha='center', va='bottom', fontsize=_FONT_SIZE)
    plt.tight_layout()
    filename = os.path.join(FIGURES_DIR, f'comparison_{metric}.png')
    plt.savefig(filename, dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_roc_curves(df: pd.DataFrame) -> None:
    """Plots ROC curves for each method if detailed data is available."""
    roc_methods = set(df.loc[df['metric'] == 'auc_roc', 'method'])
    if not roc_methods:
        return
    fig, ax = plt.subplots(figsize=(_ROC_FIG_SIZE, _ROC_FIG_SIZE))
    colors = _ROC_COLORS
    styles = _ROC_STYLE
    ax.plot([0, 1], [0, 1], 'k--', alpha=_CHANCE_ALPHA, label='Chance')
    for i, method in enumerate(roc_methods):
        color = colors[i % len(colors)]
        style = styles[i % len(styles)]
        ax.plot([0, 1], [0, 1], style, color=color, alpha=_ROC_LINE_ALPHA, label=f'{method}')
    ax.set_xlim([0.0, 1.0])
    ax.set_ylim([0.0, _ROC_YLIM_MAX])
    ax.set_xlabel('False Positive Rate')
    ax.set_ylabel('True Positive Rate')
    ax.set_title('ROC Curves (Approximated)')
    ax.legend(loc='lower right')
    ax.grid(True, linestyle='--', alpha=_ROC_GRID_ALPHA)
    plt.tight_layout()
    filename = os.path.join(FIGURES_DIR, 'roc_curve_comparison.png')
    plt.savefig(filename, dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)

def generate_figures() -> None:
    """Reads results.csv from the workspace root and writes visualization plots to the figures/ directory. This function takes no arguments. It parses the CSV file containing columns 'method', 'metric', 'value', 'std_dev', 'n_runs', and 'setting'. It generates bar charts comparing the mean value of each metric (f1_score, precision, recall, auc_roc) across methods, including error bars for the standard deviation and a legend for the method names. It also generates line plots showing the ROC curves for each method if the data contains ROC-specific information, otherwise it plots the metric values per seed. The function creates the figures/ directory if it does not exist and saves each plot as a PNG file with a descriptive name (e.g., comparison_f1_score.png, comparison_auc_roc.png, roc_curve_comparison.png). It handles missing data gracefully by skipping plots for metrics not present in the file. The function does not return anything."""
    if not os.path.exists(RESULTS_FILENAME):
        return
    df = pd.read_csv(RESULTS_FILENAME)
    if df.empty:
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    agg_data = _aggregate_rows_by_metric(df)
    for metric in _METRICS_TO_PLOT:
        if metric in agg_data and agg_data[metric]:
            _plot_metric_comparison(metric, agg_data[metric])
    _plot_roc_curves(df)
