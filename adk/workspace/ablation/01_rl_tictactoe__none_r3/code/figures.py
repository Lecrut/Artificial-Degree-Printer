"""Reads results.csv and produces all thesis figures (win-rate comparison, outcome breakdown, training win rate by schedule) into the figures/ directory."""
import os
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

import parameters

RESULTS_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'
_FIG_DPI: int = 150
_CONFIDENCE_LEVEL: float = 0.95


def create_figures() -> None:
    """Read results.csv and write PNG figures into figures/ directory."""
    results_path = Path(RESULTS_PATH)
    if not results_path.exists():
        return
    df = pd.read_csv(RESULTS_PATH)
    if df.empty:
        return
    if 'setting' in df.columns:
        agg = df[
            df['setting'].isna()
            | (df['setting'].astype(str).str.strip().isin(['', 'nan']))
        ].copy()
    else:
        agg = df.copy()
    if agg.empty:
        return
    agg['method_label'] = agg['method'].apply(
        lambda m: parameters.LABELS.get(m, m.replace('_', ' '))
    )
    sns.set_theme(style='whitegrid')
    os.makedirs(FIGURES_DIR, exist_ok=True)
    _create_win_rate_comparison(agg)
    _create_outcome_rates(agg)
    _create_training_win_rate(agg)


def _ci_half_width(std_dev: float, n_runs: float) -> float:
    """Compute 95 % confidence-interval half-width via the t-distribution."""
    if n_runs <= 1 or np.isnan(std_dev) or std_dev == 0:
        return 0.0
    n = int(round(n_runs))
    if n <= 1:
        return 0.0
    t_crit = float(
        stats.t.ppf(1.0 - (1.0 - _CONFIDENCE_LEVEL) / 2.0, df=n - 1)
    )
    return t_crit * float(std_dev) / np.sqrt(n)


def _has_nonzero(subset: pd.DataFrame) -> bool:
    """Return True when the subset contains at least one non-zero value."""
    return bool(
        pd.to_numeric(subset['value'], errors='coerce').fillna(0).abs().sum() > 0
    )


def _create_win_rate_comparison(agg: pd.DataFrame) -> None:
    """Create win_rate_comparison.png with 95 % CI error bars."""
    subset = agg[agg['metric'] == 'win_rate']
    if subset.empty:
        return
    if not _has_nonzero(subset):
        return
    methods = subset['method_label'].tolist()
    values = subset['value'].tolist()
    errs = [
        _ci_half_width(row.get('std_dev', 0.0), row.get('n_runs', 1.0))
        for _, row in subset.iterrows()
    ]
    fig, ax = plt.subplots()
    x = np.arange(len(methods))
    ax.bar(x, values, yerr=errs, capsize=5)
    ax.set_xticks(x)
    ax.set_xticklabels(methods)
    ax.set_ylabel(parameters.LABELS.get('win_rate', 'win_rate'))
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURES_DIR, 'win_rate_comparison.png'),
        dpi=_FIG_DPI,
        bbox_inches='tight',
    )
    plt.close(fig)


def _create_outcome_rates(agg: pd.DataFrame) -> None:
    """Create outcome_rates.png with grouped bars for win/draw/loss rates."""
    outcome_metrics = ['win_rate', 'draw_rate', 'loss_rate']
    subset = agg[agg['metric'].isin(outcome_metrics)]
    if subset.empty:
        return
    if not _has_nonzero(subset):
        return
    methods = sorted(subset['method'].unique())
    x = np.arange(len(methods))
    width = 0.25
    has_legend = False
    fig, ax = plt.subplots()
    for i, metric in enumerate(outcome_metrics):
        metric_data = (
            subset[subset['metric'] == metric]
            .set_index('method')
            .reindex(methods)
        )
        if metric_data.empty:
            continue
        values = metric_data['value'].fillna(0.0).tolist()
        errs = [
            _ci_half_width(row.get('std_dev', 0.0), row.get('n_runs', 1.0))
            for _, row in metric_data.iterrows()
        ]
        label = parameters.LABELS.get(metric, metric.replace('_', ' '))
        ax.bar(
            x + (i - 1) * width,
            values,
            width,
            yerr=errs,
            capsize=3,
            label=label,
        )
        has_legend = True
    ax.set_xticks(x)
    ax.set_xticklabels(
        [parameters.LABELS.get(m, m.replace('_', ' ')) for m in methods]
    )
    if has_legend:
        ax.legend()
    ax.set_ylabel(parameters.LABELS.get('rate', 'Rate'))
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURES_DIR, 'outcome_rates.png'),
        dpi=_FIG_DPI,
        bbox_inches='tight',
    )
    plt.close(fig)


def _create_training_win_rate(agg: pd.DataFrame) -> None:
    """Create training_win_rate.png with 95 % CI error bars."""
    subset = agg[agg['metric'] == 'training_win_rate']
    if subset.empty:
        return
    if not _has_nonzero(subset):
        return
    methods = subset['method_label'].tolist()
    values = subset['value'].tolist()
    errs = [
        _ci_half_width(row.get('std_dev', 0.0), row.get('n_runs', 1.0))
        for _, row in subset.iterrows()
    ]
    fig, ax = plt.subplots()
    x = np.arange(len(methods))
    ax.bar(x, values, yerr=errs, capsize=5)
    ax.set_xticks(x)
    ax.set_xticklabels(methods)
    ax.set_ylabel(
        parameters.LABELS.get('training_win_rate', 'training_win_rate')
    )
    fig.tight_layout()
    fig.savefig(
        os.path.join(FIGURES_DIR, 'training_win_rate.png'),
        dpi=_FIG_DPI,
        bbox_inches='tight',
    )
    plt.close(fig)
