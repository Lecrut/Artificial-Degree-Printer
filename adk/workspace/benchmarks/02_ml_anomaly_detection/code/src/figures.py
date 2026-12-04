"""Generates comparative performance plots by reading experimental results from a CSV file."""
import os
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
DPI: int = 150

_FIG_WIDTH: int = 10
_FIG_HEIGHT: int = 6
_BOXPLOT_WIDTH: float = 0.6
_BAR_WIDTH: float = 0.6
_PADDING: float = 0.3
_Y_LIMIT_PAD: float = 0.1
_X_TICK_ROTATION: float = 45


def plot_results() -> None:
    """Reads experiment results from the RESULTS_FILE and generates comparative performance plots in the FIGURES_DIR directory."""
    if not os.path.exists(RESULTS_FILE):
        return
    
    df = pd.read_csv(RESULTS_FILE)
    os.makedirs(FIGURES_DIR, exist_ok=True)
    
    metrics = [str(m) for m in df['metric'].unique()]
    
    for metric in metrics:
        metric_data = df[df['metric'] == metric]
        
        # Bar chart: Mean metric by method
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        method_means = metric_data.groupby('method')['value'].mean()
        if 'std_dev' in metric_data.columns:
            method_stds = metric_data.groupby('method')['std_dev'].mean()
        else:
            method_stds = pd.Series(0, index=method_means.index)
        
        x = np.arange(len(method_means))
        ax.bar(x, method_means.values, width=_BAR_WIDTH, yerr=method_stds.values, capsize=_PADDING)
        ax.set_xticks(x)
        ax.set_xticklabels(method_means.index)
        ax.set_title(f'Mean {metric} by Method')
        ax.set_ylabel(metric)
        plt.xticks(rotation=_X_TICK_ROTATION, ha='right')
        plt.tight_layout()
        
        safe_metric_name = metric.replace(' ', '_').replace('/', '_')
        filepath = os.path.join(FIGURES_DIR, f'mean_{safe_metric_name}_by_method.png')
        plt.savefig(filepath, dpi=DPI)
        plt.close(fig)

        # Boxplot: Distribution of metric by method
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        box_df = metric_data[['method', 'value']].dropna()
        if not box_df.empty:
            sns.boxplot(data=box_df, x='method', y='value', ax=ax, width=_BOXPLOT_WIDTH)
            ax.set_title(f'Distribution of {metric} by Method')
            ax.set_ylabel(metric)
            plt.xticks(rotation=_X_TICK_ROTATION, ha='right')
            plt.tight_layout()
            
            filepath = os.path.join(FIGURES_DIR, f'boxplot_{safe_metric_name}_by_method.png')
            plt.savefig(filepath, dpi=DPI)
        plt.close(fig)
