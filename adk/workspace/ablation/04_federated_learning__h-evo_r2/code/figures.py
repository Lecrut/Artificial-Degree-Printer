"""Reads results.csv from the workspace root and produces publication-quality figures into figures/: bar charts of final test accuracy with standard deviation across heterogeneity levels, and grouped comparison bar charts per alpha level."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from fl_parameters import LABELS, METHOD_NAMES, ALPHA_LEVELS
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_BAR_WIDTH: float = 0.25
_VALUE_OFFSET: float = 0.01
_DPI: int = 150

def _label(name: str) -> str:
    """Return a human-readable label, falling back to underscore replacement."""
    return LABELS.get(name, name.replace('_', ' '))

def _bar_chart_final_accuracy(df: pd.DataFrame, figures_dir: str) -> None:
    """Grouped bar chart of final test accuracy per method per alpha level, with error bars representing standard deviation across heterogeneity (alpha) levels for each method."""
    acc_df = df[df['metric'] == 'test_accuracy'].copy()
    if acc_df.empty:
        return

    def _extract_alpha(s: str) -> float:
        for part in str(s).split(';'):
            key, _, val = part.partition('=')
            if key.strip() == 'alpha':
                return float(val.strip())
        return np.nan
    per_alpha = pd.DataFrame()
    if 'setting' in acc_df.columns:
        has_setting = acc_df['setting'].notna() & (acc_df['setting'] != '')
        pa = acc_df[has_setting].copy()
        if not pa.empty:
            pa['alpha'] = pa['setting'].apply(_extract_alpha)
            pa = pa.dropna(subset=['alpha'])
        per_alpha = pa

    def _safe_std(data: pd.DataFrame) -> float:
        if 'std_dev' in data.columns and data['std_dev'].notna().any():
            std = float(data['std_dev'].mean())
            if not np.isnan(std):
                return std
        return 0.0
    methods = [m for m in METHOD_NAMES if m in acc_df['method'].unique()]
    if not methods:
        return
    if not per_alpha.empty:
        alphas = sorted(per_alpha['alpha'].unique())
        x = np.arange(len(alphas))
        total_width = _BAR_WIDTH * len(methods) + 0.05 * (len(methods) - 1)
        start = -total_width / 2.0
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        method_across_alpha_std: dict[str, float] = {}
        for method in methods:
            all_vals = per_alpha[per_alpha['method'] == method]['value']
            if len(all_vals) > 1:
                s = float(all_vals.std())
                method_across_alpha_std[method] = s if not np.isnan(s) else 0.0
            else:
                method_across_alpha_std[method] = 0.0
        for i, method in enumerate(methods):
            means: list[float] = []
            stds: list[float] = []
            for a in alphas:
                subset = per_alpha[(per_alpha['method'] == method) & (per_alpha['alpha'] == a)]
                if subset.empty:
                    means.append(0.0)
                    stds.append(0.0)
                else:
                    means.append(float(subset['value'].mean()))
                    stds.append(_safe_std(subset))
            yerr = [method_across_alpha_std[method]] * len(alphas)
            offset = start + i * (_BAR_WIDTH + 0.05)
            ax.bar(x + offset, means, _BAR_WIDTH, yerr=yerr, label=_label(method), capsize=4)
        ax.set_xlabel(_label('alpha'))
        ax.set_ylabel(_label('test_accuracy'))
        ax.set_xticks(x)
        ax.set_xticklabels([f'{a}' for a in alphas])
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(figures_dir, 'bar_chart_final_accuracy.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
    else:
        agg_mask = ~acc_df['setting'].notna() | (acc_df['setting'] == '') if 'setting' in acc_df.columns else pd.Series(True, index=acc_df.index)
        agg_df = acc_df[agg_mask]
        if agg_df.empty:
            agg_df = acc_df.groupby(['method', 'metric'], observed=True).agg(value=('value', 'mean'), std_dev=('value', 'std')).reset_index()
        agg_methods = [m for m in METHOD_NAMES if m in agg_df['method'].unique()]
        if not agg_methods:
            return
        means = []
        stds = []
        for method in agg_methods:
            m_rows = agg_df[agg_df['method'] == method]
            means.append(float(m_rows['value'].mean()))
            stds.append(_safe_std(m_rows))
        x = np.arange(len(agg_methods))
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        ax.bar(x, means, 0.4, yerr=stds, capsize=4)
        for i, (mean, std) in enumerate(zip(means, stds)):
            ax.text(x[i], mean + std + _VALUE_OFFSET, f'{mean:.4f}', ha='center', va='bottom', fontsize=9)
        ax.set_xticks(x)
        ax.set_xticklabels([_label(m) for m in agg_methods])
        ax.set_ylabel(_label('test_accuracy'))
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(figures_dir, 'bar_chart_final_accuracy.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)

def _comparison_figures(df: pd.DataFrame, alphas: list[float], figures_dir: str) -> None:
    """Side-by-side bar charts comparing all methods for each alpha level."""
    acc_df = df[df['metric'] == 'test_accuracy'].copy()
    if acc_df.empty:
        return
    if 'setting' not in acc_df.columns:
        return
    acc_df = acc_df[acc_df['setting'].notna() & (acc_df['setting'] != '')]
    if acc_df.empty:
        return

    def _extract_alpha(s: str) -> float:
        for part in str(s).split(';'):
            key, _, val = part.partition('=')
            if key.strip() == 'alpha':
                return float(val.strip())
        return np.nan
    acc_df['alpha'] = acc_df['setting'].apply(_extract_alpha)
    acc_df = acc_df.dropna(subset=['alpha'])
    methods = [m for m in METHOD_NAMES if m in acc_df['method'].unique()]
    if not methods:
        return
    for alpha in alphas:
        alpha_data = acc_df[acc_df['alpha'] == alpha]
        if alpha_data.empty:
            continue
        means: list[float] = []
        stds: list[float] = []
        labels: list[str] = []
        for method in methods:
            m_data = alpha_data[alpha_data['method'] == method]
            if m_data.empty:
                means.append(0.0)
                stds.append(0.0)
            else:
                means.append(float(m_data['value'].mean()))
                if 'std_dev' in m_data.columns and m_data['std_dev'].notna().any():
                    std = float(m_data['std_dev'].mean())
                    stds.append(std if not np.isnan(std) else 0.0)
                else:
                    stds.append(0.0)
            labels.append(_label(method))
        if not any((v > 0 for v in means)):
            continue
        x = np.arange(len(methods))
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        ax.bar(x, means, 0.4, yerr=stds, capsize=4)
        for i, (mean, std) in enumerate(zip(means, stds)):
            ax.text(x[i], mean + std + _VALUE_OFFSET, f'{mean:.4f}', ha='center', va='bottom', fontsize=9)
        ax.set_xticks(x)
        ax.set_xticklabels(labels)
        ax.set_xlabel(_label('alpha'))
        ax.set_ylabel(_label('test_accuracy'))
        fig.tight_layout()
        alpha_str = str(alpha).replace('.', '_')
        fig.savefig(os.path.join(figures_dir, f'comparison_{alpha_str}.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)

def create_figures() -> None:
    """Read results.csv and produce publication-quality figures into figures/."""
    if not os.path.exists('results.csv'):
        raise FileNotFoundError('results.csv not found in workspace root')
    df = pd.read_csv('results.csv')
    os.makedirs('figures', exist_ok=True)
    _bar_chart_final_accuracy(df, 'figures')
    _comparison_figures(df, ALPHA_LEVELS, 'figures')
