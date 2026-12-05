"""Generates publication-ready matplotlib figures from the experimental results CSV file."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
_DPI: int = 300
_FIG_SIZE_NODES: tuple[float, float] = (8.0, 5.0)
_FIG_SIZE_RATIO: tuple[float, float] = (8.0, 5.0)
_FONT_SIZE_LABELS: int = 12
_FONT_SIZE_TITLE: int = 14
_FONT_SIZE_BAR_LABEL: int = 10
_COLOR_DIJKSTRA: str = '#2E4A7A'
_COLOR_ASTAR: str = '#C23B3B'
_HATCH_PATTERN: str = '//'
_ALPHA_BOX: float = 0.7
_ALPHA_GRID: float = 0.7
_ALPHA_BAR: float = 0.8
_BAR_WIDTH: float = 0.6
_LABEL_PADDING: int = 3

def generate_figures() -> None:
    """Reads results.csv, aggregates the experimental data, and writes two PNG figures into the figures/ directory.
    
    Creates 'expanded_nodes.png' (a box plot of expanded_nodes for dijkstra and weighted_astar) 
    and 'sub_optimality_ratio.png' (a bar chart of the mean sub_optimality_ratio for weighted_astar 
    across different weights).
    """
    if not os.path.exists(RESULTS_FILE):
        return
    try:
        df = pd.read_csv(RESULTS_FILE)
    except (pd.errors.EmptyDataError, pd.errors.ParserError, FileNotFoundError):
        return
    if df.empty:
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    _plot_expanded_nodes(df)
    _plot_sub_optimality_ratio(df)

def _plot_expanded_nodes(df: pd.DataFrame) -> None:
    """Creates a box plot comparing expanded_nodes for Dijkstra and Weighted A*."""
    nodes_df = df[df['metric'] == 'expanded_nodes'].copy()
    if nodes_df.empty:
        return
    if 'setting' in nodes_df.columns:
        nodes_df = nodes_df[nodes_df['setting'].isna() | (nodes_df['setting'] == '')]
    if nodes_df.empty:
        return
    dijkstra_data = nodes_df[nodes_df['method'] == 'dijkstra']['value'].dropna().tolist()
    astar_data = nodes_df[nodes_df['method'] == 'weighted_astar']['value'].dropna().tolist()
    if not dijkstra_data and (not astar_data):
        return
    fig, ax = plt.subplots(figsize=_FIG_SIZE_NODES)
    data = []
    labels = []
    colors = []
    if dijkstra_data:
        data.append(dijkstra_data)
        labels.append('Dijkstra')
        colors.append(_COLOR_DIJKSTRA)
    if astar_data:
        data.append(astar_data)
        labels.append('Weighted A*')
        colors.append(_COLOR_ASTAR)
    if data:
        bp = ax.boxplot(data, patch_artist=True)
        ax.set_xticklabels(labels)
        for patch, color in zip(bp['boxes'], colors):
            patch.set_facecolor(color)
            patch.set_alpha(_ALPHA_BOX)
            if color == _COLOR_ASTAR:
                patch.set_hatch(_HATCH_PATTERN)
    ax.set_ylabel('Expanded Nodes', fontsize=_FONT_SIZE_LABELS)
    ax.set_title('Node Expansion Comparison: Dijkstra vs. Weighted A*', fontsize=_FONT_SIZE_TITLE)
    ax.grid(axis='y', linestyle='--', alpha=_ALPHA_GRID)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'expanded_nodes.png'), dpi=_DPI)
    plt.close(fig)

def _plot_sub_optimality_ratio(df: pd.DataFrame) -> None:
    """Creates a bar chart of mean sub_optimality_ratio for Weighted A* across weights."""
    ratio_df = df[(df['metric'] == 'sub_optimality_ratio') & (df['method'] == 'weighted_astar')].copy()
    if ratio_df.empty:
        return
    if 'setting' in ratio_df.columns:
        ratio_df = ratio_df[ratio_df['setting'].notna() & (ratio_df['setting'] != '')]
    if ratio_df.empty:
        return
    weight_groups = {}
    for _, row in ratio_df.iterrows():
        setting = row['setting']
        weight = None
        if setting:
            parts = setting.split(';')
            for part in parts:
                if '=' in part:
                    key, val = part.split('=', 1)
                    if key.strip() == 'weight':
                        try:
                            weight = float(val)
                            break
                        except ValueError:
                            continue
        if weight is not None:
            if weight not in weight_groups:
                weight_groups[weight] = []
            weight_groups[weight].append(row['value'])
    if not weight_groups:
        return
    weights = sorted(weight_groups.keys())
    means = [sum(weight_groups[w]) / len(weight_groups[w]) for w in weights]
    fig, ax = plt.subplots(figsize=_FIG_SIZE_RATIO)
    bars = ax.bar(weights, means, color=_COLOR_ASTAR, alpha=_ALPHA_BAR, width=_BAR_WIDTH)
    ax.bar_label(bars, fmt='%.3f', padding=_LABEL_PADDING, fontsize=_FONT_SIZE_BAR_LABEL)
    ax.set_xlabel('Weight (w)', fontsize=_FONT_SIZE_LABELS)
    ax.set_ylabel('Mean Sub-Optimality Ratio', fontsize=_FONT_SIZE_LABELS)
    ax.set_title('Path Sub-Optimality of Weighted A* vs. Weight', fontsize=_FONT_SIZE_TITLE)
    ax.grid(axis='y', linestyle='--', alpha=_ALPHA_GRID)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'sub_optimality_ratio.png'), dpi=_DPI)
    plt.close(fig)
