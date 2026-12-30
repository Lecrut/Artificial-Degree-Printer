"""Reads results.csv from the workspace root and produces all thesis figures in figures/."""
import os
import shutil
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from params import LABELS
_FIGURES_DIR = 'figures'
_DPI = 150

def _lbl(key: str) -> str:
    """Human-readable label from LABELS, falling back to key."""
    return LABELS.get(key, key.replace('_', ' '))

def _parse_setting(s: object) -> dict[str, str]:
    """Split a semicolon-delimited setting string into key-value pairs."""
    if pd.isna(s) or not s:
        return {}
    return dict((kv.split('=', 1) for kv in str(s).split(';') if '=' in kv))

def _has_values(df: pd.DataFrame) -> bool:
    """True when the value column has at least one positive number."""
    return df['value'].notna().any() and (df['value'] > 0).any()

def _make_bar_charts(df: pd.DataFrame) -> list[str]:
    """F1 by anomaly type grouped by severity, rssl vs zscore."""
    agg = df[(df['metric'] == 'f1') & df['setting'].notna() & (df['setting'] != '')]
    if not _has_values(agg):
        return []
    parsed = agg['setting'].apply(_parse_setting).apply(pd.Series)
    agg = agg.reset_index(drop=True).join(parsed)
    if 'anomaly_type' not in agg.columns or 'severity' not in agg.columns:
        return []
    agg = agg.dropna(subset=['anomaly_type', 'severity'])
    if agg.empty:
        return []
    methods = [m for m in agg['method'].unique() if m in ('rssl', 'zscore')]
    types = sorted(agg['anomaly_type'].unique())
    severities = sorted(agg['severity'].unique())
    n_sev = max(len(severities), 1)
    n_methods = max(len(methods), 1)
    fig_w = max(12, 2 * n_methods + 4)
    fig, axes = plt.subplots(1, n_sev, figsize=(fig_w, 5), sharey=True)
    axes = np.atleast_1d(axes)
    width = 0.35
    for ax_i, sev in enumerate(severities):
        ax = axes[ax_i]
        x = np.arange(len(types))
        for mi, method in enumerate(methods):
            vals = [agg[(agg['anomaly_type'] == t) & (agg['severity'] == sev) & (agg['method'] == method)]['value'].mean() for t in types]
            offset = (mi - (n_methods - 1) / 2) * width
            ax.bar(x + offset, vals, width, label=_lbl(method))
        ax.set_xticks(x)
        ax.set_xticklabels([_lbl(t) for t in types], rotation=45, ha='right')
        ax.set_xlabel(_lbl('anomaly_type'))
        if ax_i == 0:
            ax.set_ylabel(_lbl('f1'))
        ax.set_title(_lbl(f'severity_{sev}'))
        if ax_i == 0:
            ax.legend()
    fig.tight_layout()
    path = os.path.join(_FIGURES_DIR, 'f1_bar_chart.png')
    fig.savefig(path, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
    return [path]

def _make_boxplot(df: pd.DataFrame) -> list[str]:
    """Box-plots of per-run F1 for each method and anomaly type."""
    run = df[(df['metric'] == 'f1') & df['setting'].notna() & (df['setting'] != '')].copy()
    if run.empty:
        return []
    parsed = run['setting'].apply(_parse_setting).apply(pd.Series)
    run = run.reset_index(drop=True).join(parsed)
    if 'anomaly_type' not in run.columns:
        return []
    run = run.dropna(subset=['anomaly_type'])
    if run.empty:
        return []
    methods = [m for m in sorted(run['method'].unique()) if m in ('rssl', 'zscore')]
    types = sorted(run['anomaly_type'].unique())
    records = []
    for m in methods:
        for t in types:
            vals = run[(run['method'] == m) & (run['anomaly_type'] == t)]['value']
            vals = vals[vals.notna()]
            if not vals.empty:
                for v in vals:
                    records.append({'method': m, 'anomaly_type': _lbl(t), 'f1': v})
    plot_df = pd.DataFrame(records)
    if plot_df.empty:
        return []
    fig, ax = plt.subplots(figsize=(max(10, 2 * len(types)), 5))
    sns.boxplot(data=plot_df, x='anomaly_type', y='f1', hue='method', ax=ax, palette='Set1')
    ax.set_xlabel(_lbl('anomaly_type'))
    ax.set_ylabel(_lbl('f1'))
    ax.get_legend().set_title('')
    handles, labels = ax.get_legend_handles_labels()
    ax.legend(handles, [_lbl(l) for l in labels])
    fig.tight_layout()
    path = os.path.join(_FIGURES_DIR, 'f1_boxplot.png')
    fig.savefig(path, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
    return [path]

def _make_sensitivity_curves(df: pd.DataFrame) -> list[str]:
    """F1 vs each RSSL sensitivity parameter across settings."""
    paths: list[str] = []
    sens = df[(df['metric'] == 'f1') & df['setting'].notna() & (df['setting'] != '')].copy()
    if sens.empty:
        return []
    parsed = sens['setting'].apply(_parse_setting).apply(pd.Series)
    sens = sens.reset_index(drop=True).join(parsed)
    sens = sens.dropna(subset=['anomaly_type', 'severity'])
    if sens.empty:
        return []
    known_keys = {'anomaly_type', 'severity'}
    base_columns = {'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'}
    sensitivity_params = [c for c in sens.columns if c not in known_keys | base_columns]
    for param in sensitivity_params:
        subset = sens[sens['method'] == 'rssl'].copy()
        if subset.empty:
            continue
        grouped = subset.groupby(param)['value'].mean().reset_index()
        grouped = grouped.sort_values(param)
        if not _has_values(grouped):
            continue
        fig, ax = plt.subplots(figsize=(7, 4))
        ax.plot(grouped[param], grouped['value'], marker='o')
        ax.set_xlabel(_lbl(param))
        ax.set_ylabel(_lbl('f1'))
        fig.tight_layout()
        path = os.path.join(_FIGURES_DIR, f'sensitivity_{param}.png')
        fig.savefig(path, dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
        paths.append(path)
    return paths

def _make_heatmaps(df: pd.DataFrame) -> list[str]:
    """F1 heatmaps per method indexed by anomaly type and severity, with human-readable labels."""
    paths: list[str] = []
    hm = df[(df['metric'] == 'f1') & df['setting'].notna() & (df['setting'] != '')]
    if hm.empty:
        return []
    parsed = hm['setting'].apply(_parse_setting).apply(pd.Series)
    hm = hm.reset_index(drop=True).join(parsed)
    if 'anomaly_type' not in hm.columns or 'severity' not in hm.columns:
        return []
    hm = hm.dropna(subset=['anomaly_type', 'severity'])
    if hm.empty:
        return []
    for method in ['rssl', 'zscore']:
        subset = hm[hm['method'] == method]
        if subset.empty:
            continue
        pivot = subset.pivot_table(index='anomaly_type', columns='severity', values='value', aggfunc='mean')
        if pivot.empty or not pivot.notna().any().any():
            continue
        pivot.index = [_lbl(v) for v in pivot.index]
        pivot.columns = [_lbl(v) for v in pivot.columns]
        fig, ax = plt.subplots(figsize=(max(8, len(pivot.columns) * 1.5), max(5, len(pivot.index) * 0.8)))
        sns.heatmap(pivot, annot=True, fmt='.3f', cmap='YlOrRd', ax=ax)
        ax.set_xlabel(_lbl('severity'))
        ax.set_ylabel(_lbl('anomaly_type'))
        fig.tight_layout()
        path = os.path.join(_FIGURES_DIR, f'heatmap_{method}.png')
        fig.savefig(path, dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
        paths.append(path)
    return paths

def create_figures() -> None:
    """Read results.csv and produce all thesis figures in figures/."""
    csv_path = 'results.csv'
    if not os.path.isfile(csv_path):
        raise FileNotFoundError(f'{csv_path} not found in the workspace root')
    df = pd.read_csv(csv_path)
    for col in ('method', 'metric', 'value'):
        if col not in df.columns:
            raise ValueError(f"results.csv is missing required column '{col}'")
    expected_methods = {'rssl', 'zscore'}
    expected_metrics = {'precision', 'recall', 'f1'}
    present_methods = set(df['method'].unique())
    present_metrics = set(df['metric'].unique())
    if not expected_methods.issubset(present_methods):
        raise ValueError(f'Missing expected methods: {expected_methods - present_methods}')
    if not expected_metrics.issubset(present_metrics):
        raise ValueError(f'Missing expected metrics: {expected_metrics - present_metrics}')
    if os.path.isdir(_FIGURES_DIR):
        shutil.rmtree(_FIGURES_DIR)
    os.makedirs(_FIGURES_DIR)
    all_paths: list[str] = []
    all_paths.extend(_make_bar_charts(df))
    all_paths.extend(_make_boxplot(df))
    all_paths.extend(_make_sensitivity_curves(df))
    all_paths.extend(_make_heatmaps(df))
    all_paths = [p for p in all_paths if os.path.isfile(p)]
    if not os.listdir(_FIGURES_DIR):
        shutil.rmtree(_FIGURES_DIR)
