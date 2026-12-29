"""Read results.csv and produce convergence curves and comparison bar charts, saving all figures to the figures/ directory."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from parameters import LABELS
from parameters import METHODS
RESULTS_CSV: str = 'results.csv'
FIGURES_DIR: str = 'figures'
_TOLERANCE: float = 1e-09
_LINE_WIDTH: float = 1.5
_ALPHA_FILL: float = 0.2
_BAR_WIDTH: float = 0.25
_MARKER_SIZE: float = 4
_PER_ROUND_METRICS: list[str] = ['round_test_accuracy', 'round_loss_variance']

def plot_all() -> None:
    """Read RESULTS_CSV, produce convergence curves and bar charts, save to FIGURES_DIR."""
    if not os.path.exists(RESULTS_CSV):
        print(f'File {RESULTS_CSV} not found – skipping figure generation.')
        return
    df = pd.read_csv(RESULTS_CSV)
    if df.empty:
        print(f'File {RESULTS_CSV} is empty – skipping figure generation.')
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    sns.set_theme()
    df = _parse_settings(df)
    alpha_levels = sorted(df['alpha'].dropna().unique())
    for alpha in alpha_levels:
        for metric in _PER_ROUND_METRICS:
            _plot_convergence(df, alpha, metric)
    for alpha in alpha_levels:
        _plot_bar_chart(df, alpha)

def _parse_settings(df: pd.DataFrame) -> pd.DataFrame:
    """Extract alpha, round, and dropout_rate keys from the semicolon-delimited setting column."""
    df = df.copy()
    setting_str = df['setting'].fillna('')
    for key in ('alpha', 'round', 'dropout_rate'):
        col_name = key
        extracted = setting_str.apply(lambda s: _extract_key(s, key))
        df[col_name] = extracted
    df['alpha'] = pd.to_numeric(df['alpha'], errors='coerce')
    df['round'] = pd.to_numeric(df['round'], errors='coerce')
    return df

def _extract_key(setting: str, key: str) -> str:
    """Extract a single value for *key* from a semicolon-delimited key=value string."""
    if not isinstance(setting, str):
        return ''
    for pair in setting.split(';'):
        if '=' in pair:
            k, _, v = pair.partition('=')
            if k.strip() == key:
                return v.strip()
    return ''

def _plot_convergence(df: pd.DataFrame, alpha: float, metric: str) -> None:
    """Draw convergence curves (mean ± 1 std) for one alpha level and one per-round metric."""
    sub = df[(df['metric'] == metric) & df['round'].notna() & (df['alpha'] == alpha)]
    if sub.empty:
        return
    fig, ax = plt.subplots()
    plotted_any = False
    for method in METHODS:
        mdata = sub[sub['method'] == method]
        if mdata.empty:
            continue
        grouped = mdata.groupby('round')['value'].agg(['mean', 'std']).reset_index()
        grouped = grouped.sort_values('round')
        mean_vals = grouped['mean'].values
        std_vals = grouped['std'].fillna(0.0).values
        rounds = grouped['round'].values
        if np.all(mean_vals == 0):
            continue
        label = LABELS.get(method, method.replace('_', ' '))
        ax.plot(rounds, mean_vals, label=label, linewidth=_LINE_WIDTH, marker='o', markersize=_MARKER_SIZE)
        ax.fill_between(rounds, mean_vals - std_vals, mean_vals + std_vals, alpha=_ALPHA_FILL)
        plotted_any = True
    if not plotted_any:
        plt.close(fig)
        return
    metric_label = LABELS.get(metric, metric.replace('_', ' '))
    round_label = LABELS.get('round', 'Round')
    method_label = LABELS.get('method', 'Method')
    ax.set_xlabel(round_label)
    ax.set_ylabel(metric_label)
    ax.legend(title=method_label)
    fig.tight_layout()
    metric_short = metric.replace('round_', '')
    alpha_str = f'{alpha:g}'
    fname = f'convergence_alpha{alpha_str}_{metric_short}.png'
    fig.savefig(os.path.join(FIGURES_DIR, fname), bbox_inches='tight')
    plt.close(fig)

def _plot_bar_chart(df: pd.DataFrame, alpha: float) -> None:
    """Draw a grouped bar chart of final_test_accuracy per method for one alpha level."""
    sub = df[(df['metric'] == 'final_test_accuracy') & df['round'].isna() & (df['alpha'] == alpha)]
    if sub.empty:
        return
    method_labels: list[str] = []
    mean_values: list[float] = []
    errors: list[float] = []
    for method in METHODS:
        mdata = sub[sub['method'] == method]
        if mdata.empty:
            continue
        mean_val = mdata['value'].mean()
        if mdata['std_dev'].notna().any():
            avg_std = mdata['std_dev'].mean()
            errors.append(float(avg_std))
        else:
            std_val = mdata['value'].std()
            errors.append(float(std_val) if not np.isnan(std_val) else 0.0)
        method_labels.append(LABELS.get(method, method.replace('_', ' ')))
        mean_values.append(mean_val)
    if not method_labels:
        return
    fig, ax = plt.subplots()
    x = np.arange(len(method_labels))
    ax.bar(x, mean_values, _BAR_WIDTH, yerr=errors, capsize=3, color=sns.color_palette('deep'))
    ax.set_xticks(x)
    ax.set_xticklabels(method_labels)
    value_label = LABELS.get('value', 'Value')
    ax.set_ylabel(value_label)
    fig.tight_layout()
    alpha_str = f'{alpha:g}'
    fname = f'bar_accuracy_alpha{alpha_str}.png'
    fig.savefig(os.path.join(FIGURES_DIR, fname), bbox_inches='tight')
    plt.close(fig)
