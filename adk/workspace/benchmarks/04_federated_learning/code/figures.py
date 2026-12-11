"""Read results.csv and generate publication-quality IEEE figures for convergence curves, accuracy comparisons, and straggler resilience analysis."""
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import os
import pandas as pd
import seaborn as sns
from pathlib import Path
from typing import Any
_FIG_WIDTH: float = 7.5
_FIG_HEIGHT: float = 4.0
_FIG_DPI: int = 300
_FIGURES_DIR: str = 'figures'
_RESULTS_FILE: str = 'results.csv'
_METHOD_COLORS: dict[str, str] = {'fedavg': '#1f77b4', 'fedprox': '#ff7f0e', 'adaptive_fedprox': '#2ca02c'}
_METHOD_LABELS: dict[str, str] = {'fedavg': 'FedAvg', 'fedprox': 'FedProx', 'adaptive_fedprox': 'Adaptive FedProx'}
_ALPHA_LABELS: dict[float, str] = {0.1: 'α=0.1', 0.5: 'α=0.5', 1.0: 'α=1.0', 10.0: 'α=10'}

def _load_results() -> pd.DataFrame:
    """Read the results CSV file from the workspace root. Returns a DataFrame with columns 'method', 'metric', 'value', and optional 'std_dev', 'n_runs', 'setting'. The 'setting' column is parsed into a dict with keys such as 'alpha' (float), 'straggler_fraction' (float). Rows with an empty 'setting' are aggregate rows. If the file does not exist, raises FileNotFoundError. The path is relative to the current working directory."""
    path = Path(_RESULTS_FILE)
    if not path.exists():
        raise FileNotFoundError(f'Results file not found: {path.resolve()}')
    df = pd.read_csv(path)
    if 'setting' in df.columns:
        df['setting'] = df['setting'].fillna('').astype(str)
    return df

def _setup_style() -> None:
    """Configure matplotlib and seaborn for publication-quality output: set seaborn style to 'whitegrid', configure font sizes via rcParams (font.size=11, axes.labelsize=11, axes.titlesize=12, legend.fontsize=10), and set figure DPI to match _FIG_DPI."""
    sns.set_style('whitegrid')
    plt.rcParams.update({'font.size': 11, 'axes.labelsize': 11, 'axes.titlesize': 12, 'legend.fontsize': 10, 'figure.dpi': _FIG_DPI})

def _save_figure(fig: matplotlib.figure.Figure, filename: str) -> None:
    """Save the given Figure to the _FIGURES_DIR directory with the given filename, using tight_layout and the configured DPI. Creates _FIGURES_DIR if it does not exist. Closes the figure after saving to free memory."""
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    filepath = os.path.join(_FIGURES_DIR, filename)
    fig.tight_layout()
    fig.savefig(filepath, dpi=_FIG_DPI)
    plt.close(fig)

def _plot_convergence_curves(df: pd.DataFrame) -> None:
    """Generate one convergence-curve subplot per Dirichlet alpha value, saved as 'convergence_curves.png'. Each subplot shows test accuracy vs. communication round for all three methods (fedavg, fedprox, adaptive_fedprox), averaged across repetitions with shaded ±1 std band. X-axis: 'Communication Round'. Y-axis: 'Test Accuracy'. One legend per subplot or a shared figure-level legend. Expects rows in df with metric containing 'accuracy_per_round' and setting key 'alpha'; if such rows are absent, skips gracefully (no error)."""
    import re
    conv_rows = df[df['metric'].str.contains('accuracy_per_round', na=False)].copy()
    if conv_rows.empty:
        return

    def _parse_alpha(setting: str) -> float:
        m = re.search('alpha=([\\d.]+)', str(setting))
        return float(m.group(1)) if m else np.nan
    conv_rows['alpha'] = conv_rows['setting'].apply(_parse_alpha)
    conv_rows = conv_rows.dropna(subset=['alpha'])
    if conv_rows.empty:
        return

    def _parse_round(setting: str) -> int:
        m = re.search('round=(\\d+)', str(setting))
        return int(m.group(1)) if m else -1
    conv_rows['round'] = conv_rows['setting'].apply(_parse_round)
    alphas = sorted(conv_rows['alpha'].unique())
    n_alphas = len(alphas)
    methods = [m for m in ['fedavg', 'fedprox', 'adaptive_fedprox'] if m in conv_rows['method'].unique()]
    fig, axes = plt.subplots(1, n_alphas, figsize=(_FIG_WIDTH, _FIG_HEIGHT), squeeze=False)
    fig.suptitle('Convergence Curves')
    for idx, alpha in enumerate(alphas):
        ax = axes[0, idx]
        alpha_data = conv_rows[conv_rows['alpha'] == alpha]
        for method in methods:
            method_data = alpha_data[alpha_data['method'] == method]
            if method_data.empty:
                continue
            grouped = method_data.groupby('round').agg(mean_value=('value', 'mean'), mean_std=('std_dev', 'mean') if 'std_dev' in method_data.columns else ('value', 'mean')).reset_index()
            rounds = grouped['round'].values
            values = grouped['mean_value'].values
            stds = grouped['mean_std'].values
            label = _METHOD_LABELS.get(method, method)
            color = _METHOD_COLORS.get(method, None)
            ax.plot(rounds, values, label=label, color=color, marker='o', markersize=3)
            if 'std_dev' in method_data.columns:
                ax.fill_between(rounds, values - stds, values + stds, alpha=0.2, color=color)
        alpha_label = _ALPHA_LABELS.get(alpha, f'α={alpha}')
        ax.set_title(alpha_label)
        ax.set_xlabel('Communication Round')
        ax.set_ylabel('Test Accuracy')
    handles, labels = axes[0, 0].get_legend_handles_labels()
    if handles:
        fig.legend(handles, labels, loc='lower center', ncol=len(handles), bbox_to_anchor=(0.5, -0.02))
    _save_figure(fig, 'convergence_curves.png')

def _plot_accuracy_comparison(df: pd.DataFrame) -> None:
    """Generate a grouped bar chart comparing final accuracy across methods and Dirichlet alpha levels, saved as 'accuracy_comparison.png'. X-axis groups by alpha value, bars within each group are colored by method. Y-axis: 'Final Test Accuracy'. Error bars represent ±1 standard deviation (std_dev column). Each bar is labelled with its mean accuracy value. Aggregate rows (empty setting) are used. Uses _METHOD_COLORS and _METHOD_LABELS."""
    import re
    acc_rows = df[df['metric'] == 'final_accuracy'].copy()
    if acc_rows.empty:
        return
    acc_agg = acc_rows[acc_rows['setting'].fillna('').astype(str).str.strip() == '']

    def _parse_alpha(setting: str) -> float:
        m = re.search('alpha=([\\d.]+)', str(setting))
        return float(m.group(1)) if m else np.nan
    acc_detail = acc_rows[acc_rows['setting'].fillna('').astype(str).str.strip() != ''].copy()
    acc_detail['alpha'] = acc_detail['setting'].apply(_parse_alpha)
    acc_detail = acc_detail.dropna(subset=['alpha'])
    methods = [m for m in ['fedavg', 'fedprox', 'adaptive_fedprox'] if m in acc_rows['method'].unique()]
    if not methods:
        return
    alphas = sorted(acc_detail['alpha'].unique()) if not acc_detail.empty else []
    if alphas:
        n_methods = len(methods)
        n_alphas = len(alphas)
        bar_width = 0.8 / n_methods
        x = np.arange(n_alphas)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for i, method in enumerate(methods):
            means = []
            stds = []
            for alpha in alphas:
                subset = acc_detail[(acc_detail['alpha'] == alpha) & (acc_detail['method'] == method)]
                if not subset.empty:
                    means.append(subset['value'].mean())
                    stds.append(subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0)
                else:
                    means.append(0.0)
                    stds.append(0.0)
            means = np.array(means)
            stds = np.array(stds)
            label = _METHOD_LABELS.get(method, method)
            color = _METHOD_COLORS.get(method, None)
            bars = ax.bar(x + i * bar_width, means, bar_width, label=label, color=color, yerr=stds, capsize=4, edgecolor='white', linewidth=0.5)
            for bar, val in zip(bars, means):
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01, f'{val:.3f}', ha='center', va='bottom', fontsize=8)
        ax.set_xticks(x + bar_width * (n_methods - 1) / 2)
        ax.set_xticklabels([_ALPHA_LABELS.get(a, f'α={a}') for a in alphas])
        ax.set_xlabel('Dirichlet Alpha')
        ax.set_ylabel('Final Test Accuracy')
        ax.legend()
        _save_figure(fig, 'accuracy_comparison.png')
    else:
        if acc_agg.empty:
            return
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        x = np.arange(len(methods))
        means = []
        stds = []
        for method in methods:
            subset = acc_agg[acc_agg['method'] == method]
            if not subset.empty:
                means.append(subset['value'].mean())
                stds.append(subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0)
            else:
                means.append(0.0)
                stds.append(0.0)
        means = np.array(means)
        stds = np.array(stds)
        colors = [_METHOD_COLORS.get(m, None) for m in methods]
        labels = [_METHOD_LABELS.get(m, m) for m in methods]
        bars = ax.bar(x, means, color=colors, yerr=stds, capsize=4, edgecolor='white', linewidth=0.5)
        for bar, val in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01, f'{val:.3f}', ha='center', va='bottom', fontsize=9)
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_xlabel('Method')
        ax.set_ylabel('Final Test Accuracy')
        _save_figure(fig, 'accuracy_comparison.png')

def _plot_straggler_resilience(df: pd.DataFrame) -> None:
    """Generate a line plot showing final accuracy vs. straggler fraction for each method at the lowest alpha level, saved as 'straggler_resilience.png'. X-axis: 'Straggler Fraction'. Y-axis: 'Final Test Accuracy'. One line per method with markers. Error bars show ±1 std_dev. Title includes the alpha value. Uses aggregate rows filtered to the minimum alpha present in the data."""
    import re
    acc_rows = df[df['metric'] == 'final_accuracy'].copy()
    if acc_rows.empty:
        return

    def _parse_alpha(setting: str) -> float:
        m = re.search('alpha=([\\d.]+)', str(setting))
        return float(m.group(1)) if m else np.nan

    def _parse_straggler(setting: str) -> float:
        m = re.search('straggler_fraction=([\\d.]+)', str(setting))
        return float(m.group(1)) if m else np.nan
    acc_rows['alpha'] = acc_rows['setting'].apply(_parse_alpha)
    acc_rows['straggler_fraction'] = acc_rows['setting'].apply(_parse_straggler)
    acc_with_alpha = acc_rows.dropna(subset=['alpha', 'straggler_fraction'])
    if acc_with_alpha.empty:
        return
    min_alpha = acc_with_alpha['alpha'].min()
    alpha_data = acc_with_alpha[acc_with_alpha['alpha'] == min_alpha]
    if alpha_data.empty:
        return
    straggler_values = sorted(alpha_data['straggler_fraction'].unique())
    methods = [m for m in ['fedavg', 'fedprox', 'adaptive_fedprox'] if m in alpha_data['method'].unique()]
    if not methods or not straggler_values:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for method in methods:
        means = []
        stds = []
        for sf in straggler_values:
            subset = alpha_data[(alpha_data['method'] == method) & (alpha_data['straggler_fraction'] == sf)]
            if not subset.empty:
                means.append(subset['value'].mean())
                stds.append(subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0)
            else:
                means.append(np.nan)
                stds.append(0.0)
        means_arr = np.array(means)
        stds_arr = np.array(stds)
        label = _METHOD_LABELS.get(method, method)
        color = _METHOD_COLORS.get(method, None)
        ax.errorbar(straggler_values, means_arr, yerr=stds_arr, label=label, color=color, marker='o', markersize=6, linewidth=1.8, capsize=4)
    ax.set_xlabel('Straggler Fraction')
    ax.set_ylabel('Final Test Accuracy')
    alpha_label = _ALPHA_LABELS.get(min_alpha, f'α={min_alpha}')
    ax.set_title(f'Straggler Resilience ({alpha_label})')
    ax.legend()
    _save_figure(fig, 'straggler_resilience.png')

def _plot_drift_comparison(df: pd.DataFrame) -> None:
    """Generate a grouped bar chart comparing mean client drift across methods and Dirichlet alpha levels, saved as 'drift_comparison.png'. X-axis groups by alpha, bars colored by method. Y-axis: 'Client Drift (L2 norm)'. Error bars represent ±1 std_dev. Uses aggregate rows. If no drift metric is found in df, the figure is skipped gracefully."""
    import re
    drift_rows = df[df['metric'] == 'client_drift'].copy()
    if drift_rows.empty:
        return

    def _parse_alpha(setting: str) -> float:
        m = re.search('alpha=([\\d.]+)', str(setting))
        return float(m.group(1)) if m else np.nan
    acc_detail = drift_rows[drift_rows['setting'].fillna('').astype(str).str.strip() != ''].copy()
    acc_detail['alpha'] = acc_detail['setting'].apply(_parse_alpha)
    acc_detail = acc_detail.dropna(subset=['alpha'])
    methods = [m for m in ['fedavg', 'fedprox', 'adaptive_fedprox'] if m in drift_rows['method'].unique()]
    if not methods:
        return
    alphas = sorted(acc_detail['alpha'].unique()) if not acc_detail.empty else []
    if alphas:
        n_methods = len(methods)
        n_alphas = len(alphas)
        bar_width = 0.8 / n_methods
        x = np.arange(n_alphas)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for i, method in enumerate(methods):
            means = []
            stds = []
            for alpha in alphas:
                subset = acc_detail[(acc_detail['alpha'] == alpha) & (acc_detail['method'] == method)]
                if not subset.empty:
                    means.append(subset['value'].mean())
                    stds.append(subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0)
                else:
                    means.append(0.0)
                    stds.append(0.0)
            means = np.array(means)
            stds = np.array(stds)
            label = _METHOD_LABELS.get(method, method)
            color = _METHOD_COLORS.get(method, None)
            bars = ax.bar(x + i * bar_width, means, bar_width, label=label, color=color, yerr=stds, capsize=4, edgecolor='white', linewidth=0.5)
            for bar, val in zip(bars, means):
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01, f'{val:.3f}', ha='center', va='bottom', fontsize=8)
        ax.set_xticks(x + bar_width * (n_methods - 1) / 2)
        ax.set_xticklabels([_ALPHA_LABELS.get(a, f'α={a}') for a in alphas])
        ax.set_xlabel('Dirichlet Alpha')
        ax.set_ylabel('Client Drift (L2 norm)')
        ax.legend()
        _save_figure(fig, 'drift_comparison.png')
    else:
        drift_agg = drift_rows[drift_rows['setting'].fillna('').astype(str).str.strip() == '']
        if drift_agg.empty:
            return
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        x = np.arange(len(methods))
        means = []
        stds = []
        for method in methods:
            subset = drift_agg[drift_agg['method'] == method]
            if not subset.empty:
                means.append(subset['value'].mean())
                stds.append(subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0)
            else:
                means.append(0.0)
                stds.append(0.0)
        means = np.array(means)
        stds = np.array(stds)
        colors = [_METHOD_COLORS.get(m, None) for m in methods]
        labels = [_METHOD_LABELS.get(m, m) for m in methods]
        bars = ax.bar(x, means, color=colors, yerr=stds, capsize=4, edgecolor='white', linewidth=0.5)
        for bar, val in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.01, f'{val:.3f}', ha='center', va='bottom', fontsize=9)
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_xlabel('Method')
        ax.set_ylabel('Client Drift (L2 norm)')
        _save_figure(fig, 'drift_comparison.png')

def _plot_convergence_speed(df: pd.DataFrame) -> None:
    """Generate a grouped bar chart comparing convergence rounds (lower is better) across methods and Dirichlet alpha levels, saved as 'convergence_speed.png'. X-axis groups by alpha, bars colored by method. Y-axis: 'Rounds to Threshold'. Error bars represent ±1 std_dev if available. Uses aggregate rows. If no convergence_rounds metric is found, the figure is skipped."""
    import re
    conv_rows = df[df['metric'] == 'convergence_rounds'].copy()
    if conv_rows.empty:
        return

    def _parse_alpha(setting: str) -> float:
        m = re.search('alpha=([\\d.]+)', str(setting))
        return float(m.group(1)) if m else np.nan
    conv_detail = conv_rows[conv_rows['setting'].fillna('').astype(str).str.strip() != ''].copy()
    conv_detail['alpha'] = conv_detail['setting'].apply(_parse_alpha)
    conv_detail = conv_detail.dropna(subset=['alpha'])
    methods = [m for m in ['fedavg', 'fedprox', 'adaptive_fedprox'] if m in conv_rows['method'].unique()]
    if not methods:
        return
    alphas = sorted(conv_detail['alpha'].unique()) if not conv_detail.empty else []
    if alphas:
        n_methods = len(methods)
        n_alphas = len(alphas)
        bar_width = 0.8 / n_methods
        x = np.arange(n_alphas)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for i, method in enumerate(methods):
            means = []
            stds = []
            for alpha in alphas:
                subset = conv_detail[(conv_detail['alpha'] == alpha) & (conv_detail['method'] == method)]
                if not subset.empty:
                    means.append(subset['value'].mean())
                    stds.append(subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0)
                else:
                    means.append(0.0)
                    stds.append(0.0)
            means = np.array(means)
            stds = np.array(stds)
            label = _METHOD_LABELS.get(method, method)
            color = _METHOD_COLORS.get(method, None)
            bars = ax.bar(x + i * bar_width, means, bar_width, label=label, color=color, yerr=stds, capsize=4, edgecolor='white', linewidth=0.5)
            for bar, val in zip(bars, means):
                ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1, f'{val:.1f}', ha='center', va='bottom', fontsize=8)
        ax.set_xticks(x + bar_width * (n_methods - 1) / 2)
        ax.set_xticklabels([_ALPHA_LABELS.get(a, f'α={a}') for a in alphas])
        ax.set_xlabel('Dirichlet Alpha')
        ax.set_ylabel('Rounds to Threshold')
        ax.legend()
        _save_figure(fig, 'convergence_speed.png')
    else:
        conv_agg = conv_rows[conv_rows['setting'].fillna('').astype(str).str.strip() == '']
        if conv_agg.empty:
            return
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        x = np.arange(len(methods))
        means = []
        stds = []
        for method in methods:
            subset = conv_agg[conv_agg['method'] == method]
            if not subset.empty:
                means.append(subset['value'].mean())
                stds.append(subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0)
            else:
                means.append(0.0)
                stds.append(0.0)
        means = np.array(means)
        stds = np.array(stds)
        colors = [_METHOD_COLORS.get(m, None) for m in methods]
        labels = [_METHOD_LABELS.get(m, m) for m in methods]
        bars = ax.bar(x, means, color=colors, yerr=stds, capsize=4, edgecolor='white', linewidth=0.5)
        for bar, val in zip(bars, means):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height() + 0.1, f'{val:.1f}', ha='center', va='bottom', fontsize=9)
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_xlabel('Method')
        ax.set_ylabel('Rounds to Threshold')
        _save_figure(fig, 'convergence_speed.png')

def create_figures() -> None:
    """Entry point. Reads results.csv from the current working directory, calls _setup_style(), ensures the figures/ directory exists, then calls each _plot_* function to produce publication-quality PNG figures: convergence_curves.png, accuracy_comparison.png, straggler_resilience.png, drift_comparison.png, convergence_speed.png. Takes no arguments. Each plot function independently handles missing data gracefully. Raises FileNotFoundError only if results.csv is absent."""
    df = _load_results()
    _setup_style()
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    _plot_convergence_curves(df)
    _plot_accuracy_comparison(df)
    _plot_straggler_resilience(df)
    _plot_drift_comparison(df)
    _plot_convergence_speed(df)
