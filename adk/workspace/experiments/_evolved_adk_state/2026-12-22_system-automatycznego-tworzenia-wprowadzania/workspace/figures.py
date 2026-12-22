"""Reads results.csv and generates comparison figures for the thesis, producing bar charts and box plots comparing dag_pipeline and sequential_pipeline across experimental conditions."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from typing import Optional
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 6.0
_PALETTE: list[str] = ['#4C72B0', '#DD8452']

def _generate_grouped_bar_chart(df: pd.DataFrame, metric_col: str, filename: str, metric_label: str, fig_width: float, fig_height: float, palette: list[str]) -> None:
    """Generates a grouped bar chart comparing the metric across methods and settings."""
    has_setting = 'setting' in df.columns and df['setting'].notna().any()
    has_std = 'std_dev' in df.columns and df['std_dev'].notna().any()
    if has_setting:
        plot_df = df[df['setting'].notna() & (df['setting'] != '')].copy()
    else:
        plot_df = df.copy()
    if plot_df.empty:
        plot_df = df.copy()
    methods = sorted(plot_df['method'].unique())
    settings = sorted(plot_df['setting'].fillna('aggregate').unique()) if has_setting else ['aggregate']
    if not has_setting or len(settings) <= 1:
        fig, ax = plt.subplots(figsize=(fig_width, fig_height))
        sns.set_style('whitegrid')
        x = range(len(methods))
        bar_width = 0.6
        values = []
        errors = []
        for m in methods:
            subset = plot_df[plot_df['method'] == m]
            val = subset[metric_col].mean() if metric_col in subset.columns else 0.0
            err = subset['std_dev'].mean() if 'std_dev' in subset.columns else 0.0
            values.append(val)
            errors.append(err)
        ax.bar(x, values, bar_width, yerr=errors, capsize=5, color=palette[0], edgecolor='black', linewidth=0.5)
        ax.set_xlabel('Method', fontsize=12)
        ax.set_ylabel(metric_label, fontsize=12)
        ax.set_title(f'{metric_label} Comparison', fontsize=14)
        ax.set_xticks(list(x))
        ax.set_xticklabels(methods, fontsize=11)
    else:
        n_methods = len(methods)
        n_settings = len(settings)
        sub_width = 0.8 / n_methods
        fig, ax = plt.subplots(figsize=(fig_width, fig_height))
        sns.set_style('whitegrid')
        x = range(n_settings)
        for i, method in enumerate(methods):
            offset = (i - (n_methods - 1) / 2) * sub_width
            positions = [xi + offset for xi in x]
            values = []
            errors = []
            for s in settings:
                subset = plot_df[(plot_df['method'] == method) & (plot_df['setting'].fillna('aggregate') == s)]
                val = subset[metric_col].mean() if metric_col in subset.columns else 0.0
                err = subset['std_dev'].mean() if 'std_dev' in subset.columns and subset['std_dev'].notna().any() else 0.0
                values.append(val)
                errors.append(err)
            ax.bar(positions, values, sub_width * 0.9, yerr=errors, capsize=3, color=palette[i % len(palette)], label=method, edgecolor='black', linewidth=0.5)
        ax.set_xlabel('Complexity Setting', fontsize=12)
        ax.set_ylabel(metric_label, fontsize=12)
        ax.set_title(f'{metric_label} Comparison', fontsize=14)
        ax.set_xticks(list(x))
        ax.set_xticklabels([str(s) for s in settings], fontsize=11)
        ax.legend(title='Method', loc='best')
    plt.tight_layout()
    plt.savefig(os.path.join('figures', filename), dpi=150)
    plt.close()

def _generate_box_plot(df: pd.DataFrame, metric_col: str, filename: str, metric_label: str, fig_width: float, fig_height: float, palette: list[str]) -> None:
    """Generates a box plot showing distribution of the metric per method and setting."""
    has_setting = 'setting' in df.columns and df['setting'].notna().any()
    if has_setting:
        df_plot = df.copy()
        df_plot['group'] = df_plot['method'].astype(str) + ' | ' + df_plot['setting'].fillna('aggregate')
        hue_order = sorted(df_plot['group'].unique())
    else:
        df_plot = df.copy()
        df_plot['group'] = df_plot['method'].astype(str)
        hue_order = sorted(df_plot['group'].unique())
    fig, ax = plt.subplots(figsize=(fig_width, fig_height))
    sns.set_style('whitegrid')
    value_col = metric_col
    sns.boxplot(data=df_plot, x='method', y=value_col, hue='group', ax=ax, palette=palette[:len(hue_order)], legend=True)
    ax.set_xlabel('Method', fontsize=12)
    ax.set_ylabel(metric_label, fontsize=12)
    ax.set_title(f'{metric_label} Distribution', fontsize=14)
    plt.tight_layout()
    plt.savefig(os.path.join('figures', filename), dpi=150)
    plt.close()

def generate_figures() -> None:
    """Reads results.csv from the workspace root directory and produces all thesis comparison figures into the figures/ directory. The function takes no arguments. It creates the figures/ directory if it does not exist. It generates the following figures: (1) verification_success_rate_comparison.png — a grouped bar chart comparing mean verification_success_rate between method 'dag_pipeline' and 'sequential_pipeline' across complexity settings, with error bars showing standard deviation; (2) error_recovery_rate_comparison.png — a grouped bar chart comparing mean error_recovery_rate between the two methods across complexity settings, with error bars; (3) verification_success_rate_boxplot.png — a box plot showing the distribution of verification_success_rate per method and complexity setting; (4) error_recovery_rate_boxplot.png — a box plot showing the distribution of error_recovery_rate per method and complexity setting. Each figure uses consistent styling, axis labels in English, and a legend distinguishing the two methods. The function writes no return value. If results.csv does not exist or contains no rows, the function returns without producing figures."""
    _FIG_WIDTH: float = 10.0
    _FIG_HEIGHT: float = 6.0
    _PALETTE: list[str] = ['#4C72B0', '#DD8452']
    csv_path = 'results.csv'
    if not os.path.isfile(csv_path):
        return
    df = pd.read_csv(csv_path)
    if df.empty:
        return
    os.makedirs('figures', exist_ok=True)
    metrics_to_plot = [('verification_success_rate', 'verification_success_rate_comparison.png', 'Verification Success Rate'), ('error_recovery_rate', 'error_recovery_rate_comparison.png', 'Error Recovery Rate')]
    for metric_col, bar_filename, metric_label in metrics_to_plot:
        if metric_col not in df.columns:
            continue
        _generate_grouped_bar_chart(df, metric_col, bar_filename, metric_label, _FIG_WIDTH, _FIG_HEIGHT, _PALETTE)
    for metric_col, box_filename, metric_label in [('verification_success_rate', 'verification_success_rate_boxplot.png', 'Verification Success Rate'), ('error_recovery_rate', 'error_recovery_rate_boxplot.png', 'Error Recovery Rate')]:
        if metric_col not in df.columns:
            continue
        _generate_box_plot(df, metric_col, box_filename, metric_label, _FIG_WIDTH, _FIG_HEIGHT, _PALETTE)
