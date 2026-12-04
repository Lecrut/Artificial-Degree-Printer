"""Generates comparative figures of Q-Learning and Random agent performance based on experimental results."""
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import os
RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'

def generate_figures() -> None:
    """Reads results.csv from the workspace root and generates figures comparing the performance of the Q-Learning agent and the Random agent. The function creates a bar chart displaying the win_rate, loss_rate, and draw_rate for each method, saves it to figures/ (creating the directory if necessary), and does not return any value."""
    if not os.path.exists(RESULTS_FILE):
        return
    df = pd.read_csv(RESULTS_FILE)
    if df.empty or 'method' not in df.columns or 'metric' not in df.columns or ('value' not in df.columns):
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    methods = sorted(df['method'].unique())
    metrics = ['win_rate', 'loss_rate', 'draw_rate']
    metrics = [m for m in metrics if m in df['metric'].values]
    if not metrics or not methods:
        return
    n_methods = len(methods)
    n_metrics = len(metrics)
    fig, axes = plt.subplots(1, n_metrics, figsize=(4.0 * n_metrics, 4.0), sharey=False)
    if n_metrics == 1:
        axes = [axes]
    for i, metric in enumerate(metrics):
        ax = axes[i]
        metric_df = df[df['metric'] == metric]
        values = []
        labels = []
        for method in methods:
            row = metric_df[metric_df['method'] == method]
            if not row.empty:
                values.append(float(row.iloc[0]['value']))
            else:
                values.append(0.0)
            labels.append(method)
        x = range(n_methods)
        bars = ax.bar(x, values, width=0.6, color='#4C72B0')
        for bar, val in zip(bars, values):
            ax.text(bar.get_x() + bar.get_width() / 2, bar.get_height(), f'{val:.4f}', ha='center', va='bottom', fontsize=10)
        ax.set_title(f"{metric.replace('_rate', ' Rate')}", fontsize=12)
        ax.set_xticks(x)
        ax.set_xticklabels(labels, rotation=15, ha='right', fontsize=10)
        ax.set_ylim(0.0, 1.1)
        ax.set_ylabel('Rate')
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'performance_comparison.png'), dpi=150)
    plt.close(fig)
