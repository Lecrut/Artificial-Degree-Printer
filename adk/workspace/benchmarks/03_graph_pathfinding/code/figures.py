"""Reads results.csv and generates publication-quality figures illustrating the trade-off between node expansions and suboptimality ratio across epsilon weight values for weighted A* compared to Dijkstra baseline."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import os
import pandas as pd
from config import RESULTS_FILE, SUCCESS_THRESHOLD

_FIG_WIDTH: float = 6.0
_FIG_HEIGHT: float = 4.0
_DPI: int = 300
_OUTPUT_DIR: str = 'figures'


def generate_figures() -> None:
    """Read results.csv from workspace root and write publication-quality PNG figures into figures/ directory.

    Returns silently if results.csv is missing or empty.
    """
    if not os.path.exists(RESULTS_FILE):
        return
    try:
        df = pd.read_csv(RESULTS_FILE)
    except pd.errors.EmptyDataError:
        return
    if df.empty:
        return
    os.makedirs(_OUTPUT_DIR, exist_ok=True)
    plt.rcParams.update({
        'font.size': 10,
        'font.family': 'serif',
        'axes.labelsize': 11,
        'axes.titlesize': 12,
        'legend.fontsize': 9,
        'xtick.labelsize': 9,
        'ytick.labelsize': 9,
        'axes.linewidth': 0.8,
        'lines.linewidth': 1.5,
    })
    _generate_node_expansions_figure(df)
    _generate_suboptimality_figure(df)
    _generate_tradeoff_figure(df)
    plt.close('all')


def _parse_epsilon(setting: object) -> float:
    """Extract epsilon value from a setting string like 'size=32;epsilon=1.5'."""
    if pd.isna(setting):
        return 1.0
    for part in str(setting).split(';'):
        if 'epsilon=' in part:
            try:
                return float(part.split('=')[1])
            except (ValueError, IndexError):
                pass
    return 1.0


def _parse_size(setting: object) -> str:
    """Extract grid size from a setting string like 'size=32;epsilon=1.5'."""
    if pd.isna(setting):
        return 'aggregate'
    for part in str(setting).split(';'):
        if 'size=' in part:
            return part.split('=')[1]
    return 'other'


def _generate_node_expansions_figure(df: pd.DataFrame) -> None:
    """Generate figure showing node expansions as function of epsilon."""
    node_df = df[df['metric'] == 'node_expansions'].copy()
    if node_df.empty:
        return
    weighted_df = node_df[~node_df['method'].str.startswith('dijkstra')]
    if weighted_df.empty or 'setting' not in weighted_df.columns:
        return

    weighted_df['epsilon'] = weighted_df['setting'].apply(_parse_epsilon)
    weighted_df['grid_size'] = weighted_df['setting'].apply(_parse_size)
    grid_sizes = sorted(weighted_df['grid_size'].unique())
    n_sizes = len(grid_sizes)
    if n_sizes == 0:
        return
    fig, axes = plt.subplots(1, min(n_sizes, 3), figsize=(_FIG_WIDTH, _FIG_HEIGHT), sharey=False)
    if n_sizes == 1:
        axes = [axes]
    for idx, (ax, grid_size) in enumerate(zip(axes, grid_sizes[:3])):
        size_df = weighted_df[weighted_df['grid_size'] == grid_size]
        eps_groups = size_df.groupby('epsilon')['value']
        epsilons = sorted(size_df['epsilon'].unique())
        medians = [eps_groups.get_group(e).median() for e in epsilons]
        q1 = [eps_groups.get_group(e).quantile(0.25) for e in epsilons]
        q3 = [eps_groups.get_group(e).quantile(0.75) for e in epsilons]
        ax.plot(epsilons, medians, 'o-', label=f'Grid {grid_size}', color='steelblue')
        ax.fill_between(epsilons, q1, q3, alpha=0.3, color='steelblue')
        ax.set_xlabel('Epsilon weight')
        ax.set_ylabel('Node expansions')
        ax.set_title(f'Grid size {grid_size}')
        ax.grid(True, alpha=0.3)
        ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(_OUTPUT_DIR, 'node_expansions_vs_epsilon.png'), dpi=_DPI, bbox_inches='tight')
    plt.close(fig)


def _generate_suboptimality_figure(df: pd.DataFrame) -> None:
    """Generate figure showing suboptimality ratio as function of epsilon."""
    subopt_df = df[df['metric'] == 'suboptimality_ratio'].copy()
    if subopt_df.empty or 'setting' not in subopt_df.columns:
        return
    weighted_df = subopt_df[~subopt_df['method'].str.startswith('dijkstra')]
    if weighted_df.empty:
        return

    weighted_df['epsilon'] = weighted_df['setting'].apply(_parse_epsilon)
    weighted_df['grid_size'] = weighted_df['setting'].apply(_parse_size)
    grid_sizes = sorted(weighted_df['grid_size'].unique())
    n_sizes = len(grid_sizes)
    if n_sizes == 0:
        return
    fig, axes = plt.subplots(1, min(n_sizes, 3), figsize=(_FIG_WIDTH, _FIG_HEIGHT), sharey=True)
    if n_sizes == 1:
        axes = [axes]
    for ax, grid_size in zip(axes, grid_sizes[:3]):
        size_df = weighted_df[weighted_df['grid_size'] == grid_size]
        eps_groups = size_df.groupby('epsilon')['value']
        epsilons = sorted(size_df['epsilon'].unique())
        medians = [eps_groups.get_group(e).median() for e in epsilons]
        q1 = [eps_groups.get_group(e).quantile(0.25) for e in epsilons]
        q3 = [eps_groups.get_group(e).quantile(0.75) for e in epsilons]
        ax.plot(epsilons, medians, 'o-', label=f'Grid {grid_size}', color='darkorange')
        ax.fill_between(epsilons, q1, q3, alpha=0.3, color='darkorange')
        ax.axhline(y=SUCCESS_THRESHOLD, color='red', linestyle='--', linewidth=1.2, label='Success threshold')
        ax.set_xlabel('Epsilon weight')
        ax.set_ylabel('Suboptimality ratio')
        ax.set_title(f'Grid size {grid_size}')
        ax.grid(True, alpha=0.3)
        ax.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(_OUTPUT_DIR, 'suboptimality_vs_epsilon.png'), dpi=_DPI, bbox_inches='tight')
    plt.close(fig)


def _generate_tradeoff_figure(df: pd.DataFrame) -> None:
    """Generate trade-off figure plotting node reduction vs suboptimality.

    For each epsilon, computes mean node reduction (relative to Dijkstra) and mean
    suboptimality across grid sizes, then plots reduction on x-axis vs suboptimality
    on y-axis to reveal the knee point where suboptimality increases sharply.
    """
    node_df = df[df['metric'] == 'node_expansions'].copy()
    subopt_df = df[df['metric'] == 'suboptimality_ratio'].copy()
    if node_df.empty or subopt_df.empty:
        return
    dijkstra_node = node_df[node_df['method'].str.startswith('dijkstra')].copy()
    if dijkstra_node.empty:
        return

    for frame in (node_df, subopt_df, dijkstra_node):
        if 'setting' in frame.columns:
            frame['epsilon'] = frame['setting'].apply(_parse_epsilon)
            frame['grid_size'] = frame['setting'].apply(_parse_size)
        else:
            frame['epsilon'] = 1.0
            frame['grid_size'] = 'aggregate'

    weighted_node = node_df[~node_df['method'].str.startswith('dijkstra')].copy()
    weighted_subopt = subopt_df[~subopt_df['method'].str.startswith('dijkstra')].copy()
    if weighted_node.empty:
        return

    dijkstra_baseline = dijkstra_node.groupby(['grid_size', 'epsilon'])['value'].mean()
    reductions: list[float] = []
    for _, row in weighted_node.iterrows():
        key = (row['grid_size'], row['epsilon'])
        if key in dijkstra_baseline.index:
            baseline_val = dijkstra_baseline[key]
        else:
            matching = dijkstra_node[dijkstra_node['grid_size'] == row['grid_size']]
            baseline_val = matching['value'].mean() if not matching.empty else np.nan
        if pd.notna(baseline_val) and baseline_val > 0:
            reductions.append((baseline_val - row['value']) / baseline_val)
        else:
            reductions.append(np.nan)
    weighted_node['reduction'] = reductions

    node_per_size = weighted_node.groupby(['epsilon', 'grid_size'])['reduction'].mean().reset_index()
    node_eps_agg = node_per_size.groupby('epsilon')['reduction'].mean().reset_index()

    if not weighted_subopt.empty:
        subopt_per_size = weighted_subopt.groupby(['epsilon', 'grid_size'])['value'].mean().reset_index()
        subopt_eps_agg = subopt_per_size.groupby('epsilon')['value'].mean().reset_index()
    else:
        subopt_eps_agg = pd.DataFrame(columns=['epsilon', 'value'])

    tradeoff_data = pd.merge(node_eps_agg, subopt_eps_agg, on='epsilon', how='inner')
    if tradeoff_data.empty:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    tradeoff_sorted = tradeoff_data.sort_values('reduction')
    ax.plot(tradeoff_sorted['reduction'], tradeoff_sorted['value'], 'o-', color='steelblue', linewidth=2, markersize=8, label='Epsilon trade-off')
    for _, row in tradeoff_sorted.iterrows():
        ax.annotate(f"ε={row['epsilon']:.1f}", xy=(row['reduction'], row['value']), xytext=(5, 5), textcoords='offset points', fontsize=8, alpha=0.7)
    ax.axhline(y=SUCCESS_THRESHOLD, color='red', linestyle='--', linewidth=1.2, label=f'Success threshold ({SUCCESS_THRESHOLD})')
    ax.set_xlabel('Node reduction ratio (vs. Dijkstra)', fontsize=11)
    ax.set_ylabel('Suboptimality ratio', fontsize=11)
    ax.set_title('Trade-off: Node Reduction vs. Suboptimality', fontsize=12)
    ax.grid(True, alpha=0.3)
    ax.legend(loc='best')
    plt.tight_layout()
    plt.savefig(os.path.join(_OUTPUT_DIR, 'tradeoff_analysis.png'), dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
