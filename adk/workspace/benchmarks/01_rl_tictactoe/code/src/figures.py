"""Generates visualizations of the Q-Learning Tic-Tac-Toe experiment results."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
FIGURE_WIDTH: float = 6.0
FIGURE_HEIGHT: float = 4.0
BAR_WIDTH: float = 0.5
BAR_LABEL_PADDING: int = 3
Y_AXIS_MAX: float = 1.05
DPI: int = 150

def generate_figures() -> None:
    """Loads experimental results from 'results.csv' and saves visualization plots to the 'figures/' directory. Expects the CSV to contain columns 'method', 'metric', and 'value'. Plots include bar charts comparing 'win_rate' and 'draw_rate' between 'q_learning' and 'random_agent' methods. Handles missing files by returning early. Handles empty DataFrames by creating empty plots. Ensures the 'figures' directory exists."""
    if not os.path.exists(RESULTS_FILE):
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = pd.read_csv(RESULTS_FILE)
    metric_configs: list[tuple[str, str, str]] = [('win_rate', 'Wygrane (Win Rate)', 'wygrane_porownanie.png'), ('draw_rate', 'Remisy (Draw Rate)', 'remisy_porownanie.png')]
    for metric, title, filename in metric_configs:
        fig, ax = plt.subplots(figsize=(FIGURE_WIDTH, FIGURE_HEIGHT))
        subset = df[df['metric'] == metric]
        if subset.empty:
            ax.set_title(title)
            ax.set_xlabel('Metoda')
            ax.set_ylabel('Wartość')
        else:
            labels = subset['method'].tolist()
            values = subset['value'].tolist()
            bars = ax.bar(labels, values, color=['#2c7bb6', '#d7191c'], width=BAR_WIDTH)
            ax.bar_label(bars, fmt='%.2f', padding=BAR_LABEL_PADDING)
            ax.set_ylim(0, Y_AXIS_MAX)
            ax.set_title(title)
            ax.set_xlabel('Metoda')
            ax.set_ylabel('Wartość')
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR, filename), dpi=DPI)
        plt.close(fig)
