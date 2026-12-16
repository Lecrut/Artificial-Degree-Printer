"""Reads results.csv produced by the experiment and generates publication-quality figures (bar comparisons, box plots of dispersion, factor-level sensitivity curves) saved into the figures directory."""
import os
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
_FIG_DIR: str = 'figures'
_CSV_PATH: str = 'results.csv'
_AGG_METRICS: list[str] = ['precision_at_recall_90', 'f1_score', 'detection_rate']
_SENS_FACTORS: list[str] = ['subspace_fraction', 'n_anomalies']
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_DPI: int = 200
_PALETTE: list[str] = ['#4C72B0', '#DD8452']

def _load_results() -> pd.DataFrame:
    """Load and validate results.csv, returning a DataFrame or raising FileNotFoundError."""
    csv_path = Path(_CSV_PATH)
    if not csv_path.exists():
        raise FileNotFoundError(f"Results file '{_CSV_PATH}' not found in the workspace root. Run the experiment first.")
    df = pd.read_csv(csv_path, dtype={'setting': str})
    if df.empty:
        raise FileNotFoundError(f"Results file '{_CSV_PATH}' is empty. Run the experiment first.")
    df['setting'] = df['setting'].fillna('')
    return df

def _parse_setting(setting: str) -> dict[str, str]:
    """Parse a semicolon-delimited key=value setting string into a dictionary."""
    if not setting:
        return {}
    pairs: dict[str, str] = {}
    for part in setting.split(';'):
        part = part.strip()
        if '=' in part:
            key, val = part.split('=', 1)
            pairs[key.strip()] = val.strip()
    return pairs

def _aggregate_fig(df: pd.DataFrame, ax: plt.Axes) -> None:
    """Create grouped bar chart comparing methods on aggregate metrics."""
    agg = df[df['setting'] == ''].copy()
    methods = sorted(agg['method'].unique())
    metrics = [m for m in _AGG_METRICS if m in agg['metric'].unique()]
    x = np.arange(len(metrics))
    bar_width = 0.35
    for i, method in enumerate(methods):
        mdata = agg[agg['method'] == method].set_index('metric')
        means = [float(mdata.loc[met, 'value']) for met in metrics if met in mdata.index]
        stds = [float(mdata.loc[met, 'std_dev']) if 'std_dev' in mdata.columns and (not np.isnan(mdata.loc[met, 'std_dev'])) else 0.0 for met in metrics if met in mdata.index]
        offset = (i - len(methods) / 2.0 + 0.5) * bar_width
        ax.bar(x + offset, means, bar_width, label=method, color=_PALETTE[i % len(_PALETTE)], yerr=stds, capsize=4, edgecolor='black', linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(metrics, rotation=15, ha='right')
    ax.set_ylabel('Score')
    ax.set_title('Method Comparison — Aggregate Metrics')
    ax.legend(loc='best')
    sns.despine()

def _boxplot_fig(df: pd.DataFrame, ax: plt.Axes) -> None:
    """Create grouped box plot of precision_at_recall_90 by n_anomalies level per method.

    For each (method, n_anomalies) group, collects ALL individual per-setting rows
    (where n_runs==1 and std_dev is NaN), pools across subspace_fraction levels
    for random_subspace_ensemble, and draws boxplots from those individual values.
    """
    metric_name = 'precision_at_recall_90'
    sub = df[(df['metric'] == metric_name) & (df['setting'] != '')].copy()
    if sub.empty:
        sub = df[df['metric'] == metric_name].copy()
    if sub.empty:
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center', transform=ax.transAxes)
        return
    # Identify individual per-setting rows: n_runs==1 and std_dev is NaN
    if 'n_runs' in sub.columns and 'std_dev' in sub.columns:
        individual_mask = (sub['n_runs'] == 1) & (sub['std_dev'].isna())
        individual = sub[individual_mask].copy()
    else:
        # Fallback: use all rows with non-empty setting
        individual = sub.copy()
    if individual.empty:
        individual = sub.copy()
    parsed = individual['setting'].apply(_parse_setting)
    individual = individual.assign(**{'n_anomalies': parsed.apply(lambda d: d.get('n_anomalies', '')), 'subspace_fraction': parsed.apply(lambda d: d.get('subspace_fraction', ''))})
    individual = individual[individual['n_anomalies'] != ''].copy()
    if individual.empty:
        ax.text(0.5, 0.5, 'No n_anomalies factor data available', ha='center', va='center', transform=ax.transAxes)
        return
    individual['n_anomalies'] = pd.to_numeric(individual['n_anomalies'], errors='coerce')
    individual = individual.dropna(subset=['n_anomalies'])
    individual = individual.sort_values('n_anomalies')
    na_levels: list[float] = sorted(individual['n_anomalies'].unique())
    methods = sorted(individual['method'].unique())
    n_groups = len(na_levels)
    n_methods = len(methods)
    bar_width = 0.8
    positions: list[float] = []
    for gi, _ in enumerate(na_levels):
        for mi in range(n_methods):
            positions.append(gi + (mi - (n_methods - 1) / 2.0) * bar_width / n_methods)
    box_data: list[list[float]] = []
    for na in na_levels:
        for method in methods:
            mask = (individual['n_anomalies'] == na) & (individual['method'] == method)
            # For random_subspace_ensemble, pool across all subspace_fraction levels
            vals = individual[mask]['value'].astype(float).tolist()
            box_data.append(vals)
    positions_arr = np.array(positions)
    na_colors = sns.color_palette('Blues', n_colors=max(n_groups, 2))
    bp = ax.boxplot(box_data, positions=positions_arr, widths=bar_width / n_methods * 0.5, patch_artist=True, showfliers=False, medianprops=dict(color='black', linewidth=1.5))
    for bi, patch in enumerate(bp['boxes']):
        patch.set_facecolor(na_colors[bi // max(n_methods, 1)])
        patch.set_alpha(0.7)
        patch.set_edgecolor('black')
        patch.set_linewidth(0.5)
    for med in bp['medians']:
        med.set_color('black')
        med.set_linewidth(1.5)
    xticks_pos = [float(gi) for gi in range(n_groups)]
    xtick_labels = [f'{int(na)}' if na == int(na) else str(na) for na in na_levels]
    ax.set_xticks(xticks_pos)
    ax.set_xticklabels(xtick_labels)
    ax.set_xlabel('n_anomalies')
    ax.set_ylabel('precision_at_recall_90')
    ax.set_title('Dispersion of precision_at_recall_90 by n_anomalies Level')
    from matplotlib.patches import Patch
    legend_elements: list[Patch | plt.Line2D] = [Patch(facecolor=na_colors[gi], alpha=0.4, label=f'n_anomalies={int(na)}') for gi, na in enumerate(na_levels)]
    legend_elements += [plt.Line2D([0], [0], color=_PALETTE[mi % len(_PALETTE)], lw=2, label=method) for mi, method in enumerate(methods)]
    ax.legend(handles=legend_elements, fontsize=8, loc='best')
    sns.despine()

def _sensitivity_fig(df: pd.DataFrame, factor: str, ax: plt.Axes, line_factor: str | None=None, methods_filter: list[str] | None=None) -> None:
    """Create line plot of precision_at_recall_90 vs factor levels, grouped by line_factor per method.

    Excludes individual rows (n_runs==1) and uses only per-condition mean rows
    (where std_dev is not NaN) for plotting lines.
    """
    try:
        import parameters as _params
    except ModuleNotFoundError:
        _params = None
    metric_name = 'precision_at_recall_90'
    sub = df[(df['metric'] == metric_name) & (df['setting'] != '')].copy()
    if sub.empty:
        ax.text(0.5, 0.5, 'No data available', ha='center', va='center', transform=ax.transAxes)
        return
    if methods_filter is not None:
        sub = sub[sub['method'].isin(methods_filter)].copy()
    # Exclude individual rows: keep only per-condition mean rows where std_dev is not NaN
    if 'n_runs' in sub.columns and 'std_dev' in sub.columns:
        mean_mask = sub['std_dev'].notna()
        sub = sub[mean_mask].copy()
    if sub.empty:
        ax.text(0.5, 0.5, 'No mean rows available', ha='center', va='center', transform=ax.transAxes)
        return
    parsed = sub['setting'].apply(_parse_setting)
    sub = sub.assign(**{f'{factor}_val': parsed.apply(lambda d: d.get(factor, ''))})
    sub = sub[sub[f'{factor}_val'] != ''].copy()
    if sub.empty:
        ax.text(0.5, 0.5, f"No '{factor}' data available", ha='center', va='center', transform=ax.transAxes)
        return
    sub[f'{factor}_num'] = pd.to_numeric(sub[f'{factor}_val'], errors='coerce')
    sub = sub.dropna(subset=[f'{factor}_num'])
    if line_factor is not None:
        sub = sub.assign(**{f'{line_factor}_val': parsed.apply(lambda d: d.get(line_factor, ''))})
        sub[f'{line_factor}_num'] = pd.to_numeric(sub[f'{line_factor}_val'], errors='coerce')
        sub = sub.dropna(subset=[f'{line_factor}_num'])
    methods = sorted(sub['method'].unique())
    if line_factor is not None:
        line_values = sorted(sub[f'{line_factor}_num'].unique())
        if _params is not None:
            _factor_levels_attr = f'{line_factor.upper()}_LEVELS'
            _configured_levels = getattr(_params, _factor_levels_attr, None)
            if _configured_levels is not None and len(_configured_levels) > 0:
                _expected = sorted((float(v) for v in _configured_levels))
                _observed = [float(v) for v in line_values]
                _expected_set = set(_expected)
                _observed_set = set(_observed)
                if not _expected_set.issubset(_observed_set):
                    pass
                if not _observed_set.issubset(_expected_set):
                    pass
        n_lines = max(len(line_values), 1)
        line_colors = sns.color_palette('viridis', n_colors=n_lines)
        line_index = 0
        for method in methods:
            mdata = sub[sub['method'] == method]
            for lv in line_values:
                lv_data = mdata[mdata[f'{line_factor}_num'] == lv]
                grouped = lv_data.groupby(f'{factor}_num')['value'].mean().sort_index()
                if not grouped.empty:
                    lbl = f'{method} ({line_factor}={int(lv)})' if lv == int(lv) else f'{method} ({line_factor}={lv})'
                    ax.plot(grouped.index, grouped.values, marker='o', linewidth=2, markersize=5, label=lbl, color=line_colors[line_index % len(line_colors)])
                line_index += 1
    else:
        for i, method in enumerate(methods):
            mdata = sub[sub['method'] == method]
            grouped = mdata.groupby(f'{factor}_num')['value'].mean().sort_index()
            if not grouped.empty:
                ax.plot(grouped.index, grouped.values, marker='o', linewidth=2, markersize=6, label=method, color=_PALETTE[i % len(_PALETTE)])
    ax.set_xlabel(factor)
    ax.set_ylabel('precision_at_recall_90')
    if line_factor is not None:
        ax.set_title(f'Sensitivity to {factor} (grouped by {line_factor})')
    else:
        ax.set_title(f'Sensitivity to {factor}')
    ax.legend(loc='best', fontsize=8)
    ax.grid(True, alpha=0.3)
    sns.despine()

def generate_figures() -> None:
    """Read results.csv from the workspace root and produce all publication-quality figures as PNGs in figures/."""
    df = _load_results()
    fig_dir = Path(_FIG_DIR)
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    _aggregate_fig(df, ax)
    fig.tight_layout()
    fig.savefig(fig_dir / 'comparison_bar.png', dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    _boxplot_fig(df, ax)
    fig.tight_layout()
    fig.savefig(fig_dir / 'boxplot_dispersion.png', dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    _sensitivity_fig(df, 'subspace_fraction', ax, line_factor='n_anomalies', methods_filter=['random_subspace_ensemble'])
    fig.tight_layout()
    fig.savefig(fig_dir / 'sensitivity_subspace_fraction.png', dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    _sensitivity_fig(df, 'n_anomalies', ax)
    fig.tight_layout()
    fig.savefig(fig_dir / 'sensitivity_n_anomalies.png', dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
