"""Generates analytical figures from the experiment results, including sensitivity analysis plots across anomaly magnitudes."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import os

FIG_SIZE: tuple[int, int] = (10, 6)
SAVE_DPI: int = 150
_GRID_ALPHA: float = 0.7
_MAX_METRIC: float = 1.0

def _categorize_method(method: str) -> str | None:
    """Maps a raw method string to a baseline ('zscore') or ensemble ('ensemble') group based on prefix."""
    if method.startswith('zscore'):
        return 'zscore'
    if method.startswith('ensemble'):
        return 'ensemble'
    return None

def generate_figures() -> None:
    """Reads the experiment results from 'results.csv' in the workspace root and generates analytical figures in the 'figures/' directory. It identifies methods by string prefix matching: rows whose method starts with 'zscore' are attributed to the Z-score baseline, and rows starting with 'ensemble' are attributed to the random subspace ensemble. It creates a bar chart comparing the mean values of the 'accuracy', 'precision', 'recall', and 'f1_score' metrics for these two method groups, and a line plot showing the trend of the 'f1_score' for each method group across different anomaly magnitudes to illustrate robustness."""
    os.makedirs('figures', exist_ok=True)
    try:
        df = pd.read_csv('results.csv')
    except FileNotFoundError:
        print('Error: results.csv not found in workspace root.')
        return

    if 'method' not in df.columns or 'metric' not in df.columns or 'value' not in df.columns:
        print('Error: missing required columns in results.csv.')
        return

    df['method_group'] = df['method'].apply(_categorize_method)
    df = df[df['method_group'].notna()]
    if df.empty:
        print('Error: no rows matching zscore or ensemble methods found in results.csv.')
        return

    metrics = ['accuracy', 'precision', 'recall', 'f1_score']
    available_metrics = [m for m in metrics if m in df['metric'].values]
    if not available_metrics:
        print('Error: none of the expected metrics found in results.csv.')
        return

    mean_df = df.groupby(['method_group', 'metric'])['value'].mean().unstack(level='metric')
    for m in available_metrics:
        if m not in mean_df.columns:
            mean_df[m] = 0.0
    mean_df = mean_df[available_metrics]

    fig, ax = plt.subplots(figsize=FIG_SIZE)
    mean_df.T.plot(kind='bar', ax=ax, legend=True)
    ax.set_title('Comparison of Mean Performance Metrics')
    ax.set_xlabel('Method Group')
    ax.set_ylabel('Mean Value')
    ax.set_ylim(0, _MAX_METRIC)
    ax.legend(title='Metric')
    ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)
    plt.tight_layout()
    plt.savefig(os.path.join('figures', 'metric_comparison.png'), dpi=SAVE_DPI)
    plt.close(fig)

    if 'f1_score' not in available_metrics:
        print('No f1_score data found for sensitivity plot.')
        return

    f1_df = df[df['metric'] == 'f1_score']
    if 'magnitude' not in f1_df.columns:
        print('No magnitude data found for sensitivity plot.')
        return

    fig, ax = plt.subplots(figsize=FIG_SIZE)
    for group in ['zscore', 'ensemble']:
        subset = f1_df[f1_df['method_group'] == group]
        if not subset.empty:
            mean_vals = subset.groupby('magnitude')['value'].mean().sort_index()
            ax.plot(mean_vals.index, mean_vals.values, marker='o', label=group)
    ax.set_title('Sensitivity Analysis: F1 Score vs Anomaly Magnitude')
    ax.set_xlabel('Anomaly Magnitude')
    ax.set_ylabel('F1 Score')
    ax.legend(title='Method Group')
    ax.grid(linestyle='--', alpha=_GRID_ALPHA)
    plt.tight_layout()
    plt.savefig(os.path.join('figures', 'sensitivity_analysis.png'), dpi=SAVE_DPI)
    plt.close(fig)
