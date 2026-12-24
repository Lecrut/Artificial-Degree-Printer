"""Reads results.csv and generates publication-quality comparison figures including success rate bar charts, repair efficiency plots, and complexity sensitivity analysis, saving them into the figures/ directory."""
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
RESULTS_CSV_PATH: str = _RESULTS_CSV_PATH
FIGURES_DIR: str = _FIGURES_DIR
FIG_DPI: int = _FIG_DPI

def generate_figures() -> None:
    """Reads results.csv from the current working directory and generates three categories of publication-quality figures saved into the figures/ directory: (1) success rate bar charts comparing adk_harness vs linear_pipeline grouped by task category, (2) repair efficiency box plots showing mean_repair_cycles distributions for both methods, (3) complexity sensitivity line plots showing metric trends across complexity levels. Each figure is saved as a PNG file. Creates the figures/ directory if it does not exist. Uses the matplotlib Agg backend and seaborn styling. Expects results.csv to contain columns method, metric, value, std_dev, n_runs, setting as produced by the evaluator module. If results.csv is missing or empty, raises FileNotFoundError with a descriptive message."""
    if not os.path.isfile(RESULTS_CSV_PATH):
        raise FileNotFoundError(f"results.csv not found at '{RESULTS_CSV_PATH}'. Run the experiment entrypoint first to produce results.")
    df = pd.read_csv(RESULTS_CSV_PATH)
    if df.empty:
        raise FileNotFoundError(f"results.csv at '{RESULTS_CSV_PATH}' is empty. Run the experiment entrypoint first to produce results.")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    methods = sorted(df['method'].unique())
    metrics = sorted(df['metric'].unique())
    _palette = sns.color_palette('husl', len(methods))
    _plot_success_rate(df, methods, _palette)
    _plot_repair_efficiency(df, methods, _palette)
    _plot_complexity_sensitivity(df, metrics, methods, _palette)

def _plot_success_rate(df: pd.DataFrame, methods: list[str], palette: list) -> None:
    """Bar chart of task_success_rate grouped by method and setting category."""
    target_metric = 'task_success_rate'
    sub = df[df['metric'] == target_metric].copy()
    if sub.empty:
        sub = df[df['metric'].str.contains('success', case=False, na=False)].copy()
    if sub.empty:
        return
    sub['se'] = sub.apply(lambda r: r['std_dev'] / np.sqrt(r['n_runs']) if pd.notna(r.get('std_dev')) and pd.notna(r.get('n_runs')) and (r.get('n_runs', 0) > 0) else 0.0, axis=1)
    if 'setting' in sub.columns:
        has_settings = sub[sub['setting'].notna() & (sub['setting'].astype(str).str.len() > 0)]
        agg = sub[sub['setting'].isna() | (sub['setting'].astype(str).str.len() == 0)]
        if not agg.empty:
            fig, ax = plt.subplots(figsize=(8, 5))
            sns.barplot(data=agg, x='method', y='value', hue='method', palette=palette, ax=ax, legend=False)
            ax.errorbar(agg['method'], agg['value'], yerr=agg['se'], fmt='none', color='black', capsize=5)
            ax.set_ylabel(target_metric)
            ax.set_title(f'{target_metric} by Method')
            fig.tight_layout()
            fig.savefig(os.path.join(FIGURES_DIR, 'success_rate_bar.png'), dpi=FIG_DPI)
            plt.close(fig)
        if not has_settings.empty:
            has_settings = has_settings.copy()
            has_settings['category'] = has_settings['setting'].astype(str)
            fig, ax = plt.subplots(figsize=(10, 5))
            sns.barplot(data=has_settings, x='category', y='value', hue='method', palette=palette, ax=ax)
            ax.set_ylabel(target_metric)
            ax.set_xlabel('Category (setting)')
            ax.set_title(f'{target_metric} by Category and Method')
            ax.tick_params(axis='x', rotation=45)
            fig.tight_layout()
            fig.savefig(os.path.join(FIGURES_DIR, 'success_rate_by_category.png'), dpi=FIG_DPI)
            plt.close(fig)
    else:
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.barplot(data=sub, x='method', y='value', hue='method', palette=palette, ax=ax, legend=False)
        ax.errorbar(sub['method'], sub['value'], yerr=sub['se'], fmt='none', color='black', capsize=5)
        ax.set_ylabel(target_metric)
        ax.set_title(f'{target_metric} by Method')
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR, 'success_rate_bar.png'), dpi=FIG_DPI)
        plt.close(fig)

def _plot_repair_efficiency(df: pd.DataFrame, methods: list[str], palette: list) -> None:
    """Box / bar plots of mean_repair_cycles distributions for each method."""
    target_metric = 'mean_repair_cycles'
    sub = df[df['metric'] == target_metric].copy()
    if sub.empty:
        sub = df[df['metric'].str.contains('repair', case=False, na=False)].copy()
    if sub.empty:
        return
    has_setting = sub[sub.get('setting', pd.Series(dtype=str)).notna() & (sub.get('setting', pd.Series(dtype=str)).astype(str).str.len() > 0)] if 'setting' in sub.columns else pd.DataFrame()
    agg = sub[sub.get('setting', pd.Series(dtype=str)).isna() | (sub.get('setting', pd.Series(dtype=str)).astype(str).str.len() == 0)] if 'setting' in sub.columns else sub
    if not agg.empty:
        fig, ax = plt.subplots(figsize=(8, 5))
        sns.boxplot(data=agg, x='method', y='value', hue='method', palette=palette, ax=ax, legend=False)
        ax.set_ylabel(target_metric)
        ax.set_title(f'{target_metric} by Method')
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR, 'repair_efficiency.png'), dpi=FIG_DPI)
        plt.close(fig)
    if not has_setting.empty:
        has_setting = has_setting.copy()
        fig, axes = plt.subplots(1, max(1, has_setting['method'].nunique()), figsize=(6 * max(1, has_setting['method'].nunique()), 5), squeeze=False)
        for idx, method_name in enumerate(sorted(has_setting['method'].unique())):
            ax_i = axes[0][idx]
            method_data = has_setting[has_setting['method'] == method_name]
            sns.boxplot(data=method_data, x='setting', y='value', ax=ax_i, color=palette[methods.index(method_name) % len(palette)])
            ax_i.set_title(f'{target_metric} \u2014 {method_name}')
            ax_i.set_ylabel(target_metric)
            ax_i.tick_params(axis='x', rotation=45)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR, 'repair_efficiency_by_setting.png'), dpi=FIG_DPI)
        plt.close(fig)

def _plot_complexity_sensitivity(df: pd.DataFrame, metrics: list[str], methods: list[str], palette: list) -> None:
    """Line plots showing metric trends across complexity levels from the setting column."""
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
        fig, ax = plt.subplots(figsize=(10, 5))
        for i, method_name in enumerate(sorted(metric_df['method'].unique())):
            method_df = metric_df[metric_df['method'] == method_name]
            method_df = method_df.sort_values('complexity_level')
            ax.plot(method_df['complexity_level'], method_df['value'], marker='o', label=method_name, color=palette[i % len(palette)])
            if 'std_dev' in method_df.columns:
                ax.fill_between(method_df['complexity_level'], method_df['value'] - method_df['std_dev'].fillna(0), method_df['value'] + method_df['std_dev'].fillna(0), alpha=_FILL_ALPHA, color=palette[i % len(palette)])
        ax.set_xlabel('Complexity Level (setting)')
        ax.set_ylabel(metric_name)
        ax.set_title(f'Complexity Sensitivity \u2014 {metric_name}')
        ax.legend(title='Method')
        ax.tick_params(axis='x', rotation=45)
        fig.tight_layout()
        safe_name = metric_name.replace(' ', '_').replace('/', '_')
        fig.savefig(os.path.join(FIGURES_DIR, f'complexity_sensitivity_{safe_name}.png'), dpi=FIG_DPI)
        plt.close(fig)
