"""Generates publication-quality stratified plots comparing baseline and weighted A* methods based on results.csv."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from config import WEIGHTS, GRID_SIZES, OBSTACLE_DENSITIES
_RESULTS_FILE: str = 'results.csv'
_DIR_NAME: str = 'figures'
_METRICS: tuple[str, str] = ('expanded_nodes', 'path_cost')
_MAX_SUBPLOTS_PER_FIG: int = 6
_N_COLS: int = 3
_TIGHT_LAYOUT_RECT: float = 0.95
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 8.0
_SUBPLOT_WIDTH: float = 4.5
_SUBPLOT_HEIGHT: float = 3.5
_BAR_WIDTH: float = 0.35
_COLORS: list[str] = ['#2C7BB6', '#ABD9E9', '#FFFFBF', '#FE9929', '#D95319']
_EDGE_WIDTH: float = 0.5
_ALPHA: float = 0.85
_ERROR_LINE_WIDTH: float = 1.2
_CAP_SIZE: int = 4
_ROTATION_ANGLE: int = 15
_GRID_ALPHA: float = 0.4
_TITLE_FONT_SIZE: int = 14
_AX_FONT_SIZE: int = 12
_TICK_FONT_SIZE: int = 10
_DPI: int = 300

def _load_results() -> pd.DataFrame:
    """Loads the results CSV from the workspace root and validates the schema."""
    if not os.path.exists(_RESULTS_FILE):
        raise FileNotFoundError(f'{_RESULTS_FILE} not found in workspace root')
    df = pd.read_csv(_RESULTS_FILE)
    required_cols = {'method', 'metric', 'value'}
    if not required_cols.issubset(df.columns):
        raise ValueError(f'Missing required columns: {required_cols - set(df.columns)}')
    return df

def _get_methods(df: pd.DataFrame) -> list[str]:
    """Extracts the ordered list of method names from the data."""
    methods = df['method'].unique().tolist()
    priority = {'dijkstra': 0}
    for i, w in enumerate(WEIGHTS):
        priority[f'astar_w{w}'] = i + 1
    return sorted(methods, key=lambda m: priority.get(m, len(WEIGHTS) + 1))

def _build_bar_plot(ax: plt.Axes, title: str, methods: list[str], means: list[float], stds: list[float]) -> None:
    """Draws a grouped bar chart with error bars on the given axes."""
    x = np.arange(len(methods))
    labels: list[str] = []
    for m in methods:
        if m.startswith('dijkstra'):
            labels.append('Dijkstra')
        elif m.startswith('astar'):
            w_part = m.split('_')[1].split('size')[0]
            labels.append(f'A* (w={w_part})')
        else:
            labels.append(m)
    ax.bar(x, means, width=_BAR_WIDTH, color=_COLORS[:len(methods)], edgecolor='black', linewidth=_EDGE_WIDTH, alpha=_ALPHA)
    ax.errorbar(x, means, yerr=stds, fmt='none', ecolor='black', elinewidth=_ERROR_LINE_WIDTH, capsize=_CAP_SIZE)
    ax.set_xticks(x)
    ax.set_xticklabels(labels, rotation=_ROTATION_ANGLE, ha='right')
    ax.set_title(title, fontsize=_AX_FONT_SIZE)
    ax.set_ylabel('Mean Value', fontsize=_AX_FONT_SIZE)
    ax.tick_params(axis='both', which='major', labelsize=_TICK_FONT_SIZE)
    ax.set_ylim(bottom=0)
    ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)

def generate_figures() -> None:
    """Generates stratified bar charts for expanded_nodes and path_cost based on results.csv."""
    sns.set_theme(style='whitegrid')
    os.makedirs(_DIR_NAME, exist_ok=True)
    df = _load_results()
    if df.empty:
        return
    methods = _get_methods(df)
    for metric in _METRICS:
        df_metric = df[df['metric'] == metric]
        if df_metric.empty:
            continue
        if 'grid_size' in df_metric.columns and 'density' in df_metric.columns:
            strata = df_metric.groupby(['grid_size', 'density']).size().index.tolist()
        elif 'grid_size' in df_metric.columns:
            strata = [(g, None) for g in df_metric['grid_size'].unique().tolist()]
        elif 'density' in df_metric.columns:
            strata = [(None, d) for d in df_metric['density'].unique().tolist()]
        else:
            strata = [(None, None)]
        if len(strata) > _MAX_SUBPLOTS_PER_FIG:
            step = max(1, len(strata) // _MAX_SUBPLOTS_PER_FIG)
            strata = strata[::step]
        n_subplots = len(strata)
        n_cols = _N_COLS
        n_rows = (n_subplots + n_cols - 1) // n_cols
        fig, axes = plt.subplots(n_rows, n_cols, figsize=(_SUBPLOT_WIDTH * n_cols, _SUBPLOT_HEIGHT * n_rows), squeeze=False)
        for idx, (g_size, dens) in enumerate(strata):
            ax = axes[idx // n_cols, idx % n_cols]
            subset = df_metric
            if g_size is not None:
                subset = subset[subset['grid_size'] == g_size]
            if dens is not None:
                subset = subset[subset['density'] == dens]
            if subset.empty:
                ax.set_title('No Data', fontsize=_AX_FONT_SIZE)
                continue
            group = subset.groupby('method')['value']
            means = [group.mean().get(m, 0.0) for m in methods]
            stds = [group.std().get(m, 0.0) if group.std().get(m, 0.0) is not None else 0.0 for m in methods]
            means = [0.0 if m is None or np.isnan(m) else m for m in means]
            stds = [0.0 if s is None or np.isnan(s) else s for s in stds]
            title_parts = []
            if g_size is not None:
                title_parts.append(f'Grid: {g_size}')
            if dens is not None:
                title_parts.append(f'Density: {dens}')
            title = ' '.join(title_parts) if title_parts else 'Overall'
            _build_bar_plot(ax, title, methods, means, stds)
        for idx in range(n_subplots, n_rows * n_cols):
            axes[idx // n_cols, idx % n_cols].axis('off')
        fig.suptitle(metric.replace('_', ' ').title(), fontsize=_TITLE_FONT_SIZE)
        plt.tight_layout(rect=[0, 0, 1, _TIGHT_LAYOUT_RECT])
        save_path = os.path.join(_DIR_NAME, f'{metric}.png')
        plt.savefig(save_path, dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
