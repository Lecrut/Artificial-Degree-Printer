"""Module for generating publication-quality figures from the experiment results CSV file."""
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import os
from typing import List, Optional
RESULTS_FILE_NAME: str = 'results.csv'
FIGURES_DIR_NAME: str = 'figures'
DPI: int = 300
FIG_WIDTH: float = 8.0
FIG_HEIGHT: float = 6.0

def generate_plots() -> None:
    """Reads the experiment results from 'results.csv' in the current working directory and generates matplotlib figures saved in the 'figures/' directory. It generates a convergence plot (average_reward over episodes if data allows, or a summary metric comparison), and a bar chart comparing the win_rate of 'q_learning' vs 'random_policy'. If 'results.csv' does not exist or is empty, it creates the 'figures/' directory and writes no files. This function is the entrypoint for plot generation and takes no arguments."""
    os.makedirs(FIGURES_DIR_NAME, exist_ok=True)
    results_path = os.path.join(os.getcwd(), RESULTS_FILE_NAME)
    if not os.path.exists(results_path):
        return
    try:
        df = pd.read_csv(results_path)
    except pd.errors.EmptyDataError:
        return
    if df.empty:
        return
    required_cols = ['method', 'metric', 'value']
    if not all((col in df.columns for col in required_cols)):
        return
    df = df.dropna(subset=required_cols)
    if df.empty:
        return
    df['value'] = pd.to_numeric(df['value'], errors='coerce')
    df = df.dropna(subset=['value'])
    if df.empty:
        return
    win_data = df[df['metric'] == 'win_rate']
    if not win_data.empty:
        win_data = win_data[win_data['method'].isin(['q_learning', 'random_policy'])]
        if not win_data.empty:
            fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
            methods = win_data['method'].unique().tolist()
            values = win_data.groupby('method')['value'].mean().values
            bars = ax.bar(methods, values, color=['#2E8B57', '#DC143C'])
            ax.set_ylabel('Win Rate')
            ax.set_title('Comparison of Win Rates: Q-Learning vs Random Policy')
            ax.set_ylim(0, 1.0)
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + bar.get_width() / 2.0, height, f'{height:.2f}', ha='center', va='bottom')
            fig.tight_layout()
            fig.savefig(os.path.join(FIGURES_DIR_NAME, 'win_rate_comparison.png'), dpi=DPI)
            plt.close(fig)
    reward_data = df[df['metric'] == 'average_reward']
    if not reward_data.empty:
        fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
        methods = reward_data['method'].unique().tolist()
        values = reward_data.groupby('method')['value'].mean().values
        bars = ax.bar(methods, values, color=['#4169E1', '#A9A9A9'])
        ax.set_ylabel('Average Reward')
        ax.set_title('Average Reward per Episode (Summary)')
        for bar in bars:
            height = bar.get_height()
            ax.text(bar.get_x() + bar.get_width() / 2.0, height, f'{height:.2f}', ha='center', va='bottom')
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR_NAME, 'average_reward_summary.png'), dpi=DPI)
        plt.close(fig)
