"""Reads results.csv and writes thesis figures into figures/: expansion ratio vs density, cost ratio vs weight, optimality rate vs weight, and grid-size effect plots."""
import os
from typing import Optional
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
from parameters import LABELS
RESULTS_CSV: str = 'results.csv'
FIGURES_DIR: str = 'figures'
_FIG_WIDTH: float = 6.4
_FIG_HEIGHT: float = 4.0
_DPI: int = 300

def _parse_setting(setting: str, key: str, dtype: type) -> Optional[float]:
    """Extract *key* from a semicolon-delimited setting string and cast to *dtype*."""
    if not isinstance(setting, str):
        return None
    for part in setting.split(';'):
        if '=' in part:
            k, v = part.split('=', 1)
            if k.strip() == key:
                try:
                    return dtype(v)
                except (ValueError, TypeError):
                    return None
    return None

def _safe_label(key: str) -> str:
    """Return the Polish label for *key*, falling back to a cleaned identifier."""
    return LABELS.get(key, key.replace('_', ' '))

def _make_line_plot(data: pd.DataFrame, x_col: str, y_col: str, hue_col: Optional[str], filename: str) -> None:
    """Create a grouped line chart with error bars and save it as PNG."""
    plot_data = data[(data['metric'] == y_col) & data[x_col].notna()].copy()
    if plot_data.empty:
        print(f"Warning: skipping '{filename}' – no data for metric '{y_col}'.")
        return
    if hue_col:
        hue_data = plot_data[plot_data[hue_col].notna()].copy()
        if hue_data.empty:
            print(f"Warning: skipping '{filename}' – no data for grouping '{hue_col}'.")
            return
        sns.lineplot(data=hue_data, x=x_col, y='value', hue=hue_col, errorbar='sd', estimator='mean')
    else:
        sns.lineplot(data=plot_data, x=x_col, y='value', errorbar='sd', estimator='mean')
    plt.ylabel(_safe_label(y_col))
    plt.xlabel(_safe_label(x_col))
    plt.legend(title='')
    plt.tight_layout()
    plt.savefig(os.path.join(FIGURES_DIR, filename), dpi=_DPI, bbox_inches='tight')

def create_figures() -> None:
    """Read results.csv and write four thesis figures into the figures/ directory."""
    if not os.path.exists(RESULTS_CSV):
        raise FileNotFoundError(f'Results file not found: {RESULTS_CSV}')
    df = pd.read_csv(RESULTS_CSV)
    df['density'] = df['setting'].apply(lambda s: _parse_setting(s, 'density', float))
    df['grid_size'] = df['setting'].apply(lambda s: _parse_setting(s, 'grid_size', int))
    df['weight'] = df['setting'].apply(lambda s: _parse_setting(s, 'weight', float))
    df['algorithm'] = df.apply(lambda row: f"{_safe_label(row['method'])} (w={row['weight']})" if pd.notna(row.get('weight')) else _safe_label(row['method']), axis=1)
    os.makedirs(FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    detail = df[df['setting'].notna() & (df['setting'].astype(str).str.len() > 0)].copy()
    _make_line_plot(detail, 'density', 'expansion_ratio', 'weight', 'expansion_ratio_vs_density.png')
    _make_line_plot(detail, 'weight', 'cost_ratio', 'density', 'cost_ratio_vs_weight.png')
    _make_line_plot(detail, 'weight', 'optimality_rate', 'density', 'optimality_rate_vs_weight.png')
    _make_line_plot(detail, 'grid_size', 'mean_expansions', 'algorithm', 'grid_size_effect.png')
    plt.close('all')
