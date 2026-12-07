"""Generates comparative plots from the experiment results CSV file."""
import os
from typing import List
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
_FIG_WIDTH_INCHES: float = 8.0
_FIG_HEIGHT_INCHES: float = 5.0
_DPI: int = 150
_BAR_WIDTH: float = 0.6
_BAR_PAD: float = 0.4
_Y_MARGIN_FACTOR: float = 0.15
_X_TICK_LABEL_ROTATION: float = 45
_X_TICK_LABEL_HA: str = 'right'
_BAR_COLOR_MAIN: str = '#4472C4'
_BAR_COLOR_BASELINE: str = '#ED7D31'
_BAR_EDGE_COLOR: str = 'black'
_ERROR_BAR_CAP_SIZE: float = 3.0
_GRID_ALPHA: float = 0.7

def _read_results(path: str) -> pd.DataFrame:
    """Reads the results CSV file, handling missing files gracefully."""
    if not os.path.exists(path):
        return pd.DataFrame(columns=['method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'])
    df = pd.read_csv(path)
    required_cols = ['method', 'metric', 'value']
    for col in required_cols:
        if col not in df.columns:
            return pd.DataFrame(columns=required_cols + ['std_dev', 'n_runs', 'setting'])
    for opt_col in ['std_dev', 'n_runs', 'setting']:
        if opt_col not in df.columns:
            df[opt_col] = pd.NA if opt_col in ['std_dev', 'n_runs'] else ''
    return df

def _extract_aggregate(df: pd.DataFrame) -> pd.DataFrame:
    """Filters the dataframe to include only aggregate rows (where setting is empty/NA)."""
    if df.empty:
        return df
    if 'setting' in df.columns:
        mask = df['setting'].isna() | (df['setting'].astype(str).str.strip() == '')
        return df[mask].copy()
    else:
        return df.copy()

def _create_bar_plot(data: pd.DataFrame, metric: str, fig_title: str, output_path: str) -> None:
    """Creates a grouped bar plot for a specific metric across all methods."""
    if data.empty or data['value'].dropna().empty:
        print(f'No data available for metric {metric}, skipping plot.')
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH_INCHES, _FIG_HEIGHT_INCHES))
    methods = data['method'].astype(str).tolist()
    values = data['value'].astype(float).tolist()
    std_devs = data.get('std_dev', pd.Series([0] * len(methods))).astype(float).fillna(0).tolist()
    colors = [_BAR_COLOR_BASELINE if 'z' in m.lower() else _BAR_COLOR_MAIN for m in methods]
    x_positions = np.arange(len(methods))
    bars = ax.bar(x_positions, values, width=_BAR_WIDTH, yerr=std_devs, color=colors, edgecolor=_BAR_EDGE_COLOR, capsize=_ERROR_BAR_CAP_SIZE)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(methods, rotation=_X_TICK_LABEL_ROTATION, ha=_X_TICK_LABEL_HA)
    ax.set_ylabel(metric)
    ax.set_title(fig_title)
    max_val = max(values) if values else 1.0
    min_val = 0.0
    max_err = max(std_devs) if std_devs else 0.0
    ax.set_ylim(min(min_val - max_err * _Y_MARGIN_FACTOR, 0.0), max_val + max_err + _Y_MARGIN_FACTOR * max_val)
    ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)
    plt.tight_layout()
    plt.savefig(output_path, dpi=_DPI)
    plt.close(fig)

def plot_results() -> None:
    """Reads the results.csv file, aggregates the metrics per method, and generates comparative bar plots for auc_roc and f1_score. Creates the figures/ directory if it does not exist. Saves the plots as PNG files inside the figures/ directory."""
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = _read_results(RESULTS_FILE)
    if df.empty:
        print('Results file is empty or missing. No plots generated.')
        return
    agg_df = _extract_aggregate(df)
    if agg_df.empty:
        print('No aggregate rows found in results. No plots generated.')
        return
    if 'metric' not in agg_df.columns:
        print("Invalid results format: 'metric' column is missing.")
        return
    metrics = ['auc_roc', 'f1_score']
    for metric in metrics:
        metric_data = agg_df[agg_df['metric'] == metric].copy()
        if metric_data.empty:
            continue
        metric_data = metric_data.sort_values(by='value', ascending=False)
        output_path = os.path.join(FIGURES_DIR, f'plot_{metric}.png')
        fig_title = f'Comparison of Methods: {metric}'
        _create_bar_plot(metric_data, metric, fig_title, output_path)
        print(f'Saved plot to {output_path}')
