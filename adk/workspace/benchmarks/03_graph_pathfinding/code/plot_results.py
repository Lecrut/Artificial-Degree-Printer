"""Module to read experimental results from a CSV file and generate comparative visualizations for the IEEE paper."""

import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns

# --- Configuration Constants (No Magic Numbers) ---
FIGURES_DIR: str = 'figures'
RESULTS_PATH: str = 'results.csv'
DEFAULT_PLOT_WIDTH_IN: float = 8.0
DEFAULT_PLOT_HEIGHT_IN: float = 6.0
SAVE_FIGURE_DPI: int = 150
PLOT_LINE_WIDTH: int = 2
PLOT_MARKERSIZE: int = 8
PLOT_XTICK_STEP: int = 5

# Method-specific styles
METHOD_COLORS: dict[str, str] = {
    'dijkstra': '#1f77b4',
    'weighted_a_star': '#ff7f0e'
}
METHOD_LINE_STYLES: dict[str, str] = {
    'dijkstra': '-',
    'weighted_a_star': '--'
}


def plot_results() -> None:
    """Reads results.csv from the workspace root, generates comparison figures for Dijkstra vs Weighted A* performance (nodes expanded and path cost), and saves them to the figures/ directory. Ensures figures are saved in a non-interactive backend environment."""
    # Ensure output directory exists
    os.makedirs(FIGURES_DIR, exist_ok=True)

    # Read results
    try:
        df: pd.DataFrame = pd.read_csv(RESULTS_PATH)
    except FileNotFoundError:
        return

    if df.empty:
        return

    # Ensure numeric columns are numeric
    numeric_cols: list[str] = ['grid_size', 'obstacle_density', 'value']
    for col in numeric_cols:
        if col in df.columns:
            df[col] = pd.to_numeric(df[col], errors='coerce')

    # Remove rows with missing critical data. Check column existence to avoid KeyError.
    available_critical_cols: list[str] = [c for c in ['method', 'metric'] if c in df.columns]
    if available_critical_cols:
        df.dropna(subset=available_critical_cols, inplace=True)

    # Convert grid_size and obstacle_density to object (string) before grouping
    # This prevents TypeError with dropna=False when NaN values are present in the groupby keys.
    # Seaborn's lineplot handles string categories correctly.
    if 'grid_size' in df.columns:
        df['grid_size'] = df['grid_size'].astype(object)
    if 'obstacle_density' in df.columns:
        df['obstacle_density'] = df['obstacle_density'].astype(object)

    if df.empty:
        return

    # Group data by method, grid_size, obstacle_density for aggregation
    agg_df: pd.DataFrame = df.groupby(
        ['method', 'metric', 'grid_size', 'obstacle_density'], 
        dropna=False
    )['value'].mean().reset_index()

    # Define the metrics to plot and their corresponding display titles/units
    METRICS_CONFIG: dict[str, str] = {
        'avg_nodes_expanded': 'Avg Nodes Expanded',
        'avg_path_cost': 'Avg Path Cost',
        'optimality_gap': 'Avg Optimality Gap'
    }

    for metric_key, title_suffix in METRICS_CONFIG.items():
        if metric_key not in agg_df['metric'].unique():
            continue

        # Filter data for this specific metric
        metric_data: pd.DataFrame = agg_df[agg_df['metric'] == metric_key].copy()

        if metric_data.empty:
            continue

        fig, ax = plt.subplots(
            figsize=(DEFAULT_PLOT_WIDTH_IN, DEFAULT_PLOT_HEIGHT_IN)
        )

        # Use seaborn lineplot
        sns.lineplot(
            data=metric_data,
            x='grid_size',
            y='value',
            hue='obstacle_density',
            style='method',
            markers=True,
            linewidth=PLOT_LINE_WIDTH,
            markersize=PLOT_MARKERSIZE,
            ax=ax
        )

        ax.set_title(f'{title_suffix} vs Grid Size')
        ax.set_xlabel('Grid Size')
        
        if metric_key == 'avg_nodes_expanded':
            ax.set_ylabel('Average Nodes Expanded')
        elif metric_key == 'avg_path_cost':
            ax.set_ylabel('Average Path Cost')
        else:
            ax.set_ylabel('Average Optimality Gap')

        # Set x-axis ticks to be integers within a reasonable range
        grid_sizes: list[int] = sorted(metric_data['grid_size'].unique().astype(int).tolist())
        if grid_sizes:
            start_tick: int = grid_sizes[0]
            end_tick: int = grid_sizes[-1]
            ax.set_xticks(range(start_tick, end_tick + 1, PLOT_XTICK_STEP))

        plt.tight_layout()

        # Save figure
        safe_title: str = title_suffix.replace(' ', '_').lower()
        file_name: str = f'fig_{safe_title}.png'
        fig.savefig(os.path.join(FIGURES_DIR, file_name), dpi=SAVE_FIGURE_DPI)
        plt.close(fig)