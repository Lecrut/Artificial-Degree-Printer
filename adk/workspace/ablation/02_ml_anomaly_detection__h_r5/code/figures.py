"""Read results.csv and produce publication-quality figures comparing anomaly detection methods: bar charts with error bars for key metrics and a heatmap of F1 across anomaly types and subspace fractions."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
from parameters import LABELS

_RESULTS_PATH = Path('results.csv')
_FIGURES_DIR = Path('figures')
_FIG_DPI = 150
_FIG_WIDTH = 12
_FIG_HEIGHT = 4
_HEATMAP_FIGSIZE = (8, 5)
_METRICS_ORDER = ['f1_score', 'precision', 'recall', 'auroc']


def create_figures() -> None:
    """Read 'results.csv' from the workspace root and generate publication-quality figures saved into the 'figures/' directory."""
    if not _RESULTS_PATH.exists():
        raise FileNotFoundError(f'Results file not found: {_RESULTS_PATH}')
    df = pd.read_csv(_RESULTS_PATH)
    if df.empty:
        raise ValueError('results.csv is empty')
    _FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    _create_bar_charts(df)
    _create_heatmap(df)


def _create_bar_charts(df: pd.DataFrame) -> None:
    """Create bar charts comparing metrics between methods with error bars."""
    methods = sorted(df['method'].unique())
    available_metrics = [m for m in _METRICS_ORDER if m in df['metric'].unique()]
    n_metrics = len(available_metrics)
    if n_metrics == 0:
        return
    fig, axes = plt.subplots(1, n_metrics, figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    if n_metrics == 1:
        axes = [axes]
    method_labels = [LABELS.get(m, m.replace('_', ' ')) for m in methods]
    colors = sns.color_palette('colorblind', n_colors=len(methods))
    for idx, metric in enumerate(available_metrics):
        ax = axes[idx]
        metric_df = df[df['metric'] == metric]
        means = []
        stds = []
        for method in methods:
            method_vals = metric_df.loc[metric_df['method'] == method, 'value']
            if method_vals.empty:
                means.append(0.0)
                stds.append(0.0)
            else:
                means.append(float(method_vals.mean()))
                stds.append(float(method_vals.std(ddof=1)) if len(method_vals) > 1 else 0.0)
        means_arr = np.array(means)
        stds_arr = np.array(stds)
        if np.all(means_arr == 0.0):
            continue
        x_pos = np.arange(len(methods))
        bars = ax.bar(x_pos, means_arr, yerr=stds_arr, color=[colors[i] for i in range(len(methods))], capsize=4, edgecolor='black', linewidth=0.5)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(method_labels, fontsize=9)
        ax.set_ylabel(LABELS.get(metric, metric.replace('_', ' ')))
        ax.spines['top'].set_visible(False)
        ax.spines['right'].set_visible(False)
    plt.tight_layout()
    fig.savefig(_FIGURES_DIR / 'bar_charts_metrics.png', dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)


def _create_heatmap(df: pd.DataFrame) -> None:
    """Create a grouped heatmap of F1 score by anomaly type and subspace fraction."""
    if 'setting' not in df.columns:
        return
    rs_df = df[(df['method'] == 'random_subspace') & (df['metric'] == 'f1_score') & df['setting'].notna() & (df['setting'] != '')].copy()
    if rs_df.empty:
        return

    def _extract_setting(row: pd.Series, key: str) -> str:
        """Extract a single key=value pair from the setting column."""
        setting_str = str(row['setting'])
        for pair in setting_str.split(';'):
            if '=' in pair:
                k, v = pair.split('=', 1)
                if k.strip() == key:
                    return v.strip()
        return ''
    rs_df['anomaly_type'] = rs_df.apply(lambda r: _extract_setting(r, 'anomaly_type'), axis=1)
    rs_df['subspace_fraction'] = rs_df.apply(lambda r: _extract_setting(r, 'subspace_fraction'), axis=1)
    rs_df = rs_df[(rs_df['anomaly_type'] != '') & (rs_df['subspace_fraction'] != '')]
    if rs_df.empty:
        return
    pivot = rs_df.pivot_table(values='value', index='anomaly_type', columns='subspace_fraction', aggfunc='mean')
    if pivot.empty:
        return
    row_labels = [LABELS.get(v, str(v).replace('_', ' ')) for v in pivot.index]
    col_labels = [LABELS.get(v, str(v).replace('_', ' ')) for v in pivot.columns]
    pivot = pivot.copy()
    pivot.index = row_labels
    pivot.columns = col_labels
    fig, ax = plt.subplots(figsize=_HEATMAP_FIGSIZE)
    sns.heatmap(pivot, annot=True, fmt='.3f', cmap='YlOrRd', linewidths=0.5, ax=ax)
    ax.set_xlabel(LABELS.get('subspace_fraction', 'subspace fraction'))
    ax.set_ylabel(LABELS.get('anomaly_type', 'anomaly type'))
    fig.savefig(_FIGURES_DIR / 'heatmap_f1_anomaly_type_subspace.png', dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)
