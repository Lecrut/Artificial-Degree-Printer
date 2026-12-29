"""Reads results.csv from the workspace root and generates publication-quality figures
(convergence curves, accuracy-vs-heterogeneity bar charts) saved into the figures/ directory."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from parameters import LABELS, MU_LEVELS, ALPHA_LEVELS, STRAGGLER_FRACTION
_FIG_WIDTH: float = 6.0
_FIG_HEIGHT: float = 4.0
_DPI: int = 300
_RESULTS_PATH: str = 'results.csv'
_FIGURES_DIR: str = 'figures'

def _parse_setting(s: str) -> dict[str, str]:
    """Parse semicolon-delimited key=value string into a dict."""
    if not isinstance(s, str) or not s.strip():
        return {}
    parts: dict[str, str] = {}
    for token in s.split(';'):
        token = token.strip()
        if '=' in token:
            k, v = token.split('=', 1)
            parts[k.strip()] = v.strip()
    return parts

def create_plots() -> None:
    """Reads results.csv, generates publication-quality figures into figures/."""
    if not os.path.isfile(_RESULTS_PATH):
        raise FileNotFoundError(f"'{_RESULTS_PATH}' not found in the working directory.")
    df = pd.read_csv(_RESULTS_PATH)
    if df.empty:
        print(f"Warning: '{_RESULTS_PATH}' is empty. No plots generated.")
        return
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    palette = sns.color_palette('colorblind')
    agg = df[df['setting'].isna() | (df['setting'].astype(str).str.strip() == '')]
    acc_agg = agg[agg['metric'] == 'test_accuracy']
    if not acc_agg.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        methods = acc_agg['method'].tolist()
        values = acc_agg['value'].tolist()
        errors = acc_agg['std_dev'].fillna(0.0).tolist()
        method_labels = [LABELS.get(m, m.replace('_', ' ')) for m in methods]
        x_pos = np.arange(len(methods))
        color = palette[0]
        ax.errorbar(x_pos, values, yerr=errors, fmt='-o', capsize=5, marker='o', linestyle='-', linewidth=2, color=color)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(method_labels)
        ax.set_ylabel(LABELS.get('test_accuracy', 'Test accuracy'))
        ax.set_xlabel(LABELS.get('method', 'Method'))
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'convergence_test_accuracy.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
    detail = df[(df['metric'] == 'test_accuracy') & df['setting'].notna()].copy()
    detail['setting_dict'] = detail['setting'].apply(_parse_setting)
    detail['alpha'] = detail['setting_dict'].apply(lambda d: float(d.get('alpha', 0)) if d else 0)
    alpha_rows = detail[detail['alpha'] > 0]
    if not alpha_rows.empty:
        alpha_values = sorted(alpha_rows['alpha'].unique())
        methods_in = alpha_rows['method'].unique()
        n_methods = len(methods_in)
        bar_width = 0.8 / max(n_methods, 1)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for i, method in enumerate(methods_in):
            mdf = alpha_rows[alpha_rows['method'] == method]
            means = [mdf[mdf['alpha'] == a]['value'].mean() if not mdf[mdf['alpha'] == a].empty else 0 for a in alpha_values]
            errs = [mdf[mdf['alpha'] == a]['std_dev'].mean() if not mdf[mdf['alpha'] == a].empty else 0 for a in alpha_values]
            positions = np.arange(len(alpha_values)) + i * bar_width
            ax.bar(positions, means, bar_width * 0.9, yerr=errs, capsize=3, label=LABELS.get(method, method.replace('_', ' ')), edgecolor='black', linewidth=0.5)
        ax.set_xticks(np.arange(len(alpha_values)) + bar_width * (n_methods - 1) / 2)
        ax.set_xticklabels([f'{a:g}' for a in alpha_values])
        ax.set_xlabel(LABELS.get('alpha', 'Dirichlet concentration (alpha)'))
        ax.set_ylabel(LABELS.get('test_accuracy', 'Test accuracy'))
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'accuracy_vs_alpha.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
    detail2 = df[(df['metric'] == 'test_accuracy') & df['setting'].notna()].copy()
    detail2['setting_dict'] = detail2['setting'].apply(_parse_setting)
    detail2['sf'] = detail2['setting_dict'].apply(lambda d: float(d.get('straggler_fraction', -1)) if d else -1)
    sf_rows = detail2[detail2['sf'] >= 0]
    if not sf_rows.empty:
        sf_values = sorted(sf_rows['sf'].unique())
        methods_in2 = sf_rows['method'].unique()
        n_methods2 = len(methods_in2)
        bar_width2 = 0.8 / max(n_methods2, 1)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for i, method in enumerate(methods_in2):
            mdf = sf_rows[sf_rows['method'] == method]
            means = [mdf[mdf['sf'] == s]['value'].mean() if not mdf[mdf['sf'] == s].empty else 0 for s in sf_values]
            errs = [mdf[mdf['sf'] == s]['std_dev'].mean() if not mdf[mdf['sf'] == s].empty else 0 for s in sf_values]
            positions = np.arange(len(sf_values)) + i * bar_width2
            ax.bar(positions, means, bar_width2 * 0.9, yerr=errs, capsize=3, label=LABELS.get(method, method.replace('_', ' ')), edgecolor='black', linewidth=0.5)
        ax.set_xticks(np.arange(len(sf_values)) + bar_width2 * (n_methods2 - 1) / 2)
        ax.set_xticklabels([f'{s:g}' for s in sf_values])
        ax.set_xlabel(LABELS.get('straggler_fraction', 'Straggler fraction'))
        ax.set_ylabel(LABELS.get('test_accuracy', 'Test accuracy'))
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'accuracy_vs_straggler.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
    detail3 = df[(df['metric'] == 'test_accuracy') & df['setting'].notna()].copy()
    detail3['setting_dict'] = detail3['setting'].apply(_parse_setting)
    detail3['mu'] = detail3['setting_dict'].apply(lambda d: float(d['mu']) if d and 'mu' in d else 0.0 if d and d.get('alpha') is not None and ('mu' not in d) else -1)
    mu_rows = detail3[detail3['mu'] >= 0]
    if not mu_rows.empty:
        mu_values = sorted(set(list(MU_LEVELS) + mu_rows['mu'].tolist()))
        methods_in3 = mu_rows['method'].unique()
        n_methods3 = len(methods_in3)
        bar_width3 = 0.8 / max(n_methods3, 1)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for i, method in enumerate(methods_in3):
            mdf = mu_rows[mu_rows['method'] == method]
            means = [mdf[mdf['mu'] == m]['value'].mean() if not mdf[mdf['mu'] == m].empty else 0 for m in mu_values]
            errs = [mdf[mdf['mu'] == m]['std_dev'].mean() if not mdf[mdf['mu'] == m].empty else 0 for m in mu_values]
            positions = np.arange(len(mu_values)) + i * bar_width3
            ax.bar(positions, means, bar_width3 * 0.9, yerr=errs, capsize=3, label=LABELS.get(method, method.replace('_', ' ')), edgecolor='black', linewidth=0.5)
        ax.set_xticks(np.arange(len(mu_values)) + bar_width3 * (n_methods3 - 1) / 2)
        ax.set_xticklabels([f'{m:g}' for m in mu_values])
        ax.set_xlabel(LABELS.get('mu', 'Proximal regularization (mu)'))
        ax.set_ylabel(LABELS.get('test_accuracy', 'Test accuracy'))
        ax.legend()
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'accuracy_vs_mu.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
    var_agg = agg[agg['metric'] == 'convergence_variance']
    if not var_agg.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        methods = var_agg['method'].tolist()
        values = var_agg['value'].tolist()
        errors = var_agg['std_dev'].fillna(0.0).tolist()
        method_labels = [LABELS.get(m, m.replace('_', ' ')) for m in methods]
        x_pos = np.arange(len(methods))
        ax.bar(x_pos, values, yerr=errors, capsize=5, color=palette[:len(methods)], edgecolor='black', linewidth=0.5)
        ax.set_xticks(x_pos)
        ax.set_xticklabels(method_labels)
        ax.set_ylabel(LABELS.get('convergence_variance', 'Convergence variance (std of round accuracy)'))
        ax.set_xlabel(LABELS.get('method', 'Method'))
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'convergence_variance_comparison.png'), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
