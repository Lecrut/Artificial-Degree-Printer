"""Module for generating and saving visualizations from the experimental results CSV file."""

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
from pathlib import Path


def plot_results() -> None:
    """Reads 'results.csv' from the workspace root, generates outcome distribution plots, and saves them into the 'figures/' directory."""
    results_path = Path('results.csv')
    if not results_path.exists():
        return

    df = pd.read_csv(results_path)
    figures_dir = Path('figures')
    figures_dir.mkdir(exist_ok=True)

    # 1. Outcome Distribution: Win Rate vs Random, Draw Rate vs Random, Loss Rate vs Random
    outcome_metrics = [
        'win_rate_vs_random',
        'draw_rate_vs_random',
        'loss_rate_vs_random'
    ]

    if df.empty:
        return

    # We will plot the distribution of results for each metric against a baseline or just the values themselves.
    # Since the CSV contains method, metric, value columns:
    # Each row is one metric for one method. 
    # However, standard experiments usually have multiple runs aggregated into mean/std in CSV,
    # OR multiple rows per method/metric if n_runs > 1 and not aggregated.
    # The prompt says: "rows method,metric,value (optional std_dev,n_runs)... repetitions are aggregated".
    # So typically we have one row per method-metric pair with the mean value.
    
    # To visualize "distribution" or comparison, we can plot the values as points or bars.
    # Let's create a bar chart comparing methods for each outcome metric.

    # Get unique metrics present in the dataframe that relate to outcomes
    available_outcomes = [m for m in outcome_metrics if m in df['metric'].values]
    
    if not available_outcomes:
        return

    # Reshape data for plotting: method as x-axis, value as y-axis, hue=metric
    # First, filter only the metrics we care about
    outcome_df = df[df['metric'].isin(available_outcomes)]
    
    if outcome_df.empty:
        return

    fig, axes = plt.subplots(1, len(available_outcomes), figsize=(6 * len(available_outcomes), 4))
    if len(available_outcomes) == 1:
        axes = [axes]

    for i, metric in enumerate(available_outcomes):
        ax = axes[i]
        metric_data = outcome_df[outcome_df['metric'] == metric]
        
        # Prepare data for seaborn barplot
        x_vals = metric_data['method'].values
        y_vals = metric_data['value'].values
        
        sns.barplot(x=x_vals, y=y_vals, ax=ax, palette='viridis')
        ax.set_title(f'{metric.replace("_vs_random", "")} Rate')
        ax.set_xlabel('Method')
        ax.set_ylabel('Value')
        # Rotate x labels if necessary
        plt.setp(ax.get_xticklabels(), rotation=45, ha='right')

    plt.tight_layout()
    fig.savefig(figures_dir / 'outcome_distribution.png', dpi=150)
    plt.close(fig)
