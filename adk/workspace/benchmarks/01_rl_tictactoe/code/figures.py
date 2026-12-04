"""Generates and saves experimental result visualizations from the results.csv file."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
_RESULTS_FILENAME: str = 'results.csv'
_OUTPUT_DIR: str = 'figures'
_FIG_WIDTH: float = 12.0
_FIG_HEIGHT: float = 6.0
_DPI: int = 150
_BAR_WIDTH: float = 0.35
_BAR_COLORS: list[str] = ['#1f77b4', '#d62728']
_POINT_COLOR: str = '#1f77b4'

def _load_results(path: str) -> pd.DataFrame:
    """Reads the experiment results CSV file into a DataFrame."""
    return pd.read_csv(path)

def _extract_aggregated_results(df: pd.DataFrame) -> pd.DataFrame:
    """Extracts aggregate rows (empty setting) from the results DataFrame."""
    return df[df['setting'].isna() | (df['setting'] == '')].copy()

def _create_bar_chart(ax: plt.Axes, agg_df: pd.DataFrame, metric_name: str) -> None:
    """Creates a grouped bar chart for the specified metric comparing methods."""
    metric_data = agg_df[agg_df['metric'] == metric_name]
    if metric_data.empty:
        return
    methods = metric_data['method'].tolist()
    values = metric_data['value'].tolist()
    x_positions = range(len(methods))
    bars = ax.bar(x_positions, values, width=_BAR_WIDTH, color=_BAR_COLORS[:len(methods)], label=methods)
    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(methods)
    ax.set_ylabel(metric_name)
    ax.set_title(f'{metric_name} Comparison')
    ax.legend()

def _create_point_plot(ax: plt.Axes, agg_df: pd.DataFrame, metric_name: str) -> None:
    """Creates a point plot for the specified metric comparing methods."""
    metric_data = agg_df[agg_df['metric'] == metric_name]
    if metric_data.empty:
        return
    methods = metric_data['method'].tolist()
    values = metric_data['value'].tolist()
    std_devs = metric_data['std_dev'].tolist()
    x_positions = range(len(methods))
    errors = [max(0.0, sd) for sd in std_devs]
    ax.errorbar(x_positions, values, yerr=errors, fmt='o', color=_POINT_COLOR, ecolor=_POINT_COLOR, capsize=4, zorder=5, label=metric_name)
    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(methods)
    ax.set_ylabel(metric_name)
    ax.set_title(f'{metric_name} Comparison')
    ax.legend()

def generate_figures() -> None:
    """Reads results.csv from the workspace root and generates visualizations. Saves figures to the figures/ directory: a grouped bar chart comparing the win_rate, avg_moves, and q_value_norm metrics between the 'qlearning' and 'random' methods, and a point plot of these metrics. No return value."""
    if not os.path.exists(_RESULTS_FILENAME):
        return
    df = _load_results(_RESULTS_FILENAME)
    if df.empty:
        return
    if 'setting' not in df.columns:
        df['setting'] = ''
    agg_df = _extract_aggregated_results(df)
    if agg_df.empty:
        return
    available_metrics = [m for m in ['win_rate', 'avg_moves', 'q_value_norm'] if m in df['metric'].values]
    if not available_metrics:
        return
    os.makedirs(_OUTPUT_DIR, exist_ok=True)
    fig, axes = plt.subplots(1, len(available_metrics), figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    if len(available_metrics) == 1:
        axes = [axes]
    for ax, metric in zip(axes, available_metrics):
        _create_bar_chart(ax, agg_df, metric)
    plt.tight_layout()
    bar_path = os.path.join(_OUTPUT_DIR, 'metrics_comparison_bars.png')
    plt.savefig(bar_path, dpi=_DPI)
    plt.close(fig)
    fig, axes = plt.subplots(1, len(available_metrics), figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    if len(available_metrics) == 1:
        axes = [axes]
    for ax, metric in zip(axes, available_metrics):
        _create_point_plot(ax, agg_df, metric)
    plt.tight_layout()
    point_path = os.path.join(_OUTPUT_DIR, 'metrics_comparison_points.png')
    plt.savefig(point_path, dpi=_DPI)
    plt.close(fig)
