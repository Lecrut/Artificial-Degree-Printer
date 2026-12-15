"""Reads results.csv and produces aggregate bar charts comparing win_rate and episodes_to_threshold across methods and exploration strategies."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from pathlib import Path
import os
import re
from parameters import WIN_RATE_THRESHOLD

FIGURE_DPI: int = 150
_BAR_WIDTH: float = 0.35

def plot_results() -> None:
    """Reads results.csv (tidy schema: method, metric, value, std_dev, n_runs, setting) from the current working directory and produces all figures into a figures/ subdirectory (created if it does not exist). Generates two categories of plots:

    1. Win-rate comparison bar chart: a grouped bar chart where the x-axis represents exploration strategies (parsed from the 'setting' column, e.g. 'strategy=fixed_epsilon') and separate groups represent methods ('q_learning' vs 'random'). Each bar shows the aggregate mean 'win_rate' (from the 'value' column where 'metric' == 'win_rate'), with error bars representing standard deviation ('std_dev' column). A horizontal dashed line marks the success criterion threshold (WIN_RATE_THRESHOLD). The y-axis ranges in [0, 1].

    2. Episodes-to-threshold bar chart: a bar chart comparing the aggregate 'episodes_to_threshold' (from the 'value' column where 'metric' == 'episodes_to_threshold') across strategies. Each bar represents a strategy; error bars show the standard deviation ('std_dev' column). Strategies that never reached the threshold (if represented as NaN or missing) are annotated distinctly.

    All figures are saved as PNG files in the figures/ directory at FIGURE_DPI resolution. The function produces no return value and prints a confirmation message for each saved figure. If results.csv does not exist, the function raises FileNotFoundError. If the file is empty or lacks required columns, it raises ValueError."""
    results_path = Path('results.csv')
    if not results_path.exists():
        raise FileNotFoundError(f'results.csv not found in {os.getcwd()}')
    df = pd.read_csv(results_path)
    if df.empty:
        raise ValueError('results.csv is empty')
    required_columns = {'method', 'metric', 'value'}
    missing = required_columns - set(df.columns)
    if missing:
        raise ValueError(f'results.csv is missing required columns: {sorted(missing)}')
    figures_dir = Path('figures')
    figures_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style='whitegrid')
    df['_strategy'] = df['setting'].map(_parse_strategy).fillna('overall') if 'setting' in df.columns else 'overall'
    _plot_win_rate_bar(df, figures_dir)
    _plot_episodes_to_threshold_bar(df, figures_dir)
    plt.close('all')

def _parse_strategy(setting_val: object) -> str | None:
    """Extracts a strategy name from a setting key=value string; returns None for missing settings."""
    if pd.isna(setting_val):
        return None
    match = re.search('strategy=([^;]+)', str(setting_val))
    return match.group(1) if match else str(setting_val)

def _get_std_dev(sub: pd.DataFrame) -> np.ndarray:
    """Returns standard deviation values from the std_dev column, or zeros if column is absent."""
    if 'std_dev' in sub.columns:
        return sub['std_dev'].fillna(0.0).to_numpy(dtype=float)
    return np.zeros(len(sub), dtype=float)

def _plot_win_rate_bar(df: pd.DataFrame, figures_dir: Path) -> None:
    """Creates grouped bar charts comparing win_rate across methods and strategies."""
    wr = df[df['metric'] == 'win_rate'].copy()
    if wr.empty:
        return
    methods = sorted(wr['method'].unique(), key=str)
    strategies = sorted(wr['_strategy'].unique(), key=str)
    method_colors = sns.color_palette('husl', len(methods))
    for strategy in strategies:
        strategy_wr = wr[wr['_strategy'] == strategy]
        if strategy_wr.empty:
            continue
        fig, ax = plt.subplots(figsize=(10, 6))
        strategy_methods = sorted(strategy_wr['method'].unique(), key=str)
        plot_methods = [m for m in methods if m in strategy_methods]
        plot_n = len(plot_methods)
        bar_positions = np.arange(plot_n, dtype=float)
        for j, method in enumerate(plot_methods):
            rows = strategy_wr[strategy_wr['method'] == method]
            if rows.empty:
                continue
            mean_val = float(rows['value'].mean())
            std_vals = _get_std_dev(rows)
            error_bar = float(std_vals.mean())
            method_idx = methods.index(method)
            ax.bar(bar_positions[j], mean_val, _BAR_WIDTH * 2, yerr=[[error_bar], [error_bar]], label=str(method), color=method_colors[method_idx], edgecolor='black', linewidth=0.8, capsize=5)
        ax.axhline(y=WIN_RATE_THRESHOLD, color='red', linestyle='--', linewidth=1.2, label=f'Threshold ({WIN_RATE_THRESHOLD})')
        ax.set_xticks(bar_positions)
        ax.set_xticklabels(plot_methods, fontsize=11)
        ax.set_ylabel('Win Rate', fontsize=12)
        ax.set_ylim(0, 1)
        ax.set_title(f'Win Rate Comparison ({strategy})', fontsize=14)
        ax.legend(loc='upper left', fontsize=10)
        fig.tight_layout()
        suffix = strategy.replace(';', '_').replace('=', '')
        out_path = figures_dir / f'win_rate_bar_{suffix}.png'
        fig.savefig(out_path, dpi=FIGURE_DPI)
        plt.close(fig)
        print(f'Saved figure: {out_path}')

def _plot_episodes_to_threshold_bar(df: pd.DataFrame, figures_dir: Path) -> None:
    """Creates bar charts comparing episodes-to-threshold across methods and strategies."""
    et = df[df['metric'] == 'episodes_to_threshold'].copy()
    if et.empty:
        return
    methods = sorted(et['method'].unique(), key=str)
    strategies = sorted(et['_strategy'].unique(), key=str)
    method_colors = sns.color_palette('husl', len(methods))
    for strategy in strategies:
        strategy_et = et[et['_strategy'] == strategy]
        if strategy_et.empty:
            continue
        fig, ax = plt.subplots(figsize=(10, 6))
        x_positions = np.arange(len(methods), dtype=float)
        for j, method in enumerate(methods):
            rows = strategy_et[strategy_et['method'] == method]
            if rows.empty:
                continue
            mean_val = float(rows['value'].mean())
            std_vals = _get_std_dev(rows)
            error_bar = float(std_vals.mean())
            bar_color = method_colors[j % len(method_colors)]
            hatch = None
            is_nan = np.isnan(mean_val)
            is_inf = np.isinf(mean_val)
            if is_nan or is_inf:
                bar_color = 'grey'
                hatch = '//'
                mean_val = 0.0
                error_bar = 0.0
            ax.bar(x_positions[j], mean_val, _BAR_WIDTH, yerr=[[error_bar], [error_bar]], label=str(method), color=bar_color, edgecolor='black', linewidth=0.8, capsize=5, hatch=hatch)
            if is_nan or is_inf:
                label_text = '$\\infty$'
            elif error_bar > 0:
                label_text = f'{mean_val:.1f}\\u00b1{error_bar:.1f}'
            else:
                label_text = f'{mean_val:.1f}'
            ax.text(x_positions[j], mean_val + error_bar + 0.5, label_text, ha='center', va='bottom', fontsize=10, fontweight='bold')
        ax.set_xticks(x_positions)
        ax.set_xticklabels(methods, fontsize=11)
        ax.set_ylabel('Episodes to Threshold', fontsize=12)
        ax.set_title(f'Episodes to Reach Win-Rate Threshold ({strategy})', fontsize=14)
        ax.legend(loc='upper left', fontsize=10)
        fig.tight_layout()
        suffix = strategy.replace(';', '_').replace('=', '')
        out_path = figures_dir / f'episodes_to_threshold_bar_{suffix}.png'
        fig.savefig(out_path, dpi=FIGURE_DPI)
        plt.close(fig)
        print(f'Saved figure: {out_path}')
