"""Reads results.csv and generates publication-quality comparison figures including success rate bar charts, repair efficiency plots, simulator fidelity analysis, and complexity sensitivity analysis, saved into the figures/ directory."""
import csv
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
_RESULTS_CSV_PATH: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_FIG_DPI: int = 150
_FILL_ALPHA: float = 0.15
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
RESULTS_CSV_PATH: str = _RESULTS_CSV_PATH
FIGURES_DIR: str = _FIGURES_DIR
FIG_DPI: int = _FIG_DPI

def generate_figures() -> None:
    """Reads results.csv and generates four categories of publication-quality figures.

    (1) success rate bar charts, (2) repair efficiency plots,
    (3) simulator fidelity analysis, (4) complexity sensitivity line plots.
    Each figure is saved as PNG in the figures/ directory.
    Raises FileNotFoundError if results.csv is missing or empty.
    """
    if not os.path.isfile(RESULTS_CSV_PATH):
        raise FileNotFoundError(f"results.csv not found at '{RESULTS_CSV_PATH}'. Run the experiment entrypoint first to produce results.")
    df = pd.read_csv(RESULTS_CSV_PATH)
    if df.empty:
        raise FileNotFoundError(f"results.csv at '{RESULTS_CSV_PATH}' is empty. Run the experiment entrypoint first to produce results.")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    methods = sorted(df['method'].unique())
    metrics = sorted(df['metric'].unique())
    palette = sns.color_palette('husl', len(methods))
    _plot_success_rate(df, methods, palette)
    _plot_repair_efficiency(df, methods, palette)
    _plot_simulator_fidelity(df, methods, palette)
    _plot_complexity_sensitivity(df, metrics, methods, palette)

def _compute_se(sub: pd.DataFrame) -> pd.Series:
    """Compute standard error from std_dev and n_runs columns."""
    if 'std_dev' not in sub.columns or 'n_runs' not in sub.columns:
        return pd.Series(0.0, index=sub.index)
    sd = sub['std_dev'].fillna(0.0)
    nr = sub['n_runs'].fillna(0.0).clip(lower=1.0)
    return sd / np.sqrt(nr)

def _save_fig(fig: plt.Figure, filename: str) -> None:
    """Save figure as PNG in FIGURES_DIR and close it."""
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, filename), dpi=FIG_DPI)
    plt.close(fig)

def _plot_success_rate(df: pd.DataFrame, methods: list[str], palette: list) -> None:
    """Bar chart of task_success_rate grouped by method and setting category."""
    target_metric = 'task_success_rate'
    sub = df[df['metric'] == target_metric].copy()
    if sub.empty:
        return
    sub['se'] = _compute_se(sub)
    has_setting_col = 'setting' in sub.columns
    if has_setting_col:
        mask_agg = sub['setting'].isna() | (sub['setting'].astype(str).str.len() == 0)
        agg = sub[mask_agg]
        has_settings = sub[~mask_agg]
    else:
        agg = sub
        has_settings = pd.DataFrame(columns=sub.columns)
    if not agg.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        sns.barplot(data=agg, x='method', y='value', hue='method', palette=palette, ax=ax, legend=False)
        ax.errorbar(agg['method'], agg['value'], yerr=agg['se'], fmt='none', color='black', capsize=5)
        ax.set_ylabel(target_metric)
        ax.set_title(f'{target_metric} by Method')
        _save_fig(fig, 'success_rate_bar.png')
    if not has_settings.empty:
        hs = has_settings.copy()
        hs['category'] = hs['setting'].astype(str)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH * 1.25, _FIG_HEIGHT))
        sns.barplot(data=hs, x='category', y='value', hue='method', palette=palette, ax=ax)
        ax.set_ylabel(target_metric)
        ax.set_xlabel('Category (setting)')
        ax.set_title(f'{target_metric} by Category and Method')
        ax.tick_params(axis='x', rotation=45)
        _save_fig(fig, 'success_rate_by_category.png')

def _plot_repair_efficiency(df: pd.DataFrame, methods: list[str], palette: list) -> None:
    """Bar charts of mean_repair_cycles with standard-error bars for each method."""
    target_metric = 'mean_repair_cycles'
    sub = df[df['metric'] == target_metric].copy()
    if sub.empty:
        return
    sub['se'] = _compute_se(sub)
    has_setting_col = 'setting' in sub.columns
    if has_setting_col:
        mask_agg = sub['setting'].isna() | (sub['setting'].astype(str).str.len() == 0)
        agg = sub[mask_agg]
        has_settings = sub[~mask_agg]
    else:
        agg = sub
        has_settings = pd.DataFrame(columns=sub.columns)
    if not agg.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        sns.barplot(data=agg, x='method', y='value', hue='method', palette=palette, ax=ax, legend=False)
        ax.errorbar(agg['method'], agg['value'], yerr=agg['se'], fmt='none', color='black', capsize=5)
        ax.set_ylabel(target_metric)
        ax.set_title(f'{target_metric} by Method')
        _save_fig(fig, 'repair_efficiency.png')
    if not has_settings.empty:
        unique_methods = sorted(has_settings['method'].unique())
        n_methods = max(1, len(unique_methods))
        fig, axes = plt.subplots(1, n_methods, figsize=(_FIG_WIDTH * n_methods, _FIG_HEIGHT), squeeze=False)
        for idx, method_name in enumerate(unique_methods):
            ax_i = axes[0][idx]
            method_data = has_settings[has_settings['method'] == method_name]
            color_idx = methods.index(method_name) % len(palette) if method_name in methods else 0
            sns.barplot(data=method_data, x='setting', y='value', ax=ax_i, color=palette[color_idx], legend=False)
            if 'se' in method_data.columns:
                ax_i.errorbar(method_data['setting'], method_data['value'], yerr=method_data['se'], fmt='none', color='black', capsize=3)
            ax_i.set_title(f'{target_metric} — {method_name}')
            ax_i.set_ylabel(target_metric)
            ax_i.tick_params(axis='x', rotation=45)
        _save_fig(fig, 'repair_efficiency_by_setting.png')

def _plot_simulator_fidelity(df: pd.DataFrame, methods: list[str], palette: list) -> None:
    """Bar chart of simulator_fidelity values per task and overall."""
    target_metric = 'simulator_fidelity'
    sub = df[df['metric'] == target_metric].copy()
    if sub.empty:
        return
    sub['se'] = _compute_se(sub)
    has_setting_col = 'setting' in sub.columns
    if has_setting_col:
        mask_agg = sub['setting'].isna() | (sub['setting'].astype(str).str.len() == 0)
        agg = sub[mask_agg]
        has_settings = sub[~mask_agg]
    else:
        agg = sub
        has_settings = pd.DataFrame(columns=sub.columns)
    if not agg.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        sns.barplot(data=agg, x='method', y='value', hue='method', palette=palette, ax=ax, legend=False)
        ax.errorbar(agg['method'], agg['value'], yerr=agg['se'], fmt='none', color='black', capsize=5)
        ax.set_ylabel(target_metric)
        ax.set_title(f'{target_metric} by Method')
        _save_fig(fig, 'simulator_fidelity.png')
    if not has_settings.empty:
        hs = has_settings.copy()
        hs['category'] = hs['setting'].astype(str)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH * 1.25, _FIG_HEIGHT))
        sns.barplot(data=hs, x='category', y='value', hue='method', palette=palette, ax=ax)
        ax.set_ylabel(target_metric)
        ax.set_xlabel('Setting')
        ax.set_title(f'{target_metric} by Setting and Method')
        ax.tick_params(axis='x', rotation=45)
        _save_fig(fig, 'simulator_fidelity_by_setting.png')

def _plot_complexity_sensitivity(df: pd.DataFrame, metrics: list[str], methods: list[str], palette: list) -> None:
    """Line plots showing metric trends across complexity levels."""
    if 'setting' not in df.columns:
        return
    has_setting = df[df['setting'].notna() & (df['setting'].astype(str).str.len() > 0)].copy()
    if has_setting.empty:
        return
    has_setting['complexity_level'] = has_setting['setting'].astype(str)
    for metric_name in metrics:
        metric_df = has_setting[has_setting['metric'] == metric_name]
        if metric_df.empty:
            continue
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH * 1.25, _FIG_HEIGHT))
        for i, method_name in enumerate(sorted(metric_df['method'].unique())):
            method_df = metric_df[metric_df['method'] == method_name].sort_values('complexity_level')
            color = palette[i % len(palette)]
            ax.plot(method_df['complexity_level'], method_df['value'], marker='o', label=method_name, color=color)
            se = _compute_se(method_df)
            ax.fill_between(method_df['complexity_level'], method_df['value'] - se, method_df['value'] + se, alpha=_FILL_ALPHA, color=color)
        ax.set_xlabel('Complexity Level (setting)')
        ax.set_ylabel(metric_name)
        ax.set_title(f'Complexity Sensitivity — {metric_name}')
        ax.legend(title='Method')
        ax.tick_params(axis='x', rotation=45)
        safe_name = metric_name.replace(' ', '_').replace('/', '_')
        _save_fig(fig, f'complexity_sensitivity_{safe_name}.png')
