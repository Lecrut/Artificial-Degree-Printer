"""Generates comparative plots from the experimental results CSV file."""
import os
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
RESULTS_FILE: str = 'results.csv'

def make_plots() -> None:
    """Reads the results from 'results.csv', aggregates the metrics for each method, and generates bar charts comparing the performance of the ensemble and baseline methods (f1_score, precision, recall). Saves the generated figures into the 'figures/' directory. Creates the 'figures/' directory if it does not already exist."""
    os.makedirs('figures', exist_ok=True)
    df = pd.read_csv(RESULTS_FILE)
    methods = sorted(df['method'].unique().tolist())
    if 'setting' in df.columns:
        agg_rows = df[df['setting'].isna() | (df['setting'] == '')]
        if agg_rows.empty:
            agg_df = df.groupby(['method', 'metric'])['value'].mean().reset_index()
        else:
            agg_df = agg_rows.copy()
    else:
        agg_df = df.copy()
    metrics = ['f1_score', 'precision', 'recall']
    fig, ax = plt.subplots(figsize=(8, 5))
    bar_width = 0.8 / len(metrics)
    x = np.arange(len(methods))
    colors = ['#2E86AB', '#A23B72', '#F18F01']
    for i, metric in enumerate(metrics):
        values = []
        stds = []
        for method in methods:
            row = agg_df[(agg_df['method'] == method) & (agg_df['metric'] == metric)]
            if not row.empty:
                val = float(row['value'].iloc[0])
                std_val = float(row['std_dev'].iloc[0]) if 'std_dev' in row.columns and (not pd.isna(row['std_dev'].iloc[0])) else 0.0
            else:
                val = 0.0
                std_val = 0.0
            values.append(val)
            stds.append(std_val)
        positions = x + i * bar_width - (len(metrics) - 1) * bar_width / 2
        ax.bar(positions, values, bar_width, yerr=stds, label=metric, color=colors[i], capsize=3)
    ax.set_xlabel('Method')
    ax.set_ylabel('Score')
    ax.set_title('Anomaly Detection Performance Comparison')
    ax.set_xticks(x)
    ax.set_xticklabels(methods, rotation=15, ha='right')
    ax.set_ylim(0, 1.1)
    ax.legend()
    ax.grid(axis='y', linestyle='--', alpha=0.5)
    plt.tight_layout()
    plt.savefig('figures/metrics_comparison.png', dpi=150)
    plt.close(fig)
    for metric in metrics:
        fig, ax = plt.subplots(figsize=(7, 5))
        values = []
        stds = []
        for method in methods:
            row = agg_df[(agg_df['method'] == method) & (agg_df['metric'] == metric)]
            if not row.empty:
                val = float(row['value'].iloc[0])
                std_val = float(row['std_dev'].iloc[0]) if 'std_dev' in row.columns and (not pd.isna(row['std_dev'].iloc[0])) else 0.0
            else:
                val = 0.0
                std_val = 0.0
            values.append(val)
            stds.append(std_val)
        colors = ['#2E86AB', '#A23B72', '#F18F01', '#3B8686']
        bar_colors = [colors[i % len(colors)] for i in range(len(methods))]
        ax.bar(methods, values, yerr=stds, color=bar_colors, capsize=3)
        ax.set_xlabel('Method')
        ax.set_ylabel(metric.replace('_score', ''))
        ax.set_title(f'{metric} by Method')
        ax.set_ylim(0, 1.1)
        ax.grid(axis='y', linestyle='--', alpha=0.5)
        plt.xticks(rotation=15, ha='right')
        plt.tight_layout()
        plt.savefig(f'figures/{metric}_by_method.png', dpi=150)
        plt.close(fig)
