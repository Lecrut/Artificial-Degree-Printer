"""Reads results.csv from the workspace root and produces comparison figures (expansions, path_cost, suboptimality) written into the figures/ directory."""
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
from pathlib import Path
_FIG_DIR = 'figures'
_DPI = 150
_FIG_SIZE = (8, 5)

def plot_figures() -> None:
    """Reads results.csv from the workspace root and produces comparison figures saved as PNGs inside figures/."""
    results_path = Path('results.csv')
    if not results_path.exists():
        return
    df = pd.read_csv(results_path)
    if df.empty:
        return
    required_cols = {'method', 'metric', 'value'}
    if not required_cols.issubset(df.columns):
        return
    sns.set_theme(style='whitegrid')
    fig_dir = Path(_FIG_DIR)
    fig_dir.mkdir(parents=True, exist_ok=True)
    _plot_expansions_vs_gridsize(df, fig_dir)
    _plot_expansions_vs_density(df, fig_dir)
    _plot_expansions_vs_weight(df, fig_dir)
    _plot_suboptimality_vs_weight(df, fig_dir)
    _plot_path_cost_comparison(df, fig_dir)

def _safe_extract_setting(df: pd.DataFrame, key: str) -> pd.DataFrame:
    """Returns rows where setting contains exactly the given key=value pair and no other keys."""
    if 'setting' not in df.columns:
        return pd.DataFrame()
    mask = df['setting'].notna() & df['setting'].astype(str).apply(lambda s: all((part.startswith(f'{key}=') for part in s.split(';') if part)))
    return df[mask].copy()

def _parse_setting_values(df: pd.DataFrame, key: str) -> pd.Series:
    """Extracts float values for a given setting key from the setting column."""

    def _extract(s: str) -> float:
        for part in str(s).split(';'):
            if part.startswith(f'{key}='):
                return float(part.split('=', 1)[1])
        return np.nan
    return df['setting'].apply(_extract)

def _plot_expansions_vs_gridsize(df: pd.DataFrame, fig_dir: Path) -> None:
    """Line chart of mean expanded_nodes vs grid size for dijkstra and weighted_astar (weight=1.0)."""
    mask = (df['metric'] == 'expanded_nodes') & df['method'].isin(['dijkstra', 'weighted_astar']) & df['setting'].notna()
    sub = df[mask].copy()
    if sub.empty:
        return
    sub['grid_size'] = _parse_setting_values(sub, 'grid_size')
    sub = sub.dropna(subset=['grid_size'])
    wa_mask = sub['method'] == 'weighted_astar'
    weight_vals = _parse_setting_values(sub[wa_mask], 'weight')
    if weight_vals.notna().any():
        sub = sub[~(wa_mask & (weight_vals != 1.0))]
    if sub.empty:
        return
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    for method in sub['method'].unique():
        mdf = sub[sub['method'] == method]
        agg = mdf.groupby('grid_size')['value'].agg(['mean', 'std', 'count']).reset_index()
        ax.errorbar(agg['grid_size'], agg['mean'], yerr=agg['std'].fillna(0), marker='o', label=method, capsize=3)
    ax.set_xlabel('Grid Size')
    ax.set_ylabel('Expanded Nodes')
    ax.set_title('Expanded Nodes vs Grid Size')
    ax.legend()
    ax.set_xticks(sorted(sub['grid_size'].unique()))
    fig.tight_layout()
    fig.savefig(fig_dir / 'expansions_vs_gridsize.png', dpi=_DPI)
    plt.close(fig)

def _plot_expansions_vs_density(df: pd.DataFrame, fig_dir: Path) -> None:
    """Line chart of mean expanded_nodes vs obstacle density for each method."""
    mask = (df['metric'] == 'expanded_nodes') & df['setting'].notna()
    sub = df[mask].copy()
    if sub.empty:
        return
    sub['density'] = _parse_setting_values(sub, 'density')
    sub = sub.dropna(subset=['density'])
    if sub.empty:
        return
    wa_mask = sub['method'] == 'weighted_astar'
    weight_vals = _parse_setting_values(sub[wa_mask], 'weight')
    if weight_vals.notna().any():
        sub = sub[~(wa_mask & (weight_vals != 1.0))]
    if sub.empty:
        return
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    for method in sub['method'].unique():
        mdf = sub[sub['method'] == method]
        agg = mdf.groupby('density')['value'].agg(['mean', 'std', 'count']).reset_index()
        ax.errorbar(agg['density'], agg['mean'], yerr=agg['std'].fillna(0), marker='o', label=method, capsize=3)
    ax.set_xlabel('Obstacle Density')
    ax.set_ylabel('Expanded Nodes')
    ax.set_title('Expanded Nodes vs Obstacle Density')
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / 'expansions_vs_density.png', dpi=_DPI)
    plt.close(fig)

def _plot_expansions_vs_weight(df: pd.DataFrame, fig_dir: Path) -> None:
    """Line chart of mean expanded_nodes vs heuristic weight for weighted_astar."""
    mask = (df['metric'] == 'expanded_nodes') & (df['method'] == 'weighted_astar') & df['setting'].notna()
    sub = df[mask].copy()
    if sub.empty:
        return
    sub['weight'] = _parse_setting_values(sub, 'weight')
    sub = sub.dropna(subset=['weight'])
    if sub.empty:
        return
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    agg = sub.groupby('weight')['value'].agg(['mean', 'std', 'count']).reset_index()
    ax.errorbar(agg['weight'], agg['mean'], yerr=agg['std'].fillna(0), marker='o', label='weighted_astar', capsize=3)
    ax.set_xlabel('Heuristic Weight')
    ax.set_ylabel('Expanded Nodes')
    ax.set_title('Expanded Nodes vs Heuristic Weight')
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / 'expansions_vs_weight.png', dpi=_DPI)
    plt.close(fig)

def _plot_suboptimality_vs_weight(df: pd.DataFrame, fig_dir: Path) -> None:
    """Line chart of mean suboptimality vs heuristic weight for weighted_astar."""
    mask = (df['metric'] == 'suboptimality') & (df['method'] == 'weighted_astar') & df['setting'].notna()
    sub = df[mask].copy()
    if sub.empty:
        return
    sub['weight'] = _parse_setting_values(sub, 'weight')
    sub = sub.dropna(subset=['weight'])
    if sub.empty:
        return
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    agg = sub.groupby('weight')['value'].agg(['mean', 'std', 'count']).reset_index()
    ax.errorbar(agg['weight'], agg['mean'], yerr=agg['std'].fillna(0), marker='o', label='weighted_astar', capsize=3)
    ax.set_xlabel('Heuristic Weight')
    ax.set_ylabel('Suboptimality')
    ax.set_title('Suboptimality vs Heuristic Weight')
    ax.legend()
    fig.tight_layout()
    fig.savefig(fig_dir / 'suboptimality_vs_weight.png', dpi=_DPI)
    plt.close(fig)

def _plot_path_cost_comparison(df: pd.DataFrame, fig_dir: Path) -> None:
    """Bar chart comparing mean path_cost between dijkstra and weighted_astar."""
    mask = (df['metric'] == 'path_cost') & df['method'].isin(['dijkstra', 'weighted_astar'])
    sub = df[mask].copy()
    if sub.empty:
        return
    if 'setting' in sub.columns:
        agg_sub = sub[sub['setting'].isna()]
        if not agg_sub.empty:
            sub = agg_sub
        else:
            wa_mask = sub['method'] == 'weighted_astar'
            weight_vals = _parse_setting_values(sub[wa_mask], 'weight')
            if weight_vals.notna().any():
                sub = sub[~(wa_mask & (weight_vals != 1.0))]
    means = sub.groupby('method')['value'].mean()
    if means.empty:
        return
    methods = [m for m in ['dijkstra', 'weighted_astar'] if m in means.index]
    values = [means[m] for m in methods]
    fig, ax = plt.subplots(figsize=_FIG_SIZE)
    ax.bar(methods, values, color=['#4c72b0', '#dd8452'][:len(methods)])
    ax.set_ylabel('Mean Path Cost')
    ax.set_title('Path Cost Comparison')
    fig.tight_layout()
    fig.savefig(fig_dir / 'path_cost_comparison.png', dpi=_DPI)
    plt.close(fig)
