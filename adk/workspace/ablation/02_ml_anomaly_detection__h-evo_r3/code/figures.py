"""Read results.csv from the workspace root and produce all thesis figures (bar plots with error bars, comparison charts) into the figures/ directory."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
RESULTS_CSV: str = 'results.csv'
FIGURES_DIR: str = 'figures'
METRICS: list[str] = ['precision', 'recall', 'f1_score', 'auc_roc']
METHOD_LABELS: dict[str, str] = {'random_subspace_ensemble': 'Random Subspace Ensemble', 'zscore_detector': 'Z-Score Detector'}
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_COLOR_PALETTE: list[str] = ['#4878D0', '#D65F5F']
_METRIC_LABELS: dict[str, str] = {'precision': 'Precision', 'recall': 'Recall', 'f1_score': 'F1 Score', 'auc_roc': 'AUC-ROC'}

def plot_figures() -> None:
    """Read results.csv from the workspace root, produce all thesis figures into the figures/ directory, and return None."""
    if not os.path.exists(RESULTS_CSV):
        raise FileNotFoundError(f'Results file not found: {RESULTS_CSV}')
    df = pd.read_csv(RESULTS_CSV)
    if df.empty:
        raise FileNotFoundError(f'Results file is empty: {RESULTS_CSV}')
    os.makedirs(FIGURES_DIR, exist_ok=True)
    sns.set_style('whitegrid')
    methods = [m for m in METHOD_LABELS if m in df['method'].unique()]
    methods_sorted = sorted(methods, key=lambda m: list(METHOD_LABELS.keys()).index(m) if m in METHOD_LABELS else 999)
    for metric in METRICS:
        _plot_metric_comparison(df, metric, methods_sorted)
    if 'setting' in df.columns:
        df_with_settings = df[df['setting'].notna() & (df['setting'].astype(str) != '')].copy()
        if not df_with_settings.empty:
            factors = _extract_factors(df_with_settings)
            for factor_name, factor_levels in factors.items():
                for metric in METRICS:
                    _plot_factor_effect(df_with_settings, metric, factor_name, factor_levels, methods_sorted)
    _plot_stability_comparison(df, methods_sorted)
    plt.close('all')

def _extract_factors(df: pd.DataFrame) -> dict[str, list[str]]:
    """Extract factor names and their sorted unique levels from the setting column."""
    factors: dict[str, list[str]] = {}
    for _, row in df.iterrows():
        setting_str = str(row.get('setting', ''))
        if not setting_str or setting_str == 'nan':
            continue
        for pair in setting_str.split(';'):
            if '=' in pair:
                key, val = pair.split('=', 1)
                key = key.strip()
                val = val.strip()
                if key not in factors:
                    factors[key] = []
                if val not in factors[key]:
                    factors[key].append(val)
    for key in factors:
        try:
            factors[key] = sorted(factors[key], key=float)
        except (ValueError, TypeError):
            factors[key] = sorted(factors[key])
    return factors

def _plot_metric_comparison(df: pd.DataFrame, metric: str, methods: list[str]) -> None:
    """Produce a grouped bar chart comparing methods for one metric, averaged over all settings."""
    metric_df = df[(df['metric'] == metric) & df['method'].isin(methods)].copy()
    if metric_df.empty:
        return
    agg_data = []
    for method in methods:
        method_rows = metric_df[metric_df['method'] == method]
        mean_val = method_rows['value'].mean()
        std_val = method_rows['value'].std() if len(method_rows) > 1 else 0.0
        agg_data.append({'method': method, 'value': mean_val, 'std': std_val if not pd.isna(std_val) else 0.0})
    agg_df = pd.DataFrame(agg_data)
    labels = [METHOD_LABELS.get(m, m.replace('_', ' ')) for m in agg_df['method']]
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x_pos = np.arange(len(agg_df))
    bars = ax.bar(x_pos, agg_df['value'], yerr=agg_df['std'], capsize=5, color=[_COLOR_PALETTE[i % len(_COLOR_PALETTE)] for i in range(len(agg_df))], edgecolor='black', linewidth=0.5)
    ax.set_xticks(x_pos)
    ax.set_xticklabels(labels)
    metric_label = _METRIC_LABELS.get(metric, metric.replace('_', ' '))
    ax.set_ylabel(metric_label)
    ax.set_ylim(0, 1.05)
    fig.savefig(os.path.join(FIGURES_DIR, f'{metric}_comparison.png'), bbox_inches='tight')
    plt.close(fig)

def _plot_factor_effect(df: pd.DataFrame, metric: str, factor_name: str, factor_levels: list[str], methods: list[str]) -> None:
    """Produce a line plot showing how a metric varies across factor levels for each method."""
    metric_df = df[(df['metric'] == metric) & df['method'].isin(methods)].copy()
    if metric_df.empty:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for i, method in enumerate(methods):
        method_df = metric_df[metric_df['method'] == method]
        x_vals = []
        y_vals = []
        y_errs = []
        for level in factor_levels:
            pattern = f'{factor_name}={level}'
            matching = method_df[method_df['setting'].astype(str).str.contains(pattern, regex=False, na=False)]
            if not matching.empty:
                x_vals.append(level)
                y_vals.append(matching['value'].mean())
                if 'std_dev' in matching.columns:
                    err = matching['std_dev'].mean()
                    if pd.isna(err):
                        err = matching['value'].std() if len(matching) > 1 else 0.0
                else:
                    err = matching['value'].std() if len(matching) > 1 else 0.0
                y_errs.append(err if not pd.isna(err) else 0.0)
            else:
                x_vals.append(level)
                y_vals.append(np.nan)
                y_errs.append(0.0)
        label = METHOD_LABELS.get(method, method.replace('_', ' '))
        color = _COLOR_PALETTE[i % len(_COLOR_PALETTE)]
        ax.errorbar(range(len(x_vals)), y_vals, yerr=y_errs, label=label, color=color, marker='o', capsize=4, linewidth=1.5)
    ax.set_xticks(range(len(factor_levels)))
    ax.set_xticklabels(factor_levels)
    metric_label = _METRIC_LABELS.get(metric, metric.replace('_', ' '))
    factor_label = factor_name.replace('_', ' ').capitalize()
    ax.set_xlabel(factor_label)
    ax.set_ylabel(metric_label)
    ax.legend(loc='best')
    fig.savefig(os.path.join(FIGURES_DIR, f'{metric}_vs_{factor_name}.png'), bbox_inches='tight')
    plt.close(fig)

def _plot_stability_comparison(df: pd.DataFrame, methods: list[str]) -> None:
    """Produce a stability comparison chart showing std dev of each metric for both methods."""
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    n_metrics = len(METRICS)
    n_methods = len(methods)
    width = 0.35
    x = np.arange(n_metrics)
    for i, method in enumerate(methods):
        std_vals = []
        for metric in METRICS:
            method_metric = df[(df['metric'] == metric) & (df['method'] == method)]
            if 'std_dev' in method_metric.columns:
                mean_std = method_metric['std_dev'].mean()
            else:
                mean_std = method_metric['value'].std()
            std_vals.append(mean_std if not pd.isna(mean_std) else 0.0)
        offset = (i - n_methods / 2 + 0.5) * width
        label = METHOD_LABELS.get(method, method.replace('_', ' '))
        color = _COLOR_PALETTE[i % len(_COLOR_PALETTE)]
        ax.bar(x + offset, std_vals, width, label=label, color=color, edgecolor='black', linewidth=0.5)
    metric_labels = [_METRIC_LABELS.get(m, m.replace('_', ' ')) for m in METRICS]
    ax.set_xticks(x)
    ax.set_xticklabels(metric_labels)
    ax.set_ylabel('Standard Deviation')
    ax.legend(loc='best')
    fig.savefig(os.path.join(FIGURES_DIR, 'stability_comparison.png'), bbox_inches='tight')
    plt.close(fig)
