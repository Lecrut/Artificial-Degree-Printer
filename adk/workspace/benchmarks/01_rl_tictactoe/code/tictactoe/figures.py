"""Generates publication-ready plots from results.csv and saves them to the figures directory."""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

RESULTS_FILENAME: str = "results.csv"
FIGURES_DIR: str = "figures"
FIGURE_FORMAT: str = "png"
DPI: int = 300
FIG_WIDTH: float = 8.0
FIG_HEIGHT: float = 5.0
TICK_FONT_SIZE: int = 12
LABEL_FONT_SIZE: int = 14
TITLE_FONT_SIZE: int = 16
GRID_ALPHA: float = 0.3
STANDARD_ERROR: bool = True
BAR_LINETHICKNESS: float = 0.5
PATCH_LINETHICKNESS: float = 0.5
TITLE_PAD: float = 15.0
X_TILT: int = 45


def generate_figures() -> None:
    """Reads results.csv from the current directory and generates plots for each metric. Saves the figures to the figures/ directory as PNG files named by the metric. Uses seaborn for styling and matplotlib for rendering. Raises an error if results.csv is missing or invalid."""
    if not os.path.exists(RESULTS_FILENAME):
        raise FileNotFoundError(f"{RESULTS_FILENAME} not found in the current directory.")

    df = pd.read_csv(RESULTS_FILENAME)
    if df.empty or not {'method', 'metric', 'value'}.issubset(df.columns):
        raise ValueError(f"Invalid results file. Must contain non-empty columns: {', '.join(sorted({'method', 'metric', 'value'}))}")

    os.makedirs(FIGURES_DIR, exist_ok=True)
    
    # Set seaborn style for publication-quality aesthetics
    sns.set_theme(style="whitegrid", context="paper")
    
    metrics = df['metric'].unique().tolist()
    
    for metric in metrics:
        # Filter for the specific metric and exclude aggregate rows if 'setting' exists and is empty
        metric_df = df[df['metric'] == metric]
        if 'setting' in metric_df.columns:
            metric_df = metric_df[metric_df['setting'].notna() & (metric_df['setting'] != '')]
        
        if metric_df.empty:
            continue

        # Prepare plot data with error bars if standard deviation is available
        plot_data = metric_df.groupby('method')['value'].agg(['mean', 'std', 'count'])
        plot_data.columns = ['mean', 'std', 'count']
        
        # Filter out methods with no standard deviation (single run) for cleaner visualization logic if needed,
        # but plot all data points available.
        
        plt.figure(figsize=(FIG_WIDTH, FIG_HEIGHT))
        
        bar_plot = sns.barplot(
            data=plot_data.reset_index(),
            x='method',
            y='mean',
            ci=None,
            errorbar=('sd', 1),
            palette='muted',
            edgecolor='black',
            linewidth=BAR_LINETHICKNESS
        )
        
        # Customize plot appearance
        for p in bar_plot.patches:
            p.set_edgecolor('black')
            p.set_linewidth(PATCH_LINETHICKNESS)
            
        plt.xlabel('Method', fontsize=LABEL_FONT_SIZE)
        plt.ylabel(metric.replace('_', ' ').title(), fontsize=LABEL_FONT_SIZE)
        plt.title(f'Performance Comparison: {metric.replace("_", " ").title()}', fontsize=TITLE_FONT_SIZE, pad=TITLE_PAD)
        
        plt.xticks(rotation=X_TILT, ha='right', fontsize=TICK_FONT_SIZE)
        plt.yticks(fontsize=TICK_FONT_SIZE)
        
        # Add grid lines to y-axis only, keeping it clean
        plt.grid(axis='y', alpha=GRID_ALPHA, linestyle='--')
        
        plt.tight_layout()
        
        fig_path = os.path.join(FIGURES_DIR, f"{metric}.{FIGURE_FORMAT}")
        plt.savefig(fig_path, dpi=DPI, bbox_inches='tight')
        plt.close()
