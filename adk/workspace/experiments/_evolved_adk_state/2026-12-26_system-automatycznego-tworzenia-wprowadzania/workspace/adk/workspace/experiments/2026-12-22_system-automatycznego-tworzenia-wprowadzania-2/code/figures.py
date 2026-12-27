"""Reads results.csv from the workspace root and generates publication-quality comparison figures for completion rate, retry efficiency, verification pass rate, and throughput across experimental conditions into the figures/ directory."""
import math
import os
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns

def generate_figures() -> None:
    """Reads results.csv from the current working directory and produces publication-quality comparison figures in the figures/ directory (created if absent). Generates four figures: (1) completion_rate_bar.png — grouped bar chart of mean task_completion_rate by method and setting with standard-error whiskers; (2) retry_efficiency_boxplot.png — box plot of retry_efficiency by method for the aggregate condition; (3) verification_pass_rate_bar.png — grouped bar chart of mean verification_pass_rate by method and setting with standard-error whiskers; (4) throughput_boxplot.png — box plot of throughput by method for the aggregate condition. Each figure uses a consistent style (seaborn theme, fixed font sizes for axis labels and legends), saves at _DPI resolution with _FIG_WIDTH x _FIG_HEIGHT dimensions, and closes the figure handle after saving. If results.csv is missing or empty, raises FileNotFoundError. The method column values are 'graph_harness' and 'linear_harness'. Setting strings follow 'key=value;key=value' format; rows with empty setting are aggregate rows. The function takes no required arguments (the harness calls it without arguments)."""
    df = _load_results()
    agg_df, setting_df = _separate_aggregate(df)
    os.makedirs('figures', exist_ok=True)
    _apply_style()
    _plot_grouped_bar(agg_df, 'task_completion_rate', os.path.join('figures', 'completion_rate_bar.png'))
    _plot_boxplot(setting_df, 'retry_efficiency', os.path.join('figures', 'retry_efficiency_boxplot.png'))
    _plot_grouped_bar(agg_df, 'verification_pass_rate', os.path.join('figures', 'verification_pass_rate_bar.png'))
    _plot_boxplot(setting_df, 'throughput', os.path.join('figures', 'throughput_boxplot.png'))

def _load_results() -> pd.DataFrame:
    """Reads the results.csv file from the current working directory. Returns a DataFrame with columns: method (str), metric (str), value (float), std_dev (Optional[float]), n_runs (Optional[int]), setting (str). Raises FileNotFoundError if the file does not exist. An empty or header-only CSV raises ValueError."""
    path = os.path.join(os.getcwd(), 'results.csv')
    if not os.path.exists(path):
        raise FileNotFoundError(f'results.csv not found at {path}')
    df = pd.read_csv(path)
    if df.empty:
        raise ValueError('results.csv is empty (no data rows)')
    return df

def _separate_aggregate(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    """Splits the results DataFrame into aggregate rows (where setting is empty or NaN) and per-setting rows (where setting is non-empty). Returns a tuple (aggregate_df, setting_df) preserving all original columns and index types."""
    setting_col = df['setting']
    is_agg = setting_col.isna() | (setting_col.astype(str).str.strip() == '')
    aggregate_df = df[is_agg].copy()
    setting_df = df[~is_agg].copy()
    return (aggregate_df, setting_df)

def _parse_setting(setting: str) -> str:
    """Converts a semicolon-delimited key=value setting string into a human-readable label suitable for plot legends and axis ticks. For example 'complexity=high;harness=graph' becomes 'complexity=high, harness=graph'. Returns 'Aggregate' if the input is empty or NaN. An empty string or NaN returns 'Aggregate'."""
    if pd.isna(setting) or setting is None:
        return 'Aggregate'
    setting = str(setting).strip()
    if not setting:
        return 'Aggregate'
    parts = [p.strip() for p in setting.split(';') if p.strip()]
    if not parts:
        return 'Aggregate'
    return ', '.join(parts)

def _plot_grouped_bar(agg: pd.DataFrame, metric_name: str, filepath: str) -> None:
    """Creates a grouped bar chart for the given metric from the aggregate DataFrame. X-axis groups by method, hue distinguishes settings. Bar heights are mean values; error bars represent standard error. Saves to filepath. Closes the figure after saving."""
    from parameters import COMPARISON_BAR_WIDTH
    sub = agg[agg['metric'] == metric_name]
    if sub.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        ax.text(0.5, 0.5, f'No data for metric: {metric_name}', ha='center', va='center', transform=ax.transAxes, fontsize=14)
        fig.savefig(filepath, dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
        return
    sub = sub.copy()
    setting_col = sub['setting']
    is_valid = setting_col.notna() & (setting_col.astype(str).str.strip() != '')
    sub = sub[is_valid]
    if sub.empty:
        sub = agg[agg['metric'] == metric_name].copy()
        sub['setting'] = 'Aggregate'
    pivot = sub.pivot_table(index='method', columns='setting', values='value', aggfunc='mean')
    pivot = pivot.dropna(axis=1, how='all')
    pivot = pivot.dropna(axis=0, how='all')
    stderr = None
    if 'std_dev' in sub.columns:
        raw_std = sub.pivot_table(index='method', columns='setting', values='std_dev', aggfunc='mean')
        n_runs = sub.pivot_table(index='method', columns='setting', values='n_runs', aggfunc='mean')
        stderr = (raw_std / raw_std.index.map(lambda _: 1)).copy()
        for idx in pivot.index:
            for col in pivot.columns:
                nr = n_runs.loc[idx, col] if col in n_runs.columns else float('nan')
                sd = raw_std.loc[idx, col] if col in raw_std.columns else float('nan')
                if pd.notna(nr) and pd.notna(sd) and (nr > 0):
                    stderr.loc[idx, col] = sd / math.sqrt(nr)
                else:
                    stderr.loc[idx, col] = 0.0
    if stderr is None:
        stderr = pd.DataFrame(0.0, index=pivot.index, columns=pivot.columns)
    else:
        stderr = stderr.reindex(index=pivot.index, columns=pivot.columns).fillna(0)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    methods = list(pivot.index)
    settings = [str(c) for c in pivot.columns]
    n_methods = len(methods)
    n_settings = len(settings)
    palette = sns.color_palette('husl', max(n_settings, 1))
    bar_width = COMPARISON_BAR_WIDTH / max(n_methods, 1)
    for i, method in enumerate(methods):
        x_pos = i * (n_methods * bar_width + 0.2 * n_methods) + (n_methods - 1) * bar_width / 2
        for j, setting in enumerate(pivot.columns):
            bar_x = x_pos + (j - (n_settings - 1) / 2) * bar_width
            val = pivot.loc[method, setting]
            err = stderr.loc[method, setting] if method in stderr.index and setting in stderr.columns else 0.0
            ax.bar(bar_x, val, width=bar_width * 0.9, color=palette[j % len(palette)], edgecolor='black', linewidth=0.5)
            if err > 0:
                ax.errorbar(bar_x, val, yerr=err, fmt='none', color='black', capsize=3, linewidth=1)
    ax.set_xticks([i * (n_methods * bar_width + 0.2 * n_methods) + (n_methods - 1) * bar_width / 2 for i in range(n_methods)])
    ax.set_xticklabels(methods, rotation=45, ha='right')
    from matplotlib.patches import Patch
    legend_elements = [Patch(facecolor=palette[j % len(palette)], label=settings[j]) for j in range(len(settings))]
    ax.legend(handles=legend_elements, fontsize=11, title='Setting', title_fontsize=12)
    ax.set_xlabel('Method', fontsize=14)
    ax.set_ylabel(metric_name, fontsize=14)
    ax.set_title(metric_name, fontsize=16, fontweight='bold')
    sns.despine()
    fig.savefig(filepath, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_boxplot(setting_df: pd.DataFrame, metric_name: str, filepath: str) -> None:
    """Creates a box plot for the given metric from the per-setting DataFrame, grouped by method with hue distinguishing settings. Saves the figure to filepath at _DPI resolution with _FIG_WIDTH and _FIG_HEIGHT. Closes the figure after saving. If setting_df is empty, saves an empty axes figure with a note annotation."""
    sub = setting_df[setting_df['metric'] == metric_name]
    if sub.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        ax.text(0.5, 0.5, f'No data for metric: {metric_name}', ha='center', va='center', transform=ax.transAxes, fontsize=14)
        fig.savefig(filepath, dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.boxplot(data=sub, x='method', y='value', hue='setting', ax=ax)
    ax.set_xlabel('Method', fontsize=14)
    ax.set_ylabel(metric_name, fontsize=14)
    ax.set_title(metric_name, fontsize=16, fontweight='bold')
    ax.legend(fontsize=11, title='Setting', title_fontsize=12)
    sns.despine()
    fig.savefig(filepath, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def _apply_style() -> None:
    """Applies a consistent seaborn visual style and matplotlib rc parameters for publication-quality output: white background, grid on y-axis only, consistent font size for tick labels (12pt), axis labels (14pt), title (16pt bold), and legend (11pt). Idempotent: calling it multiple times has no cumulative effect."""
    sns.set_theme(style='white', font='sans-serif')
    matplotlib.rcParams.update({'axes.facecolor': 'white', 'figure.facecolor': 'white', 'axes.grid': True, 'axes.grid.axis': 'y', 'xtick.labelsize': 12, 'ytick.labelsize': 12, 'axes.labelsize': 14, 'axes.titlesize': 16, 'axes.titleweight': 'bold', 'legend.fontsize': 11, 'savefig.dpi': _DPI})
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_DPI: int = 300
