"""Read results.csv and produce bar charts with error bars comparing detection metrics across methods and settings, saving PNG files into figures/."""
import os
import re
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from parameters import LABELS, ANOMALY_RATE_LABELS
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_FIG_DPI: int = 150
_PLOT_METRICS: list[str] = ['auroc', 'auprc', 'f1_score']
_RESULTS_FILE: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_BAR_WIDTH: float = 0.25
_CAPSIZE: float = 4.0

def _label(name: str) -> str:
    """Return a human-readable label for *name*, falling back to replacing underscores with spaces."""
    return LABELS.get(name, name.replace('_', ' '))

def _anomaly_rate_label(rate_str: str) -> str:
    """Return a human-readable label for an anomaly-rate setting string from parameters."""
    try:
        rate = float(rate_str)
    except ValueError:
        return rate_str
    for key, lbl in ANOMALY_RATE_LABELS.items():
        if abs(key - rate) < 1e-06:
            return lbl
    return f'{rate:.0%}'

def _parse_anomaly_rate(setting_str: str) -> str | None:
    """Extract the anomaly_rate value from a semicolon-delimited setting string."""
    if pd.isna(setting_str) or not setting_str:
        return None
    match = re.search('(?:^|;)anomaly_rate=([^;]+)', str(setting_str))
    return match.group(1) if match else None

def _plot_metric(df: pd.DataFrame, metric: str, output_dir: str) -> str | None:
    """Create a grouped bar chart with error bars for *metric* and save it as a PNG file.

    Returns the file path of the saved figure, or None if nothing was plotted.
    """
    sub = df[df['metric'] == metric].copy()
    if sub.empty:
        return None
    sub['anomaly_rate'] = sub['setting'].apply(_parse_anomaly_rate)
    sub_ar = sub[sub['anomaly_rate'].notna()].copy()
    if sub_ar.empty:
        return None
    agg = sub_ar.groupby(['method', 'anomaly_rate']).agg(mean_value=('value', 'mean'), std_value=('value', 'std')).reset_index()
    ar_numeric = sorted(agg['anomaly_rate'].dropna().unique(), key=lambda x: float(x))
    methods = sorted(agg['method'].unique())
    if not ar_numeric or not methods:
        return None
    n_methods = len(methods)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x_positions = np.arange(len(ar_numeric))
    for idx, method_name in enumerate(methods):
        method_data = agg[agg['method'] == method_name]
        lookup: dict[str, tuple[float, float]] = {}
        for _, row in method_data.iterrows():
            key = str(row['anomaly_rate'])
            mean_v = float(row['mean_value']) if pd.notna(row['mean_value']) else 0.0
            std_v = float(row['std_value']) if pd.notna(row['std_value']) else 0.0
            lookup[key] = (mean_v, std_v)
        values: list[float] = []
        stds: list[float] = []
        for ar_key in ar_numeric:
            pair = lookup.get(ar_key, (0.0, 0.0))
            values.append(pair[0])
            stds.append(pair[1])
        offset = (idx - (n_methods - 1) / 2.0) * _BAR_WIDTH
        positions = x_positions + offset
        ax.bar(positions, values, width=_BAR_WIDTH, yerr=stds, label=_label(str(method_name)), capsize=_CAPSIZE)
    ax.set_xticks(x_positions)
    ax.set_xticklabels([_anomaly_rate_label(k) for k in ar_numeric], rotation=30, ha='right')
    ax.set_xlabel(_label('anomaly_rate'))
    ax.set_ylabel(_label(metric))
    ax.legend()
    fig.tight_layout()
    filepath = os.path.join(output_dir, f'{metric}_comparison.png')
    fig.savefig(filepath, dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)
    return filepath

def create_figures() -> list[str]:
    """Read results.csv and produce bar charts with error bars comparing AUROC, AUPRC and F1 across methods and anomaly-rate settings, saving PNG files into figures/."""
    if not os.path.exists(_RESULTS_FILE):
        print(f'Warning: {_RESULTS_FILE} not found. Skipping figure generation.')
        return []
    df = pd.read_csv(_RESULTS_FILE)
    if df.empty or 'metric' not in df.columns:
        print(f'Warning: {_RESULTS_FILE} is empty or lacks a metric column. Skipping.')
        return []
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    available_metrics: set[str] = set(df['metric'].unique())
    paths: list[str] = []
    for metric in _PLOT_METRICS:
        if metric not in available_metrics:
            print(f"Warning: metric '{metric}' not found in results. Skipping.")
            continue
        path = _plot_metric(df, metric, _FIGURES_DIR)
        if path is not None:
            print(f'Saved figure: {path}')
            paths.append(path)
    return paths
