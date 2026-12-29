"""Read results.csv from the workspace root and produce bar and line plots showing expansion_ratio and cost_ratio as functions of weight, grid density, and grid size, writing PNG files into the figures/ directory."""
import logging
import os
import numpy as np
import pandas as pd
import matplotlib
import seaborn as sns
from parameters import LABELS, METRICS
logger = logging.getLogger(__name__)
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_DPI: int = 300
_CSV_PATH: str = 'results.csv'
_FIG_DIR: str = 'figures'

def create_figures() -> None:
    """Read results.csv and produce bar and line plots for every metric in METRICS."""
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    if not os.path.exists(_CSV_PATH):
        raise FileNotFoundError(f'{_CSV_PATH} not found in the current working directory.')
    df = pd.read_csv(_CSV_PATH)
    if df.empty:
        raise ValueError('results.csv contains no data rows.')
    if 'setting' not in df.columns:
        df['setting'] = ''
    df['setting'] = df['setting'].fillna('')
    detail_df = df[df['setting'].str.strip() != ''].copy()
    if detail_df.empty:
        raise ValueError('results.csv contains no individual-condition data rows (only aggregate rows).')
    os.makedirs(_FIG_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    for metric in METRICS:
        metric_df = detail_df[detail_df['metric'] == metric].copy()
        if metric_df.empty:
            continue
        settings_parsed = metric_df['setting'].apply(_parse_setting)
        for key in ['weight', 'density', 'size']:
            metric_df[key] = settings_parsed.apply(lambda d, k=key: d.get(k, float('nan')))
        if metric_df['weight'].notna().any():
            _plot_ratio_vs_weight(metric_df, metric, os.path.join(_FIG_DIR, f'{metric}_weight.png'))
        if metric_df['density'].notna().any():
            _plot_ratio_vs_factor(metric_df, metric, 'density', os.path.join(_FIG_DIR, f'{metric}_density.png'))
        if metric_df['size'].notna().any():
            _plot_ratio_vs_factor(metric_df, metric, 'size', os.path.join(_FIG_DIR, f'{metric}_size.png'))

def _plot_ratio_vs_weight(df: pd.DataFrame, metric: str, save_path: str) -> None:
    """Create a grouped bar plot of value vs weight, grouped by density, with error bars."""
    import matplotlib.pyplot as plt
    _FIG_EPS: float = 1e-12
    _BAR_CAPSIZE: float = 5.0
    if df.empty or 'weight' not in df.columns or 'density' not in df.columns:
        return
    weights = sorted(df['weight'].dropna().unique())
    densities = sorted(df['density'].dropna().unique())
    if not weights or not densities:
        return
    agg = df.groupby(['weight', 'density']).agg(mean_value=('value', 'mean'), std_value=('std_dev', 'std')).reset_index()
    agg['std_value'] = agg['std_value'].fillna(0.0)
    n_weights = len(weights)
    n_densities = len(densities)
    bar_width = 0.8 / n_densities
    palette = sns.color_palette('husl', n_densities)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x = np.arange(n_weights)
    has_data = False
    for i, density in enumerate(densities):
        sub = agg[agg['density'] == density].set_index('weight')
        means = np.array([sub.loc[w, 'mean_value'] if w in sub.index else float('nan') for w in weights])
        stds = np.array([sub.loc[w, 'std_value'] if w in sub.index else 0.0 for w in weights])
        pos = x + i * bar_width - (n_densities - 1) * bar_width / 2
        mask = np.abs(means) > _FIG_EPS
        if mask.any():
            ax.bar(pos[mask], means[mask], bar_width, yerr=stds[mask], label=LABELS.get('density', 'Obstacle density') + f': {density}', color=palette[i], capsize=_BAR_CAPSIZE)
            has_data = True
    if not has_data:
        plt.close(fig)
        return
    ax.set_xticks(x)
    ax.set_xticklabels([LABELS.get('weight', 'WA* weight') + f': {w}' for w in weights])
    ax.set_ylabel(LABELS.get(metric, metric.replace('_', ' ')))
    ax.set_xlabel(LABELS.get('weight', 'WA* weight'))
    ax.legend()
    fig.tight_layout()
    fig.savefig(save_path, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_ratio_vs_factor(df: pd.DataFrame, metric: str, factor_key: str, save_path: str) -> None:
    """Create a line plot of value vs a single factor, with one line per weight and error bars."""
    import matplotlib.pyplot as plt
    _FIG_EPS: float = 1e-12
    if df.empty or factor_key not in df.columns or 'weight' not in df.columns:
        return
    factor_values = sorted(df[factor_key].dropna().unique())
    weight_values = sorted(df['weight'].dropna().unique())
    if not factor_values or not weight_values:
        return
    agg = df.groupby(['weight', factor_key]).agg(mean_value=('value', 'mean'), std_value=('std_dev', 'std')).reset_index()
    agg['std_value'] = agg['std_value'].fillna(0.0)
    palette = sns.color_palette('husl', len(weight_values))
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    has_data = False
    for i, weight in enumerate(weight_values):
        sub = agg[agg['weight'] == weight].set_index(factor_key)
        means = []
        stds = []
        for fv in factor_values:
            if fv in sub.index:
                means.append(sub.loc[fv, 'mean_value'])
                stds.append(sub.loc[fv, 'std_value'])
            else:
                means.append(float('nan'))
                stds.append(0.0)
        means_arr = [m for m in means if not pd.isna(m) and abs(m) > _FIG_EPS]
        if means_arr:
            valid_mask = [not pd.isna(m) and abs(m) > _FIG_EPS for m in means]
            valid_x = [factor_values[j] for j in range(len(factor_values)) if valid_mask[j]]
            valid_y = [means[j] for j in range(len(means)) if valid_mask[j]]
            valid_err = [stds[j] for j in range(len(stds)) if valid_mask[j]]
            ax.errorbar(valid_x, valid_y, yerr=valid_err, marker='o', capsize=3, label=LABELS.get('weight', 'WA* weight') + f': {weight}', color=palette[i])
            has_data = True
    if not has_data:
        plt.close(fig)
        return
    ax.set_xlabel(LABELS.get(factor_key, factor_key.replace('_', ' ')))
    ax.set_ylabel(LABELS.get(metric, metric.replace('_', ' ')))
    ax.legend()
    fig.tight_layout()
    fig.savefig(save_path, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def _parse_setting(setting: str) -> dict[str, float]:
    """Parse a semicolon-delimited key=value setting string into a dict of float-valued keys."""
    if pd.isna(setting) or not setting:
        return {}
    result: dict[str, float] = {}
    for pair in str(setting).split(';'):
        pair = pair.strip()
        if '=' in pair:
            key, _, val = pair.partition('=')
            try:
                result[key.strip()] = float(val.strip())
            except ValueError:
                logger.warning('Could not parse setting value: key=%s val=%s', key.strip(), val.strip())
    return result
