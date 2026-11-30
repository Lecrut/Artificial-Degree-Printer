"""Module for generating the research figures from the experiment results file."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import os

RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
METRICS: list = ['precision', 'f1_score', 'sensitivity', 'specificity', 'auc_roc']

FIG_WIDTH: int = 8
FIG_HEIGHT: int = 6
BAR_CAPSIZE: int = 5
X_LABEL_ROTATION: int = 45


def create_figures() -> None:
    """Reads the experiment results from the file indicated by RESULTS_FILE and generates figures comparing the performance of the methods. It creates a bar chart for each metric in METRICS, showing the mean value and the standard deviation for each method, and saves the figures as PNG files in the directory indicated by FIGURES_DIR. If the results file does not exist, it returns without generating any figures."""
    if not os.path.exists(RESULTS_FILE):
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = pd.read_csv(RESULTS_FILE)
    for metric in METRICS:
        metric_data = df[df['metric'] == metric]
        if metric_data.empty:
            continue
        plt.figure(figsize=(FIG_WIDTH, FIG_HEIGHT))
        methods = metric_data['method'].tolist()
        values = metric_data['value'].tolist()
        std_devs = metric_data['std_dev'].tolist()
        plt.bar(range(len(methods)), values, yerr=std_devs, capsize=BAR_CAPSIZE)
        plt.xticks(range(len(methods)), methods, rotation=X_LABEL_ROTATION, ha='right')
        plt.ylabel(metric)
        plt.title(f'Mean {metric} per method')
        plt.tight_layout()
        fig_path = os.path.join(FIGURES_DIR, f'{metric}.png')
        plt.savefig(fig_path)
        plt.close()
