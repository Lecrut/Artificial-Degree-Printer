"""Reads results.csv from the workspace root and produces convergence plots and comparison charts saved into the figures/ directory."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from academic_blueprint import BATCH_SIZE, DIRICHLET_ALPHAS, GRADIENT_NORM_THRESHOLD, LEARNING_RATE, LOCAL_EPOCHS, METHOD_ADAPTIVE_FEDPROX, METHOD_FEDAVG, METHOD_FIXED_FEDPROX, MU_ADAPTIVE_INITIAL, MU_ADAPTIVE_MAX, MU_ADAPTIVE_MIN, MU_ADAPTIVE_STEP, MU_FIXED, N_CLASSES, N_CLIENTS, N_FEATURES, N_SAMPLES, REPETITIONS, ROUNDS, SEEDS, STRAGGLER_PROBS
_RESULTS_CSV: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_FIG_WIDTH: float = 12.0
_FIG_HEIGHT: float = 6.0
_DPI: int = 150
_METRICS: list = ['final_loss', 'mean_gradient_norm']
_METRIC_FILENAME_MAP: dict[str, str] = {'final_loss': 'convergence_final_loss.png', 'mean_gradient_norm': 'comparison_mean_gradient_norm.png'}

def plot_results() -> None:
    """Main plotting entry point. Reads results.csv from the workspace root (columns: method, metric, value, optional std_dev, n_runs, setting). Creates the figures/ directory if it does not exist. Produces at least the following figures, each saved as a PNG using the module-level constants _FIG_WIDTH and _FIG_HEIGHT for figure size and _DPI for resolution (these three constants MUST be referenced by every internal plotting helper — they must not be hardcoded inline):

    1. convergence_final_loss.png — For each (method, setting) combination, a bar or line plot of mean final_loss with error bars (std_dev if available, otherwise not shown). The x-axis is the setting key (e.g. Dirichlet alpha or straggler probability); the y-axis is mean final_loss. Each method gets a distinct colour/line style. Legend labels match the method column values exactly.

    2. comparison_mean_gradient_norm.png — Same layout as convergence_final_loss.png but for the metric mean_gradient_norm.

    3. metric_comparison_all.png — A grouped bar chart comparing all metrics side-by-side across methods for each setting, enabling direct visual comparison.

    4. summary_heatmap.png — A heatmap for each metric where rows are settings, columns are methods, and cell values are the aggregated metric values (mean). Colour scale is per-metric.

    If results.csv does not exist or is empty, the function prints a message and returns without error. If a specific metric or setting combination is missing from results.csv, the corresponding subplot or panel is skipped gracefully (no crash). All filenames are deterministic. The function uses no required arguments."""
    if not os.path.exists(_RESULTS_CSV):
        print(f'{_RESULTS_CSV} not found. Skipping plot generation.')
        return
    df = pd.read_csv(_RESULTS_CSV)
    if df.empty:
        print(f'{_RESULTS_CSV} is empty. Skipping plot generation.')
        return
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    n_methods = len(df['method'].unique())
    palette = sns.color_palette('deep', n_methods)
    method_names = sorted(df['method'].unique())
    color_map = {m: palette[i] for i, m in enumerate(method_names)}
    has_setting = 'setting' in df.columns
    has_std = 'std_dev' in df.columns
    if has_setting:
        setting_rows = df[df['setting'].notna() & (df['setting'] != '')].copy()
    else:
        setting_rows = pd.DataFrame(columns=df.columns)
    if has_setting:
        agg_mask = df['setting'].isna() | (df['setting'] == '')
    else:
        agg_mask = pd.Series([True] * len(df), index=df.index)
    agg_rows = df[agg_mask]
    settings = sorted(setting_rows['setting'].unique()) if has_setting else ['']
    metrics = sorted(df['metric'].unique())
    for metric_name in metrics:
        metric_data = df[df['metric'] == metric_name]
        if metric_data.empty:
            continue
        output_filename = _METRIC_FILENAME_MAP.get(metric_name, f'convergence_{metric_name}.png')
        _plot_convergence(metric_data, metric_name, output_filename, settings, method_names, color_map, has_setting, has_std, agg_rows)
    _plot_grouped_bars(df, metrics, settings, method_names, color_map, has_setting, has_std, agg_rows)
    _plot_summary_heatmap(df, metrics, settings, method_names, has_setting)

def _plot_convergence(metric_data: pd.DataFrame, metric_name: str, output_filename: str, settings: list[str], method_names: list[str], color_map: dict[str, tuple[float, float, float]], has_setting: bool, has_std: bool, agg_rows: pd.DataFrame) -> None:
    """Create a bar or line plot of mean metric values with error bars per setting or aggregated."""
    if has_setting and len(settings) > 0 and (settings != ['']):
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        n_settings = len(settings)
        x = np.arange(n_settings)
        bar_width = 0.8 / max(len(method_names), 1)
        for i, method in enumerate(method_names):
            means: list[float] = []
            stds: list[float] = []
            for s in settings:
                sub = metric_data[(metric_data['method'] == method) & (metric_data['setting'] == s)]
                if sub.empty:
                    means.append(0.0)
                    stds.append(0.0)
                else:
                    means.append(float(sub['value'].mean()))
                    stds.append(float(sub['std_dev'].mean()) if has_std and 'std_dev' in sub.columns else 0.0)
            pos = x + i * bar_width
            err = stds if has_std and any((sv > 0 for sv in stds)) else None
            ax.bar(pos, means, bar_width, label=method, yerr=err, color=color_map[method], capsize=3)
        ax.set_xticks(x + 0.8 / max(len(method_names), 1) / 2)
        ax.set_xticklabels(settings, rotation=45, ha='right')
        ax.set_xlabel('Setting')
        ax.set_ylabel(metric_name)
        ax.set_title(f'{metric_name} by Setting')
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, output_filename), dpi=_DPI)
        plt.close(fig)
    else:
        sub = agg_rows[agg_rows['metric'] == metric_name]
        if sub.empty:
            return
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        methods_present = [m for m in method_names if m in sub['method'].unique()]
        if not methods_present:
            return
        means = [float(sub[sub['method'] == m]['value'].mean()) for m in methods_present]
        stds = [float(sub[sub['method'] == m]['std_dev'].mean()) for m in methods_present] if has_std and 'std_dev' in sub.columns else [0.0] * len(methods_present)
        err = stds if has_std and any((sv > 0 for sv in stds)) else None
        bars = ax.bar(methods_present, means, yerr=err, capsize=3, color=[color_map[m] for m in methods_present])
        ax.set_xlabel('Method')
        ax.set_ylabel(metric_name)
        ax.set_title(f'{metric_name} — Aggregated')
        for bar_item, mean_val in zip(bars, means):
            ax.text(bar_item.get_x() + bar_item.get_width() / 2, bar_item.get_height(), f'{mean_val:.4f}', ha='center', va='bottom', fontsize=9)
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, output_filename), dpi=_DPI)
        plt.close(fig)

def _plot_grouped_bars(df: pd.DataFrame, metrics: list[str], settings: list[str], method_names: list[str], color_map: dict[str, tuple[float, float, float]], has_setting: bool, has_std: bool, agg_rows: pd.DataFrame) -> None:
    """Create a grouped bar chart comparing all metrics across methods for each setting."""
    filename = os.path.join(_FIGURES_DIR, 'metric_comparison_all.png')
    if has_setting and settings != ['']:
        n_settings = len(settings)
        n_metrics = len(metrics)
        n_methods = len(method_names)
        fig, axes = plt.subplots(1, n_settings, figsize=(_FIG_WIDTH * max(n_settings, 1) / 2, _FIG_HEIGHT), squeeze=False)
        axes_flat = axes.flatten()
        for si, s in enumerate(settings):
            ax = axes_flat[si]
            x = np.arange(n_metrics)
            bar_width = 0.8 / max(n_methods, 1)
            for mi, method in enumerate(method_names):
                means: list[float] = []
                stds: list[float] = []
                for metric_name in metrics:
                    sub = df[(df['method'] == method) & (df['metric'] == metric_name) & (df['setting'] == s)]
                    if sub.empty:
                        means.append(0.0)
                        stds.append(0.0)
                    else:
                        means.append(float(sub['value'].mean()))
                        stds.append(float(sub['std_dev'].mean()) if has_std and 'std_dev' in sub.columns else 0.0)
                pos = x + mi * bar_width
                err = stds if has_std and any((sv > 0 for sv in stds)) else None
                ax.bar(pos, means, bar_width, label=method, yerr=err, color=color_map[method], capsize=3)
            ax.set_xticks(x + 0.8 / max(n_methods, 1) / 2)
            ax.set_xticklabels(metrics, rotation=45, ha='right')
            ax.set_title(f'Setting: {s}')
            ax.set_ylabel('Value')
            ax.legend(fontsize=8)
        fig.suptitle('All Metrics by Setting and Method')
        fig.tight_layout()
        fig.savefig(filename, dpi=_DPI)
        plt.close(fig)
    else:
        sub = agg_rows if not agg_rows.empty else df
        n_metrics = len(metrics)
        n_methods = len(method_names)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        x = np.arange(n_metrics)
        bar_width = 0.8 / max(n_methods, 1)
        for mi, method in enumerate(method_names):
            means: list[float] = []
            stds: list[float] = []
            for metric_name in metrics:
                method_sub = sub[(sub['method'] == method) & (sub['metric'] == metric_name)]
                if method_sub.empty:
                    means.append(0.0)
                    stds.append(0.0)
                else:
                    means.append(float(method_sub['value'].mean()))
                    stds.append(float(method_sub['std_dev'].mean()) if has_std and 'std_dev' in method_sub.columns else 0.0)
            pos = x + mi * bar_width
            err = stds if has_std and any((sv > 0 for sv in stds)) else None
            ax.bar(pos, means, bar_width, label=method, yerr=err, color=color_map[method], capsize=3)
        ax.set_xticks(x + 0.8 / max(n_methods, 1) / 2)
        ax.set_xticklabels(metrics)
        ax.set_ylabel('Value')
        ax.set_title('All Metrics — Aggregated Comparison')
        ax.legend()
        fig.tight_layout()
        fig.savefig(filename, dpi=_DPI)
        plt.close(fig)

def _plot_summary_heatmap(df: pd.DataFrame, metrics: list[str], settings: list[str], method_names: list[str], has_setting: bool) -> None:
    """Create a single summary heatmap image with one subplot panel per metric."""
    filename = os.path.join(_FIGURES_DIR, 'summary_heatmap.png')
    pivot_tables: list[pd.DataFrame] = []
    metric_titles: list[str] = []
    for metric_name in metrics:
        metric_data = df[df['metric'] == metric_name]
        if metric_data.empty:
            continue
        if has_setting and settings != ['']:
            setting_rows = metric_data[metric_data['setting'].notna() & (metric_data['setting'] != '')]
            if setting_rows.empty:
                continue
            pivot_data = setting_rows.pivot_table(index='setting', columns='method', values='value', aggfunc='mean', fill_value=0.0)
        else:
            if 'setting' in metric_data.columns:
                agg = metric_data[metric_data['setting'].isna() | (metric_data['setting'] == '')]
            else:
                agg = metric_data
            if agg.empty:
                agg = metric_data
            if agg.empty:
                continue
            pivot_data = agg.pivot_table(index='method', columns='metric', values='value', aggfunc='mean', fill_value=0.0)
            if not pivot_data.empty:
                pivot_data = pivot_data.T
                pivot_data.index.name = 'method'
                pivot_data.columns.name = 'metric'
        if pivot_data.empty:
            continue
        pivot_tables.append(pivot_data)
        metric_titles.append(metric_name)
    if not pivot_tables:
        return
    n_panels = len(pivot_tables)
    max_rows = max((pt.shape[0] for pt in pivot_tables))
    max_cols = max((pt.shape[1] for pt in pivot_tables))
    fig_height = max(_FIG_HEIGHT * n_panels, max_rows * 0.5 * n_panels + 2 * n_panels)
    fig_width = max(_FIG_WIDTH, max_cols * 2.5 + 2)
    fig, axes = plt.subplots(n_panels, 1, figsize=(fig_width, fig_height), squeeze=False)
    for idx, (pivot_data, title) in enumerate(zip(pivot_tables, metric_titles)):
        ax = axes[idx, 0]
        sns.heatmap(pivot_data, annot=True, fmt='.4f', cmap='YlOrRd', ax=ax, linewidths=0.5)
        ax.set_title(f'Heatmap — {title}')
    fig.tight_layout()
    fig.savefig(filename, dpi=_DPI)
    plt.close(fig)
