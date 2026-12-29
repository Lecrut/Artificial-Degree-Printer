"""Reads results.csv from the workspace root and produces publication-ready figures into the figures/ directory: bar charts of win_rate per hyperparameter setting, an alpha-gamma heatmap, and box plots across seeds."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from pathlib import Path
_RESULTS_PATH: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_FIG_DPI: int = 150
_BAR_CHART_FIG_SIZE: tuple = (12, 6)
_HEATMAP_FIG_SIZE: tuple = (8, 6)
_BOXPLOT_FIG_SIZE: tuple = (12, 6)
_PALETTE: str = 'viridis'
_TOLERANCE: float = 1e-09

def generate_figures() -> None:
    """Read results.csv and save publication-ready figures into _FIGURES_DIR."""
    results_path = Path(_RESULTS_PATH)
    if not results_path.exists():
        raise FileNotFoundError(f'Results file not found: {_RESULTS_PATH}')
    df = pd.read_csv(results_path)
    if df.empty:
        raise ValueError('results.csv is empty — no data to plot.')
    sns.set_theme(style='whitegrid')
    out_dir = Path(_FIGURES_DIR)
    out_dir.mkdir(parents=True, exist_ok=True)
    _plot_win_rate_bar_chart(df, out_dir)
    _plot_alpha_gamma_heatmap(df, out_dir)
    _plot_boxplot(df, metric='mean_episode_reward', filename='mean_reward_boxplot.png', out_dir=out_dir)
    _plot_boxplot(df, metric='win_rate', filename='win_rate_boxplot.png', out_dir=out_dir)

def _parse_setting(setting_str: str) -> dict:
    """Parse a semicolon-separated key=value setting string into a dict."""
    if not setting_str or setting_str == 'nan':
        return {}
    params = {}
    for part in setting_str.split(';'):
        if '=' in part:
            k, v = part.split('=', 1)
            params[k.strip()] = v.strip()
    return params

def _has_values(values: list) -> bool:
    """Return True if values contains at least one positive number."""
    return len(values) > 0 and any((abs(float(v)) > _TOLERANCE for v in values))

def _plot_win_rate_bar_chart(df: pd.DataFrame, out_dir: Path) -> None:
    """Plot bar chart of win_rate per setting grouped by each varied factor."""
    from parameters import LABELS
    mdf = df[df['metric'] == 'win_rate'].copy()
    if mdf.empty:
        return
    has_setting = 'setting' in mdf.columns
    setting_values = mdf['setting'].fillna('') if has_setting else pd.Series('', index=mdf.index)
    non_aggregate = mdf[setting_values != '']
    if non_aggregate.empty:
        aggregate = mdf[setting_values == '']
        if aggregate.empty:
            return
        methods = sorted(aggregate['method'].unique())
        means = []
        stds = []
        labels = []
        has_data = False
        for method in methods:
            rows = aggregate[aggregate['method'] == method]
            vals = rows['value'].astype(float).tolist()
            if not _has_values(vals):
                continue
            means.append(float(rows['value'].astype(float).mean()))
            stds.append(float(rows['std_dev'].astype(float).mean()) if 'std_dev' in rows.columns and (not rows['std_dev'].isna().all()) else 0.0)
            labels.append(LABELS.get(method, method.replace('_', ' ')))
            has_data = True
        if not has_data:
            return
        fig, ax = plt.subplots(figsize=_BAR_CHART_FIG_SIZE)
        x = np.arange(len(labels))
        ax.bar(x, means, yerr=stds, capsize=5, tick_label=labels)
        ax.set_ylabel(LABELS.get('win_rate', 'win rate'))
        fig.tight_layout()
        fig.savefig(out_dir / 'win_rate_by_config.png', dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)
        return
    all_params = setting_values.apply(_parse_setting)
    factors = {}
    for params in all_params:
        for key in params:
            if key not in factors:
                factors[key] = set()
            factors[key].add(params[key])
    varied_factors = sorted((f for f, vals in factors.items() if len(vals) > 1))
    if not varied_factors:
        aggregate = mdf[setting_values == '']
        if aggregate.empty:
            return
        methods = sorted(aggregate['method'].unique())
        means = []
        stds = []
        labels = []
        has_data = False
        for method in methods:
            rows = aggregate[aggregate['method'] == method]
            vals = rows['value'].astype(float).tolist()
            if not _has_values(vals):
                continue
            means.append(float(rows['value'].astype(float).mean()))
            stds.append(float(rows['std_dev'].astype(float).mean()) if 'std_dev' in rows.columns and (not rows['std_dev'].isna().all()) else 0.0)
            labels.append(LABELS.get(method, method.replace('_', ' ')))
            has_data = True
        if not has_data:
            return
        fig, ax = plt.subplots(figsize=_BAR_CHART_FIG_SIZE)
        x = np.arange(len(labels))
        ax.bar(x, means, yerr=stds, capsize=5, tick_label=labels)
        ax.set_ylabel(LABELS.get('win_rate', 'win rate'))
        fig.tight_layout()
        fig.savefig(out_dir / 'win_rate_by_config.png', dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)
        return
    n_factors = len(varied_factors)
    fig, axes = plt.subplots(1, n_factors, figsize=(_BAR_CHART_FIG_SIZE[0] * n_factors / max(n_factors, 1), _BAR_CHART_FIG_SIZE[1]), squeeze=False)
    axes = axes[0]
    for fi, factor in enumerate(varied_factors):
        ax = axes[fi]
        all_values = non_aggregate['setting'].apply(lambda s: _parse_setting(s).get(factor, ''))
        unique_levels = sorted(set(all_values), key=lambda x: float(x) if x.replace('.', '', 1).isdigit() else x)
        methods = sorted(non_aggregate['method'].unique())
        n_methods = len(methods)
        n_levels = len(unique_levels)
        if n_methods == 0 or n_levels == 0:
            continue
        bar_width = 0.8 / n_methods
        x = np.arange(n_levels)
        palette = sns.color_palette(_PALETTE, max(n_methods, 1))
        for mi, method in enumerate(methods):
            means = []
            stds = []
            for level in unique_levels:
                mask = (non_aggregate['method'] == method) & (all_values == level)
                vals = non_aggregate.loc[mask, 'value'].astype(float)
                if not vals.empty:
                    means.append(float(vals.mean()))
                    if 'std_dev' in non_aggregate.columns and (not non_aggregate.loc[mask, 'std_dev'].isna().all()):
                        stds.append(float(non_aggregate.loc[mask, 'std_dev'].astype(float).mean()))
                    else:
                        stds.append(0.0)
                else:
                    means.append(0.0)
                    stds.append(0.0)
            if not _has_values(means):
                continue
            offset = (mi - (n_methods - 1) / 2) * bar_width
            ax.bar(x + offset, means, bar_width, yerr=stds, capsize=3, color=palette[mi % len(palette)], label=LABELS.get(method, method.replace('_', ' ')))
        ax.set_xticks(x)
        ax.set_xticklabels([LABELS.get(factor, factor.replace('_', ' ')) + f'={lv}' for lv in unique_levels], rotation=45, ha='right')
        ax.set_ylabel(LABELS.get('win_rate', 'win rate'))
        if n_factors > 1:
            ax.set_xlabel(LABELS.get(factor, factor.replace('_', ' ')))
        ax.legend()
    fig.tight_layout()
    fig.savefig(out_dir / 'win_rate_by_config.png', dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_alpha_gamma_heatmap(df: pd.DataFrame, out_dir: Path) -> None:
    """Save a heatmap of win_rate as a function of alpha and gamma at the default episode count."""
    from parameters import LABELS, EPISODES_LEVELS
    if 'setting' not in df.columns or 'metric' not in df.columns or 'method' not in df.columns:
        return
    df_metric = df[(df['metric'] == 'win_rate') & (df['method'] == 'q_learning')]
    default_eps = str(sorted(EPISODES_LEVELS, key=float)[0])
    rows: list = []
    for _, row in df_metric.iterrows():
        params = _parse_setting(str(row.get('setting', '')))
        if 'alpha' in params and 'gamma' in params:
            eps_val = params.get('episodes', default_eps)
            if float(eps_val) == float(default_eps):
                rows.append({'alpha': float(params['alpha']), 'gamma': float(params['gamma']), 'win_rate': float(row['value'])})
    if not rows:
        return
    pivot_df = pd.DataFrame(rows)
    pivot = pivot_df.pivot_table(index='alpha', columns='gamma', values='win_rate', aggfunc='mean')
    if pivot.empty:
        return
    fig, ax = plt.subplots(figsize=_HEATMAP_FIG_SIZE)
    sns.heatmap(pivot, annot=True, fmt='.3f', cmap=_PALETTE, ax=ax)
    ax.set_xlabel(LABELS.get('gamma', 'gamma'))
    ax.set_ylabel(LABELS.get('alpha', 'alpha'))
    fig.tight_layout()
    fig.savefig(out_dir / 'alpha_gamma_heatmap.png', dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_boxplot(df: pd.DataFrame, metric: str, filename: str, out_dir: Path) -> None:
    """Save box plots of metric grouped by method across aggregate rows."""
    from parameters import LABELS
    if 'method' not in df.columns or 'metric' not in df.columns:
        return
    mdf = df[df['metric'] == metric]
    if mdf.empty:
        return
    if 'setting' in mdf.columns:
        agg_mask = mdf['setting'].isna() | (mdf['setting'].astype(str).str.strip() == '') | (mdf['setting'].astype(str) == 'nan')
        agg_df = mdf[agg_mask]
        if not agg_df.empty:
            mdf = agg_df
    methods = sorted(mdf['method'].unique())
    plot_data: list = []
    labels: list = []
    for method in methods:
        values = mdf[mdf['method'] == method]['value'].astype(float)
        if values.empty:
            continue
        if not _has_values(values.tolist()):
            continue
        plot_data.append(values)
        labels.append(LABELS.get(method, method.replace('_', ' ')))
    if not plot_data:
        return
    fig, ax = plt.subplots(figsize=_BOXPLOT_FIG_SIZE)
    palette = sns.color_palette(_PALETTE, max(len(plot_data), 1))
    bp = ax.boxplot(plot_data, patch_artist=True)
    for patch, color in zip(bp['boxes'], palette[:len(plot_data)]):
        patch.set_facecolor(color)
    ax.set_xticks(range(1, len(labels) + 1))
    ax.set_xticklabels(labels)
    ax.set_ylabel(LABELS.get(metric, metric.replace('_', ' ')))
    fig.tight_layout()
    fig.savefig(out_dir / filename, dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)
