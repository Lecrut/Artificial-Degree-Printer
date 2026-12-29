"""Reads results.csv and writes bar/line charts comparing nodes expanded, path cost and suboptimality ratio across grid sizes, densities and weights into the figures/ directory."""
from __future__ import annotations
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
_RESULTS_CSV: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_DPI: int = 150
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 6.0
_REFERENCE_LINE_Y: float = 1.0
_LABELS: dict[str, str] = {'dijkstra': 'Dijkstra', 'weighted_astar': 'Weighted A*', 'nodes_expanded': 'Nodes expanded', 'path_cost': 'Path cost', 'suboptimality_ratio': 'Suboptimality ratio', 'grid_size': 'Grid size', 'density': 'Density', 'weight': 'Weight'}
sns.set_style('whitegrid')

def _label(name: str) -> str:
    """Return human-readable label for *name*, falling back to underscore replacement."""
    return _LABELS.get(name, name.replace('_', ' '))

def _load_results() -> pd.DataFrame:
    """Load results.csv; raise if missing or empty."""
    path = Path(_RESULTS_CSV)
    if not path.exists():
        raise FileNotFoundError(f'{_RESULTS_CSV} not found in the workspace root.')
    df = pd.read_csv(path)
    if df.empty:
        raise ValueError(f'{_RESULTS_CSV} contains no data rows.')
    return df

def _plot_aggregate(df: pd.DataFrame, metrics: list[str]) -> list[str]:
    """Draw simple grouped bar charts (one bar per method per metric) and return saved paths."""
    paths: list[str] = []
    for metric in metrics:
        sub = df[(df['metric'] == metric) & df['setting'].isna()]
        if sub.empty:
            continue
        methods = list(sub['method'])
        values = list(sub['value'])
        errors = list(sub['std_dev']) if 'std_dev' in sub.columns and sub['std_dev'].notna().any() else None
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        sns.barplot(x=methods, y=values, hue=methods, palette='viridis', ax=ax, legend=False, dodge=False)
        if errors is not None:
            ax.errorbar(methods, values, yerr=errors, fmt='none', color='black', capsize=5)
        if metric == 'suboptimality_ratio':
            ax.axhline(y=_REFERENCE_LINE_Y, color='red', linestyle='--', linewidth=1.0)
        ax.set_xlabel('')
        ax.set_ylabel(_label(metric))
        xtick_labels = [_label(m) for m in methods]
        ax.set_xticks(range(len(methods)))
        ax.set_xticklabels(xtick_labels)
        out_path = Path(_FIGURES_DIR) / f'{metric}.png'
        fig.savefig(out_path, dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
        paths.append(str(out_path))
    return paths

def _plot_grouped(df: pd.DataFrame, metric: str, factor: str, factors: list[str]) -> str | None:
    """Draw a grouped bar chart with one panel per factor level. Returns saved path or None."""
    sub = df[(df['metric'] == metric) & ~df['setting'].isna()]
    if sub.empty:
        return None
    sub = sub.copy()
    setting_dicts = sub['setting'].apply(lambda s: dict((kv.split('=', 1) for kv in str(s).split(';') if '=' in kv)))
    parsed_factors = pd.DataFrame(setting_dicts.tolist())
    setting_keys = list(parsed_factors.columns)
    for col in setting_keys:
        sub[col] = parsed_factors[col]
    methods = sorted(sub['method'].unique())

    def _sort_key(v):
        s = str(v)
        return (0, float(s)) if s.replace('.', '', 1).isdigit() else (1, s)
    level_vals = sorted(sub[factor].unique(), key=_sort_key)
    n_levels = len(level_vals)
    fig, axes = plt.subplots(1, max(n_levels, 1), figsize=(_FIG_WIDTH * 1.3, _FIG_HEIGHT), squeeze=False)
    axes_flat = axes.flatten()
    for idx, level_val in enumerate(level_vals):
        ax = axes_flat[idx]
        level_data = sub[sub[factor] == level_val]
        present_methods = [m for m in methods if m in level_data['method'].values]
        if not present_methods:
            continue
        plot_data = level_data[level_data['method'].isin(present_methods)]
        x_labels: list[str] = []
        bar_vals: list[float] = []
        bar_errs: list[float] = []
        for m in present_methods:
            row = plot_data[plot_data['method'] == m]
            x_labels.append(_label(m))
            bar_vals.append(row['value'].mean())
            bar_errs.append(row['std_dev'].mean() if 'std_dev' in row.columns and row['std_dev'].notna().any() else 0)
        x = np.arange(len(x_labels))
        ax.bar(x, bar_vals, yerr=bar_errs if any((e > 0 for e in bar_errs)) else None, color=sns.color_palette('viridis', len(x_labels)), capsize=4)
        if metric == 'suboptimality_ratio':
            ax.axhline(y=_REFERENCE_LINE_Y, color='red', linestyle='--', linewidth=1.0)
        ax.set_xticks(x)
        ax.set_xticklabels(x_labels, rotation=30, ha='right')
        ax.set_ylabel(_label(metric))
        ax.set_title(_label(factor) + '=' + str(level_val))
    for idx in range(n_levels, len(axes_flat)):
        axes_flat[idx].set_visible(False)
    fig.tight_layout()
    out_path = Path(_FIGURES_DIR) / f'{metric}_by_{factor}.png'
    fig.savefig(out_path, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
    return str(out_path)

def _detect_factors(df: pd.DataFrame) -> list[str]:
    """Detect which factor keys (grid_size, density, weight) appear in the setting column."""
    has_settings = df[~df['setting'].isna() & (df['setting'] != '')]
    if has_settings.empty:
        return []
    first_setting = str(has_settings['setting'].iloc[0])
    keys = [kv.split('=', 1)[0].strip() for kv in first_setting.split(';') if '=' in kv]
    known_factors = ['grid_size', 'density', 'weight']
    return [k for k in known_factors if k in keys]

def generate_plots() -> None:
    """Read results.csv and write bar/line charts into the figures/ directory.

    For each metric (nodes_expanded, path_cost, suboptimality_ratio) a chart is
    produced. When the setting column contains conditions (grid_size, density,
    weight), grouped bar charts with one panel per factor level are drawn.
    When only aggregate rows are present, a simpler bar-per-method chart is drawn.
    """
    df = _load_results()
    Path(_FIGURES_DIR).mkdir(parents=True, exist_ok=True)
    metrics = ['nodes_expanded', 'path_cost', 'suboptimality_ratio']
    metrics = [m for m in metrics if m in df['metric'].unique()]
    factors = _detect_factors(df)
    if factors:
        for metric in metrics:
            for factor in factors:
                _plot_grouped(df, metric, factor, factors)
        has_aggregate = df[df['setting'].isna()]
        if not has_aggregate.empty:
            _plot_aggregate(df, metrics)
    else:
        _plot_aggregate(df, metrics)
