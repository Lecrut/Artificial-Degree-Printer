"""Reads results.csv from the workspace root and writes convergence-curve and bar-chart figures into the figures/ directory."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import seaborn as sns
from parameters import LABELS
_RESULTS_PATH: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_FIG_WIDTH: float = 7.0
_FIG_HEIGHT: float = 4.5
_METRIC_WIN_RATE: str = 'win_rate'
_SETTING_SEP: str = ';'
_SETTING_KV_SEP: str = '='
_EPS_KEY: str = 'epsilon_initial'
_DECAY_KEY: str = 'decay_schedule'
_METHOD_FIXED: str = 'fixed_epsilon'
_METHOD_DECAYING: str = 'decaying_epsilon'

def _label(name: str) -> str:
    """Returns the thesis-language label for *name*, falling back to a humanised form."""
    return LABELS.get(name, name.replace('_', ' '))

def create_figures() -> None:
    """Reads results.csv and writes convergence_curves.png and bar_chart_comparison.png into figures/."""
    if not os.path.isfile(_RESULTS_PATH):
        return
    try:
        df = pd.read_csv(_RESULTS_PATH)
    except Exception:
        return
    if df.empty:
        return
    required_cols = {'method', 'metric', 'value'}
    if not required_cols.issubset(df.columns):
        return
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    _plot_convergence_curves(df)
    _plot_bar_chart(df)

def _plot_convergence_curves(df: pd.DataFrame) -> None:
    """Creates convergence_curves.png showing win_rate over training episodes per configuration."""
    mask = df['metric'] == _METRIC_WIN_RATE
    win_df = df[mask].copy()
    if win_df.empty:
        return
    has_episode_col = 'episode' in win_df.columns
    if 'setting' in win_df.columns:
        specific = win_df[win_df['setting'].notna() & (win_df['setting'] != '')].copy()
    else:
        specific = win_df[win_df['method'].notna()].copy()
    if specific.empty:
        return

    def _parse_episode(row: pd.Series) -> int | None:
        if has_episode_col:
            try:
                return int(row['episode'])
            except (ValueError, TypeError):
                pass
        setting_str = str(row.get('setting', ''))
        for kv in setting_str.split(_SETTING_SEP):
            if _SETTING_KV_SEP in kv:
                k, v = kv.split(_SETTING_KV_SEP, 1)
                if k.strip() == 'episode':
                    try:
                        return int(v.strip())
                    except (ValueError, TypeError):
                        pass
        return None

    def _config_label(row: pd.Series) -> str:
        setting_str = str(row.get('setting', ''))
        parts: dict[str, str] = {}
        for kv in setting_str.split(_SETTING_SEP):
            if _SETTING_KV_SEP in kv:
                k, v = kv.split(_SETTING_KV_SEP, 1)
                parts[k.strip()] = v.strip()
        decay = parts.get(_DECAY_KEY, '')
        eps = parts.get(_EPS_KEY, '')
        decay_label = _label(decay) if decay else ''
        eps_label = f'{_label(_EPS_KEY)}: {eps}' if eps else ''
        return f'{decay_label}, {eps_label}'.strip(', ')
    specific['_episode'] = specific.apply(_parse_episode, axis=1)
    has_episodes = specific['_episode'].notna().any()
    specific['config_label'] = specific.apply(_config_label, axis=1)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    plotted = False
    methods = specific['config_label'].unique()
    for config in sorted(methods):
        subset = specific[specific['config_label'] == config].copy()
        if has_episodes and subset['_episode'].notna().any():
            subset = subset[subset['_episode'].notna()].sort_values('_episode')
            x = subset['_episode'].astype(float).values
            values = subset['value'].astype(float).values
            std_devs = subset['std_dev'].astype(float).values if 'std_dev' in subset.columns else None
        else:
            subset = subset.sort_values('n_runs') if 'n_runs' in subset.columns else subset
            x = np.arange(len(subset)).astype(float)
            values = subset['value'].astype(float).values
            std_devs = subset['std_dev'].astype(float).values if 'std_dev' in subset.columns else None
        n = len(values)
        if n == 0 or np.all(values == 0):
            continue
        ax.plot(x, values, marker='o', label=config)
        if std_devs is not None:
            ax.fill_between(x, values - std_devs, values + std_devs, alpha=0.2)
        plotted = True
    if not plotted:
        plt.close(fig)
        return
    if has_episodes:
        ax.set_xlabel(_label('episode') if 'episode' in LABELS else 'Trening episode')
    else:
        ax.set_xlabel(_label('setting'))
    ax.set_ylabel(_label(_METRIC_WIN_RATE))
    ax.set_ylim(0, 1)
    ax.legend(fontsize=8)
    fig.savefig(os.path.join(_FIGURES_DIR, 'convergence_curves.png'), bbox_inches='tight')
    plt.close(fig)

def _plot_bar_chart(df: pd.DataFrame) -> None:
    """Creates bar_chart_comparison.png showing final converged win_rate per method."""
    mask = df['metric'] == _METRIC_WIN_RATE
    win_df = df[mask].copy()
    if win_df.empty:
        return
    if 'setting' in win_df.columns:
        agg = win_df[win_df['setting'].isna() | (win_df['setting'] == '')].copy()
    else:
        agg = win_df.copy()
    if agg.empty:
        agg = win_df.copy()
    method_order: list[str] = []
    for m in [_METHOD_FIXED, _METHOD_DECAYING]:
        if m in agg['method'].values:
            method_order.append(m)
    for m in sorted(agg['method'].unique()):
        if m not in method_order:
            method_order.append(m)
    if not method_order:
        return
    agg['method'] = pd.Categorical(agg['method'], categories=method_order, ordered=True)
    agg = agg.sort_values('method')
    values = agg['value'].astype(float)
    if np.all(values == 0):
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    labels = [_label(m) for m in method_order]
    bar_values = values.values
    bar_labels = [labels[i] for i in range(len(method_order))]
    x = np.arange(len(bar_values))
    ax.bar(x, bar_values, color=sns.color_palette('husl', len(bar_values)))
    if 'std_dev' in agg.columns:
        std_devs = agg['std_dev'].astype(float).values
        std_plot = np.where(np.isnan(std_devs), 0.0, std_devs)
        ax.errorbar(x, bar_values, yerr=std_plot, fmt='none', capsize=5, color='black', linewidth=1.5)
    ax.set_xticks(x)
    ax.set_xticklabels(bar_labels)
    ax.set_ylabel(_label(_METRIC_WIN_RATE))
    ax.set_ylim(0, 1)
    fig.savefig(os.path.join(_FIGURES_DIR, 'bar_chart_comparison.png'), bbox_inches='tight')
    plt.close(fig)
