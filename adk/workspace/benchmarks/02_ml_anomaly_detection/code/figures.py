"""Reads results.csv and results_raw.csv and produces comparison figures (bar plots with error bars and individual run points, ROC curves) saved to figures/."""
import warnings
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
from parameters import FIGURE_DPI, FIGURE_FORMAT
_COLOR_SCHEME: dict[str, str] = {'zscore': '#4c72b0', 'rss_low': '#dd8452', 'rss_mid': '#55a868', 'rss_high': '#c44e52', 'adaptive_rss': '#8172b2'}
_DEFAULT_COLOR: str = '#666666'
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_JITTER_RANGE: float = 0.08
_MARKERSIZE: float = 20.0
_ALPHA: float = 0.6

def _get_method_color(method: str) -> str:
    """Return the assigned colour for a method name."""
    return _COLOR_SCHEME.get(method, _DEFAULT_COLOR)

def _plot_metric_comparison(df_aggregated: pd.DataFrame, df_raw: pd.DataFrame, metric_name: str, filename: str) -> str:
    """Bar chart comparing a metric across methods with error bars and individual run points.

    Args:
        df_aggregated: Aggregated results with columns method, metric, value, std_dev.
        df_raw: Per-run results with columns method, metric, value, seed.
        metric_name: The metric name to plot.
        filename: Output filename stem.

    Returns:
        Path to the saved figure.
    """
    metric_agg = df_aggregated[df_aggregated['metric'] == metric_name]
    if 'setting' in metric_agg.columns:
        setting_col = metric_agg['setting'].fillna('').astype(str).str.strip()
        metric_agg = metric_agg[setting_col == '']
    metric_agg = metric_agg.groupby('method', as_index=False).agg(value=('value', 'mean'), std_dev=('std_dev', lambda x: x.dropna().mean() if x.dropna().shape[0] > 0 else 0.0))
    metric_raw = df_raw[df_raw['metric'] == metric_name]
    if metric_agg.empty:
        raise ValueError(f"No aggregate data found for metric '{metric_name}' in results.csv")
    methods = sorted(metric_agg['method'].unique())
    means: list[float] = []
    stds: list[float] = []
    run_values: list[list[float]] = []
    for method in methods:
        method_rows = metric_agg[metric_agg['method'] == method]
        mean_val = float(method_rows['value'].mean())
        if 'std_dev' in method_rows.columns:
            std_vals = method_rows['std_dev'].dropna()
            std_val = float(std_vals.mean()) if not std_vals.empty else 0.0
        else:
            std_val = 0.0
        means.append(mean_val)
        stds.append(std_val)
        raw_method = metric_raw[metric_raw['method'] == method]
        run_values.append(raw_method['value'].tolist())
    x = np.arange(len(methods))
    width = 0.6
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    colors = [_get_method_color(m) for m in methods]
    ax.bar(x, means, width, yerr=stds, capsize=5, color=colors, edgecolor='black', linewidth=0.5)
    for i, (method_vals, color) in enumerate(zip(run_values, colors)):
        if method_vals:
            jitter = np.linspace(-_JITTER_RANGE, _JITTER_RANGE, len(method_vals))
            ax.scatter(np.full(len(method_vals), i) + jitter, method_vals, color='black', zorder=5, s=_MARKERSIZE, alpha=_ALPHA)
    ax.set_xlabel('Method')
    ax.set_ylabel(metric_name)
    ax.set_title(f'{metric_name} Comparison Across Methods')
    ax.set_xticks(x)
    ax.set_xticklabels(methods)
    ax.set_ylim(bottom=0)
    fig.tight_layout()
    path = os.path.join('figures', f'{filename}.{FIGURE_FORMAT}')
    fig.savefig(path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    return path

def _plot_subspace_sensitivity(df_aggregated: pd.DataFrame, df_raw: pd.DataFrame) -> str:
    """Grouped bar chart showing how subspace_fraction settings affect f1_score for the static_rss method.

    Args:
        df_aggregated: Aggregated results with columns method, metric, value, setting.
        df_raw: Per-run results.

    Returns:
        Path to the saved figure.
    """
    rss_methods = ['static_rss']
    metric_name = 'f1_score'
    subset = df_aggregated[df_aggregated['method'].isin(rss_methods) & (df_aggregated['metric'] == metric_name)]
    if 'setting' not in subset.columns:
        raise ValueError('No setting column found for subspace sensitivity analysis.')
    setting_col = subset['setting'].fillna('').astype(str).str.strip()
    subset = subset[setting_col != '']
    if subset.empty:
        raise ValueError('No setting-grouped data found for subspace sensitivity analysis.')
    subset = subset.groupby(['method', 'setting'], as_index=False).agg(value=('value', 'mean'), std_dev=('std_dev', lambda x: x.dropna().mean() if x.dropna().shape[0] > 0 else 0.0))
    settings = sorted(subset['setting'].unique())
    methods_present = [m for m in rss_methods if m in subset['method'].unique()]
    if not methods_present:
        raise ValueError('No RSS method data found for subspace sensitivity analysis.')
    n_methods = len(methods_present)
    n_settings = len(settings)
    bar_width = 0.6 / n_methods
    x = np.arange(n_settings)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for i, method in enumerate(methods_present):
        means: list[float] = []
        stds: list[float] = []
        run_values: list[list[float]] = []
        for setting in settings:
            rows = subset[(subset['method'] == method) & (subset['setting'] == setting)]
            if rows.empty:
                means.append(0.0)
                stds.append(0.0)
                run_values.append([])
            else:
                means.append(float(rows['value'].mean()))
                if 'std_dev' in rows.columns:
                    std_vals = rows['std_dev'].dropna()
                    stds.append(float(std_vals.mean()) if not std_vals.empty else 0.0)
                else:
                    stds.append(0.0)
                raw_sub = df_raw[(df_raw['method'] == method) & (df_raw['metric'] == metric_name)]
                if 'setting' in raw_sub.columns:
                    raw_sub = raw_sub[raw_sub['setting'] == setting]
                run_values.append(raw_sub['value'].tolist())
        color = _get_method_color(method)
        offset = (i - (n_methods - 1) / 2.0) * bar_width
        ax.bar(x + offset, means, bar_width, yerr=stds, capsize=3, color=color, label=method, edgecolor='black', linewidth=0.5)
        for j, vals in enumerate(run_values):
            if vals:
                jitter = np.linspace(-bar_width * 0.3, bar_width * 0.3, len(vals))
                ax.scatter(np.full(len(vals), j + offset) + jitter, vals, color='black', zorder=5, s=_MARKERSIZE, alpha=_ALPHA)
    ax.set_xlabel('Subspace Fraction Setting')
    ax.set_ylabel('F1 Score')
    ax.set_title('Subspace Sensitivity Analysis (static_rss, F1 Score)')
    ax.set_xticks(x)
    ax.set_xticklabels(settings)
    ax.set_ylim(bottom=0)
    ax.legend(loc='upper right')
    fig.tight_layout()
    path = os.path.join('figures', f'subspace_sensitivity.{FIGURE_FORMAT}')
    fig.savefig(path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    return path

def _plot_stability(df_raw: pd.DataFrame, metric_name: str) -> str:
    """Box-plot of per-run metric values across seeds for each method.

    Args:
        df_raw: Per-run results with columns method, metric, value.
        metric_name: The metric to plot.

    Returns:
        Path to the saved figure.
    """
    metric_raw = df_raw[df_raw['metric'] == metric_name]
    if metric_raw.empty:
        raise ValueError(f"No raw data found for metric '{metric_name}' in results_raw.csv")
    methods = sorted(metric_raw['method'].unique())
    data = [metric_raw[metric_raw['method'] == m]['value'].dropna().values for m in methods]
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    bp = ax.boxplot(data, patch_artist=True, widths=0.6)
    ax.set_xticks(np.arange(1, len(methods) + 1))
    ax.set_xticklabels(methods)
    for patch, method in zip(bp['boxes'], methods):
        patch.set_facecolor(_get_method_color(method))
        patch.set_alpha(0.7)
    for i, method_vals in enumerate(data):
        if len(method_vals) > 0:
            jitter = np.linspace(-_JITTER_RANGE, _JITTER_RANGE, len(method_vals))
            ax.scatter(np.full(len(method_vals), i + 1) + jitter, method_vals, color='black', zorder=5, s=_MARKERSIZE, alpha=_ALPHA)
    ax.set_xlabel('Method')
    ax.set_ylabel(metric_name)
    ax.set_title(f'Stability Analysis: {metric_name} Across Repetitions')
    fig.tight_layout()
    path = os.path.join('figures', f'stability_{metric_name}.{FIGURE_FORMAT}')
    fig.savefig(path, dpi=FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)
    return path

def generate_figures() -> None:
    """Reads results.csv and results_raw.csv from the current working directory and writes all figures into figures/, creating the directory if it does not exist.

    Produces the following figures using private helper functions:
    (1) _plot_metric_comparison for metrics f1_score, auc_roc, and point_adjusted_f1;
    (2) _plot_subspace_sensitivity for RSS variants' f1_score by subspace_fraction;
    (3) _plot_stability for each metric across repetitions.
    Figure format and DPI are taken from parameters.FIGURE_FORMAT and parameters.FIGURE_DPI.
    Returns None.
    """
    if not os.path.isfile('results.csv'):
        raise FileNotFoundError('results.csv not found in the current working directory.')
    df_aggregated = pd.read_csv('results.csv')
    if df_aggregated.empty:
        raise ValueError('results.csv is empty — no data to plot.')
    if not os.path.isfile('results_raw.csv'):
        raise FileNotFoundError('results_raw.csv not found in the current working directory.')
    df_raw = pd.read_csv('results_raw.csv')
    if df_raw.empty:
        raise ValueError('results_raw.csv is empty — no data to plot.')
    os.makedirs('figures', exist_ok=True)
    _plot_metric_comparison(df_aggregated, df_raw, 'f1_score', 'f1_comparison')
    _plot_metric_comparison(df_aggregated, df_raw, 'auc_roc', 'auc_roc_comparison')
    _plot_metric_comparison(df_aggregated, df_raw, 'point_adjusted_f1', 'pa_f1_comparison')
    try:
        _plot_subspace_sensitivity(df_aggregated, df_raw)
    except ValueError as exc:
        warnings.warn(f'Skipping subspace_sensitivity figure: {exc}', stacklevel=1)
    for metric_name in ('f1_score', 'auc_roc', 'point_adjusted_f1'):
        try:
            _plot_stability(df_raw, metric_name)
        except ValueError as exc:
            warnings.warn(f'Skipping stability figure for {metric_name}: {exc}', stacklevel=1)
