"""Reads results.csv and generates publication-quality figures in figures/ showing win rates, convergence behaviour, and hyperparameter interaction effects for Q-Learning and random-agent methods."""
import os
import logging
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from parameters import EPSILON_VALUES, ALPHA_VALUES, HIGH_WIN_THRESHOLD, LOW_WIN_THRESHOLD, N_EVAL_GAMES, TRAINING_EPISODES
FIGURES_DIR: str = 'figures'
RESULTS_FILE: str = 'results.csv'
FIG_DPI: int = 150
_REPRESENTATIVE_CONFIGS: int = 5
_SMOOTHING_DIVISOR: int = 20
_logger = logging.getLogger(__name__)
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0

def create_figures() -> None:
    """Reads results.csv and generates publication-quality PNG figures into figures/."""
    if not os.path.exists(RESULTS_FILE):
        _logger.warning("Results file '%s' not found; skipping figure generation.", RESULTS_FILE)
        return
    df = pd.read_csv(RESULTS_FILE)
    if df.empty or 'method' not in df.columns or 'metric' not in df.columns:
        _logger.warning('Results file is empty or malformed; skipping figure generation.')
        return
    ql_df = df[df['method'].str.contains('q_learning', case=False, na=False)]
    if ql_df.empty:
        _logger.warning('No q_learning rows found in results; skipping figure generation.')
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    _plot_win_rate_comparison(df)
    _plot_hyperparameter_heatmap(ql_df)
    _plot_epsilon_effect(ql_df)
    _plot_alpha_effect(ql_df)
    _plot_convergence_example(df)
    plt.close('all')

def _plot_win_rate_comparison(df: pd.DataFrame) -> None:
    """Grouped bar chart of win_rate by method with error bars."""
    wr = df[df['metric'] == 'win_rate'].copy()
    if wr.empty:
        return
    agg = wr.groupby('method')['value'].agg(['mean', 'std']).reset_index()
    agg['std'] = agg['std'].fillna(0.0)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    methods = agg['method'].tolist()
    means = agg['mean'].tolist()
    stds = agg['std'].tolist()
    x = np.arange(len(methods))
    ax.bar(x, means, yerr=stds, capsize=5, color=sns.color_palette('husl', len(methods)), edgecolor='black', linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(methods, fontsize=11)
    ax.set_ylabel('Win Rate', fontsize=12)
    title = 'Win Rate Comparison: Q-Learning vs Random Agent'
    title += f'\n(N={N_EVAL_GAMES} eval games)' if N_EVAL_GAMES else ''
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_ylim(0, 1.05)
    ax.axhline(y=HIGH_WIN_THRESHOLD, color='green', linestyle='--', linewidth=1, label=f'High threshold ({HIGH_WIN_THRESHOLD})')
    ax.axhline(y=LOW_WIN_THRESHOLD, color='orange', linestyle='--', linewidth=1, label=f'Low threshold ({LOW_WIN_THRESHOLD})')
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'win_rate_comparison.png'), dpi=FIG_DPI)
    plt.close(fig)

def _plot_hyperparameter_heatmap(ql_df: pd.DataFrame) -> None:
    """Heatmap of mean win_rate across epsilon x alpha grid for q_learning."""
    wr = ql_df[(ql_df['metric'] == 'win_rate') & ql_df['setting'].notna()].copy()
    if wr.empty:
        return

    def _extract_eps(s: str) -> float:
        for part in s.split(';'):
            kv = part.strip().split('=')
            if len(kv) == 2 and kv[0].strip() == 'epsilon':
                return float(kv[1].strip())
        return np.nan

    def _extract_alpha(s: str) -> float:
        for part in s.split(';'):
            kv = part.strip().split('=')
            if len(kv) == 2 and kv[0].strip() == 'alpha':
                return float(kv[1].strip())
        return np.nan
    try:
        wr['epsilon'] = wr['setting'].apply(_extract_eps)
        wr['alpha'] = wr['setting'].apply(_extract_alpha)
    except (ValueError, TypeError) as exc:
        _logger.warning('Failed to parse epsilon/alpha from setting strings: %s', exc)
        return
    wr = wr.dropna(subset=['epsilon', 'alpha'])
    if wr.empty:
        return
    pivot = wr.groupby(['epsilon', 'alpha'])['value'].mean().unstack(fill_value=np.nan)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.heatmap(pivot, annot=True, fmt='.2f', cmap='YlOrRd', ax=ax, vmin=0, vmax=1, xticklabels=[str(a) for a in pivot.columns], yticklabels=[str(e) for e in pivot.index])
    ax.set_xlabel('Alpha (learning rate)', fontsize=12)
    ax.set_ylabel('Epsilon (exploration rate)', fontsize=12)
    title = 'Q-Learning Win Rate: Epsilon x Alpha Grid'
    title += f'\n(Epsilon: {EPSILON_VALUES}, Alpha: {ALPHA_VALUES})'
    ax.set_title(title, fontsize=13, fontweight='bold')
    threshold_text = f'Thresholds: High={HIGH_WIN_THRESHOLD}, Low={LOW_WIN_THRESHOLD}'
    ax.set_title(ax.get_title() + f'\n{threshold_text}', fontsize=11)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'hyperparameter_heatmap.png'), dpi=FIG_DPI)
    plt.close(fig)

def _plot_epsilon_effect(ql_df: pd.DataFrame) -> None:
    """Line plot of mean win_rate vs epsilon for each alpha value (q_learning only)."""
    wr = ql_df[(ql_df['metric'] == 'win_rate') & ql_df['setting'].notna()].copy()
    if wr.empty:
        return

    def _extract_eps(s: str) -> float:
        for part in s.split(';'):
            kv = part.strip().split('=')
            if len(kv) == 2 and kv[0].strip() == 'epsilon':
                return float(kv[1].strip())
        return np.nan

    def _extract_alpha(s: str) -> float:
        for part in s.split(';'):
            kv = part.strip().split('=')
            if len(kv) == 2 and kv[0].strip() == 'alpha':
                return float(kv[1].strip())
        return np.nan
    try:
        wr['epsilon'] = wr['setting'].apply(_extract_eps)
        wr['alpha'] = wr['setting'].apply(_extract_alpha)
    except (ValueError, TypeError) as exc:
        _logger.warning('Failed to parse epsilon/alpha from setting strings: %s', exc)
        return
    wr = wr.dropna(subset=['epsilon', 'alpha'])
    if wr.empty:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for alpha_val in sorted(wr['alpha'].unique()):
        subset = wr[wr['alpha'] == alpha_val]
        grouped = subset.groupby('epsilon')['value'].agg(['mean', 'std']).reset_index()
        grouped['std'] = grouped['std'].fillna(0.0)
        ax.errorbar(grouped['epsilon'], grouped['mean'], yerr=grouped['std'], marker='o', capsize=4, label=f'alpha={alpha_val}')
    ax.set_xlabel('Epsilon', fontsize=12)
    ax.set_ylabel('Mean Win Rate', fontsize=12)
    title = 'Effect of Epsilon on Win Rate (by Alpha)'
    title += f'\n(Epsilon values: {EPSILON_VALUES})'
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_ylim(0, 1.05)
    ax.axhline(y=HIGH_WIN_THRESHOLD, color='green', linestyle='--', linewidth=0.8, alpha=0.7)
    ax.axhline(y=LOW_WIN_THRESHOLD, color='orange', linestyle='--', linewidth=0.8, alpha=0.7)
    ax.legend(title='Alpha', fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'epsilon_effect.png'), dpi=FIG_DPI)
    plt.close(fig)

def _plot_alpha_effect(ql_df: pd.DataFrame) -> None:
    """Line plot of mean win_rate vs alpha for each epsilon value (q_learning only)."""
    wr = ql_df[(ql_df['metric'] == 'win_rate') & ql_df['setting'].notna()].copy()
    if wr.empty:
        return

    def _extract_eps(s: str) -> float:
        for part in s.split(';'):
            kv = part.strip().split('=')
            if len(kv) == 2 and kv[0].strip() == 'epsilon':
                return float(kv[1].strip())
        return np.nan

    def _extract_alpha(s: str) -> float:
        for part in s.split(';'):
            kv = part.strip().split('=')
            if len(kv) == 2 and kv[0].strip() == 'alpha':
                return float(kv[1].strip())
        return np.nan
    try:
        wr['epsilon'] = wr['setting'].apply(_extract_eps)
        wr['alpha'] = wr['setting'].apply(_extract_alpha)
    except (ValueError, TypeError) as exc:
        _logger.warning('Failed to parse epsilon/alpha from setting strings: %s', exc)
        return
    wr = wr.dropna(subset=['epsilon', 'alpha'])
    if wr.empty:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for eps_val in sorted(wr['epsilon'].unique()):
        subset = wr[wr['epsilon'] == eps_val]
        grouped = subset.groupby('alpha')['value'].agg(['mean', 'std']).reset_index()
        grouped['std'] = grouped['std'].fillna(0.0)
        ax.errorbar(grouped['alpha'], grouped['mean'], yerr=grouped['std'], marker='s', capsize=4, label=f'epsilon={eps_val}')
    ax.set_xlabel('Alpha (learning rate)', fontsize=12)
    ax.set_ylabel('Mean Win Rate', fontsize=12)
    title = 'Effect of Alpha on Win Rate (by Epsilon)'
    title += f'\n(Alpha values: {ALPHA_VALUES})'
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.set_ylim(0, 1.05)
    ax.axhline(y=HIGH_WIN_THRESHOLD, color='green', linestyle='--', linewidth=0.8, alpha=0.7)
    ax.axhline(y=LOW_WIN_THRESHOLD, color='orange', linestyle='--', linewidth=0.8, alpha=0.7)
    ax.legend(title='Epsilon', fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'alpha_effect.png'), dpi=FIG_DPI)
    plt.close(fig)

def _plot_convergence_example(df: pd.DataFrame) -> None:
    """Line plot of mean training reward per episode for representative q_learning configs."""
    conv = df[(df['metric'] == 'avg_reward') & df['setting'].notna()].copy()
    if conv.empty:
        _logger.warning('No avg_reward rows with per-episode settings found; skipping convergence plot.')
        return
    ql_conv = conv[conv['method'].str.contains('q_learning', case=False, na=False)]
    if ql_conv.empty:
        return
    configs = ql_conv['setting'].unique()[:_REPRESENTATIVE_CONFIGS]
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    plotted = 0
    for cfg in configs:
        subset = ql_conv[ql_conv['setting'] == cfg]
        values = subset['value'].values
        if len(values) == 0:
            continue
        episodes = np.arange(1, len(values) + 1)
        window = max(1, len(episodes) // _SMOOTHING_DIVISOR)
        smoothed = pd.Series(values).rolling(window=window, min_periods=1).mean().values
        ax.plot(episodes, smoothed, label=f'{cfg}', alpha=0.8)
        plotted += 1
    if plotted == 0:
        plt.close(fig)
        return
    ax.set_xlabel('Episode', fontsize=12)
    ax.set_ylabel('Mean Reward (smoothed)', fontsize=12)
    title = 'Training Convergence: Representative Configurations'
    title += f'\n(TRAINING_EPISODES={TRAINING_EPISODES}, {_REPRESENTATIVE_CONFIGS} configs shown)'
    ax.set_title(title, fontsize=13, fontweight='bold')
    ax.legend(fontsize=9)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'convergence_example.png'), dpi=FIG_DPI)
    plt.close(fig)
