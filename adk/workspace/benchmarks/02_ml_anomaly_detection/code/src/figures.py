"""Generates performance comparison and variance analysis figures from the experiment results."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from src.parameters import FIGURE_SIZE, FIGURE_DPI

METRIC_F1 = 'F1_score'
METRIC_SENSITIVITY = 'Sensitivity'
METRIC_FPR = 'False_Positive_Rate'
METRICS = [METRIC_F1, METRIC_SENSITIVITY, METRIC_FPR]
RESULTS_FILE = 'results.csv'
FIGURES_DIR = 'figures'
PERF_FIG_NAME = 'performance_comparison.png'
VAR_FIG_NAME = 'variance_analysis.png'

BAR_WIDTH: float = 0.35
ERROR_CAPSIZE: int = 5
N_METHODS_OFFSET: int = 2
COLOR_MAP_SIZE: int = 2
COLOR_0: str = '#1f77b4'
COLOR_1: str = '#ff7f0e'


def _load_results() -> pd.DataFrame:
    """Loads the tidy results CSV from the workspace root."""
    return pd.read_csv(RESULTS_FILE)


def _aggregate_by_method(data: pd.DataFrame, metric: str) -> dict[str, tuple[float, float]]:
    """Returns mean and std of a metric for each method, aggregated over settings and runs."""
    subset = data[data['metric'] == metric]
    if 'setting' in subset.columns:
        subset = subset[subset['setting'].isna() | (subset['setting'] == '')]
    if subset.empty:
        grouped = data[data['metric'] == metric].groupby('method')['value']
        if not grouped.groups:
            return {}
        return {m: (grouped.get_group(m).mean(), grouped.get_group(m).std(ddof=0)) for m in grouped.groups}
    means: dict[str, float] = {}
    stds: dict[str, float] = {}
    for method, grp in subset.groupby('method'):
        means[method] = float(grp['value'].mean())
        if 'std_dev' in grp.columns:
            stds[method] = float(grp['std_dev'].mean())
        else:
            stds[method] = float(grp['value'].std(ddof=0))
    return {m: (means[m], stds[m]) for m in means}


def generate_figures() -> None:
    """Loads results.csv from the workspace root and generates figures in the 'figures/' directory.
    Creates 'performance_comparison.png' showing the mean metric values (F1_score, Sensitivity, False_Positive_Rate)
    for each detection method (ensemble_detector, zscore_detector), and 'variance_analysis.png' showing
    the standard deviation of these metrics to assess stability. Returns None.
    """
    data = _load_results()
    os.makedirs(FIGURES_DIR, exist_ok=True)
    
    fig, ax = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI)
    x = np.arange(len(METRICS))
    methods = sorted(data['method'].unique())
    colors = [COLOR_0, COLOR_1]
    
    for i, method in enumerate(methods):
        means: list[float] = []
        stds: list[float] = []
        for metric in METRICS:
            agg = _aggregate_by_method(data, metric)
            if method in agg:
                means.append(agg[method][0])
                stds.append(agg[method][1])
            else:
                means.append(0.0)
                stds.append(0.0)
        
        offset = (i - (len(methods) - 1) / N_METHODS_OFFSET) * BAR_WIDTH
        ax.bar(x + offset, means, BAR_WIDTH, yerr=stds, capsize=ERROR_CAPSIZE, label=method, color=colors[i % COLOR_MAP_SIZE])
    
    ax.set_ylabel('Mean Value')
    ax.set_title('Performance Comparison of Anomaly Detectors')
    ax.set_xticks(x)
    ax.set_xticklabels(METRICS)
    ax.legend()
    plt.tight_layout()
    
    perf_path = os.path.join(FIGURES_DIR, PERF_FIG_NAME)
    plt.savefig(perf_path)
    plt.close()
    
    fig2, ax2 = plt.subplots(figsize=FIGURE_SIZE, dpi=FIGURE_DPI)
    for i, method in enumerate(methods):
        stds: list[float] = []
        for metric in METRICS:
            agg = _aggregate_by_method(data, metric)
            if method in agg:
                stds.append(agg[method][1])
            else:
                stds.append(0.0)
        
        offset = (i - (len(methods) - 1) / N_METHODS_OFFSET) * BAR_WIDTH
        ax2.bar(x + offset, stds, BAR_WIDTH, label=method, color=colors[i % COLOR_MAP_SIZE])
    
    ax2.set_ylabel('Standard Deviation')
    ax2.set_title('Variance Analysis of Detector Metrics')
    ax2.set_xticks(x)
    ax2.set_xticklabels(METRICS)
    ax2.legend()
    plt.tight_layout()
    
    var_path = os.path.join(FIGURES_DIR, VAR_FIG_NAME)
    plt.savefig(var_path)
    plt.close()
