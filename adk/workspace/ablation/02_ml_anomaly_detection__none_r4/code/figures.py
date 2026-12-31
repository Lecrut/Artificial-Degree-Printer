"""Read results.csv and produce comparison figures of detector performance across anomaly subset sizes saved into figures/."""
import os
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from parameters import ANOMALY_SUBSET_LABELS, ANOMALY_SUBSET_LEVELS, LABELS
RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
FIG_WIDTH: float = 10.0
FIG_HEIGHT: float = 6.0
DPI: int = 150

def create_plots() -> None:
    """Read results.csv, produce grouped bar charts per metric across anomaly-subset sizes."""
    if not os.path.exists(RESULTS_FILE):
        raise FileNotFoundError(f'Results file not found: {RESULTS_FILE}')
    df = pd.read_csv(RESULTS_FILE)
    if df.empty:
        raise FileNotFoundError(f'Results file contains no data: {RESULTS_FILE}')
    os.makedirs(FIGURES_DIR, exist_ok=True)
    methods = ['random_subspace', 'zscore']
    metrics = ['AUROC', 'AUPRC', 'F1']
    colored = df[df['setting'].notna() & (df['setting'] != '')].copy()
    for metric in metrics:
        metric_df = colored[colored['metric'] == metric]
        if metric_df.empty:
            continue
        metric_df = metric_df.copy()
        extracted = metric_df['setting'].str.extract('anomaly_subset_size=(\\d+)')[0]
        valid_extract = extracted.notna()
        metric_df = metric_df[valid_extract].copy()
        extracted = extracted[valid_extract]
        if metric_df.empty:
            continue
        metric_df['subset_size'] = extracted.astype(int)
        has_valid = metric_df['value'].notna()
        if not has_valid.any() or metric_df.loc[has_valid, 'value'].abs().sum() == 0:
            continue
        x_positions = np.arange(len(ANOMALY_SUBSET_LEVELS))
        bar_width = 0.35
        has_plotted_data = False
        fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
        for i, method in enumerate(methods):
            method_df = metric_df[metric_df['method'] == method]
            means = []
            stds = []
            for level in ANOMALY_SUBSET_LEVELS:
                level_data = method_df[method_df['subset_size'] == level]
                if level_data.empty:
                    means.append(0.0)
                    stds.append(0.0)
                else:
                    means.append(level_data['value'].mean())
                    std = level_data['value'].std() if len(level_data) > 1 and 'value' in level_data.columns else 0.0
                    stds.append(0.0 if np.isnan(std) else std)
            means_arr = np.array(means, dtype=float)
            stds_arr = np.array(stds, dtype=float)
            if np.all(means_arr == 0.0):
                continue
            offset = (i - 0.5) * bar_width
            bars = ax.bar(x_positions + offset, means_arr, bar_width, yerr=stds_arr, label=LABELS.get(method, method.replace('_', ' ')), capsize=3)
            has_plotted_data = True
        if not has_plotted_data:
            plt.close(fig)
            continue
        ax.set_xticks(x_positions)
        ax.set_xticklabels([ANOMALY_SUBSET_LABELS.get(str(lvl), str(lvl)) for lvl in ANOMALY_SUBSET_LEVELS])
        ax.legend()
        plt.tight_layout()
        output_path = os.path.join(FIGURES_DIR, f'{metric.lower()}.png')
        fig.savefig(output_path, dpi=DPI, bbox_inches='tight')
        plt.close(fig)
