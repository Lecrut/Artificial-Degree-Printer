"""Generates comparative visualizations of search efficiency and path quality from experimental results."""
import os
import matplotlib
import matplotlib.pyplot as plt
import pandas as pd
RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
FIG_WIDTH: float = 8.0
FIG_HEIGHT: float = 6.0

def generate_plots() -> None:
    """Reads the experimental results from 'results.csv' in the current working directory and generates comparative visualizations saved to the 'figures/' directory. The function creates and saves two figures: 'expansions_comparison.png' (comparing node expansion counts across methods and settings) and 'suboptimality_comparison.png' (comparing path suboptimality ratios across methods and settings). It raises FileNotFoundError if 'results.csv' does not exist. The function ensures the 'figures/' directory is created if it does not already exist, and overwrites any existing figures with the same name."""
    if not os.path.exists(RESULTS_FILE):
        raise FileNotFoundError(f'Results file not found: {RESULTS_FILE}')
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = pd.read_csv(RESULTS_FILE)
    if 'metric' not in df.columns or 'method' not in df.columns:
        return
    df_exp = df[df['metric'] == 'expansions'].copy()
    if not df_exp.empty:
        fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
        if 'setting' in df_exp.columns:
            grouped = df_exp.groupby(['method', 'setting'])['value'].mean().reset_index()
            settings = sorted(grouped['setting'].unique())
            methods = grouped['method'].unique()
            x = range(len(settings))
            width = 0.8 / len(methods)
            for i, method in enumerate(sorted(methods)):
                data = grouped[grouped['method'] == method].set_index('setting')['value'].reindex(settings).fillna(0)
                offset = (i - len(methods) / 2) * width + width / 2
                ax.bar([x + offset for x in x], data, width, label=method)
            ax.set_xticks(x)
            ax.set_xticklabels([str(s) if s else 'Overall' for s in settings])
        else:
            grouped = df_exp.groupby('method')['value'].mean().reset_index()
            x = range(len(grouped['method']))
            ax.bar([x for x in x], grouped['value'], tick_label=grouped['method'])
        ax.set_title('Node Expansion Comparison')
        ax.set_xlabel('Setting / Method')
        ax.set_ylabel('Mean Expansions')
        ax.legend()
        plt.tight_layout()
        fig_path = os.path.join(FIGURES_DIR, 'expansions_comparison.png')
        plt.savefig(fig_path)
        plt.close(fig)
    df_sub = df[df['metric'] == 'suboptimality_ratio'].copy()
    if not df_sub.empty:
        fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
        if 'setting' in df_sub.columns:
            grouped = df_sub.groupby(['method', 'setting'])['value'].mean().reset_index()
            settings = sorted(grouped['setting'].unique())
            methods = grouped['method'].unique()
            x = range(len(settings))
            width = 0.8 / len(methods)
            for i, method in enumerate(sorted(methods)):
                data = grouped[grouped['method'] == method].set_index('setting')['value'].reindex(settings).fillna(0)
                offset = (i - len(methods) / 2) * width + width / 2
                ax.bar([x + offset for x in x], data, width, label=method)
            ax.set_xticks(x)
            ax.set_xticklabels([str(s) if s else 'Overall' for s in settings])
        else:
            grouped = df_sub.groupby('method')['value'].mean().reset_index()
            x = range(len(grouped['method']))
            ax.bar([x for x in x], grouped['value'], tick_label=grouped['method'])
        ax.set_title('Path Suboptimality Ratio Comparison')
        ax.set_xlabel('Setting / Method')
        ax.set_ylabel('Mean Suboptimality Ratio')
        ax.legend()
        plt.tight_layout()
        fig_path = os.path.join(FIGURES_DIR, 'suboptimality_comparison.png')
        plt.savefig(fig_path)
        plt.close(fig)
