"""Read results.csv from the workspace root and generate convergence curves, variance bar plots, and final-accuracy comparison figures into the figures/."""
import ast
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from parameters import FIGURE_DPI, FIGURE_FIGSIZE
_TOLERANCE = 1e-09

def _parse_setting(raw: str) -> dict[str, str]:
    """Parse a 'key=value;key=value' string into a dictionary."""
    if not isinstance(raw, str) or raw.strip() in ('', 'nan', 'None'):
        return {}
    result: dict[str, str] = {}
    for pair in raw.split(';'):
        pair = pair.strip()
        if '=' in pair:
            k, v = pair.split('=', 1)
            result[k.strip()] = v.strip()
    return result

def _is_numeric_value(s: str) -> bool:
    """Check whether a string can be parsed as a numeric value."""
    try:
        float(s)
        return True
    except (ValueError, TypeError):
        return False

def _is_aggregate(setting_val: object) -> bool:
    """Return True if the setting value indicates a global/aggregate row (empty, NaN, or None)."""
    if not isinstance(setting_val, str):
        return True
    return setting_val.strip() in ('', 'nan', 'None')

def _generate_convergence_curves(df: pd.DataFrame) -> None:
    """Generate convergence curves: per-round test accuracy averaged across seeds, faceted by numeric factor combos."""
    round_cols = [c for c in df.columns if c.startswith('round_')]
    if not round_cols:
        return
    methods = sorted(df['method'].unique())
    non_agg = df[~df['setting'].apply(_is_aggregate)]
    if non_agg.empty:
        return
    non_agg = non_agg.copy()
    non_agg['setting_dict'] = non_agg['setting'].apply(_parse_setting)
    all_keys = sorted({k for d in non_agg['setting_dict'] for k in d})
    if not all_keys:
        return
    numeric_keys: set[str] = set()
    for k in all_keys:
        values = [d[k] for d in non_agg['setting_dict'] if k in d]
        if values and all((_is_numeric_value(v) for v in values)):
            numeric_keys.add(k)
    numeric_keys_sorted = sorted(numeric_keys)
    non_agg['numeric_key'] = non_agg['setting_dict'].apply(lambda d: ', '.join((f'{k}={d[k]}' for k in numeric_keys_sorted if k in d)))
    setting_combos = sorted(non_agg['numeric_key'].unique())
    if not setting_combos:
        return
    n_facets = len(setting_combos)
    cols = min(n_facets, _CONVERGENCE_MAX_COLS)
    rows = (n_facets + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=FIGURE_FIGSIZE, squeeze=False)
    fig.suptitle('Convergence Curves (test accuracy)')
    for idx, combo in enumerate(setting_combos):
        ax_row, ax_col = divmod(idx, cols)
        ax = axes[ax_row][ax_col]
        subset = non_agg[non_agg['numeric_key'] == combo]
        for method in methods:
            m_rows = subset[subset['method'] == method]
            if m_rows.empty:
                continue
            mean_vals = m_rows[round_cols].astype(float).mean().values
            ax.plot(range(len(mean_vals)), mean_vals, label=method)
        ax.set_title(combo)
        ax.set_xlabel('Round')
        ax.set_ylabel('Test accuracy')
        ax.legend(fontsize='small')
    for idx in range(n_facets, rows * cols):
        ax_row, ax_col = divmod(idx, cols)
        axes[ax_row][ax_col].set_visible(False)
    fig.tight_layout()
    fig.savefig('figures/convergence_curves.png', dpi=FIGURE_DPI)
    plt.close(fig)

def _generate_grouped_bar(df: pd.DataFrame, metric_name: str, filename: str, title: str, error_col: str | None=None) -> None:
    """Generate a grouped bar chart for a given metric across methods and settings."""
    agg_rows = df[(df['metric'] == metric_name) & df['setting'].apply(_is_aggregate)]
    cond_rows = df[(df['metric'] == metric_name) & ~df['setting'].apply(_is_aggregate)].copy()
    methods = sorted(df['method'].unique())
    if agg_rows.empty and cond_rows.empty:
        return
    if cond_rows.empty:
        fig, ax = plt.subplots(figsize=FIGURE_FIGSIZE)
        values, errors = ([], [])
        for m in methods:
            row = agg_rows[agg_rows['method'] == m]
            if row.empty:
                values.append(0.0)
                errors.append(0.0)
            else:
                values.append(float(row.iloc[0]['value']))
                errors.append(float(row.iloc[0].get('std_dev', 0.0)))
        bars = ax.bar(methods, values, yerr=errors, capsize=5)
        ax.set_title(title)
        ax.set_xlabel('Method')
        ax.set_ylabel(metric_name)
        ax.bar_label(bars, fmt='%.4f', fontsize=8)
        fig.tight_layout()
        fig.savefig(f'figures/{filename}', dpi=FIGURE_DPI)
        plt.close(fig)
        return
    cond_rows['setting_dict'] = cond_rows['setting'].apply(_parse_setting)
    all_keys = sorted({k for d in cond_rows['setting_dict'] for k in d})
    numeric_keys: set[str] = set()
    for k in all_keys:
        values_for_key = [d[k] for d in cond_rows['setting_dict'] if k in d]
        if values_for_key and all((_is_numeric_value(v) for v in values_for_key)):
            numeric_keys.add(k)
    numeric_keys_sorted = sorted(numeric_keys)
    cond_rows['setting_key'] = cond_rows['setting_dict'].apply(lambda d: ', '.join((f'{k}={d[k]}' for k in numeric_keys_sorted if k in d)))
    settings = sorted(cond_rows['setting_key'].unique())
    n_groups = len(settings)
    x = np.arange(n_groups)
    width = 0.8 / max(len(methods), 1)
    fig, ax = plt.subplots(figsize=FIGURE_FIGSIZE)
    for i, method in enumerate(methods):
        means, errs = ([], [])
        for s in settings:
            row = cond_rows[(cond_rows['method'] == method) & (cond_rows['setting_key'] == s)]
            if row.empty:
                means.append(0.0)
                errs.append(0.0)
            else:
                means.append(float(row.iloc[0]['value']))
                if error_col and error_col in row.columns and pd.notna(row.iloc[0].get(error_col)):
                    errs.append(float(row.iloc[0][error_col]))
                elif 'std_dev' in row.columns and pd.notna(row.iloc[0].get('std_dev')):
                    errs.append(float(row.iloc[0]['std_dev']))
                else:
                    errs.append(0.0)
        ax.bar(x + i * width - 0.4 + width / 2, means, width, label=method, yerr=errs, capsize=3)
    ax.set_xticks(x)
    ax.set_xticklabels(settings, rotation=45, ha='right', fontsize=8)
    ax.set_title(title)
    ax.set_ylabel(metric_name)
    ax.legend(fontsize='small')
    fig.tight_layout()
    fig.savefig(f'figures/{filename}', dpi=FIGURE_DPI)
    plt.close(fig)

def _generate_mu_heatmap(df: pd.DataFrame) -> None:
    """Generate a mu-sensitivity heatmap if mu-like settings are detected in the data."""
    non_agg = df[~df['setting'].apply(_is_aggregate)].copy()
    if non_agg.empty:
        return
    non_agg['setting_dict'] = non_agg['setting'].apply(_parse_setting)
    mu_candidates = ['mu', 'mu_level', 'mu_adapt', 'adaptive_mu']
    found_mu = [k for k in mu_candidates if any((k in d for d in non_agg['setting_dict']))]
    found_alpha = [k for k in ['dirichlet_alpha', 'alpha'] if any((k in d for d in non_agg['setting_dict']))]
    if not found_mu or not found_alpha:
        return
    mu_key = found_mu[0]
    alpha_key = found_alpha[0]
    non_agg['mu_val'] = non_agg['setting_dict'].apply(lambda d: d.get(mu_key, ''))
    non_agg['alpha_val'] = non_agg['setting_dict'].apply(lambda d: d.get(alpha_key, ''))
    numeric_mu = [x for x in non_agg['mu_val'].unique() if _is_numeric_value(x)]
    non_numeric_mu = [x for x in non_agg['mu_val'].unique() if not _is_numeric_value(x)]
    mu_levels = sorted(numeric_mu, key=float) + sorted(non_numeric_mu)
    numeric_alpha = [x for x in non_agg['alpha_val'].unique() if _is_numeric_value(x)]
    non_numeric_alpha = [x for x in non_agg['alpha_val'].unique() if not _is_numeric_value(x)]
    alpha_levels = sorted(numeric_alpha, key=float) + sorted(non_numeric_alpha)
    pivot_data = {}
    for _, row in non_agg.iterrows():
        mu_v, alpha_v = (row['mu_val'], row['alpha_val'])
        pivot_data[mu_v, alpha_v] = float(row['value'])
    matrix = np.full((len(mu_levels), len(alpha_levels)), np.nan)
    for i, mu_v in enumerate(mu_levels):
        for j, alpha_v in enumerate(alpha_levels):
            if (mu_v, alpha_v) in pivot_data:
                matrix[i, j] = pivot_data[mu_v, alpha_v]
    if np.all(np.isnan(matrix)):
        return
    metric_name = str(non_agg.iloc[0]['metric'])
    fig, ax = plt.subplots(figsize=FIGURE_FIGSIZE)
    im = ax.imshow(matrix, aspect='auto', origin='lower', cmap='viridis')
    ax.set_xticks(range(len(alpha_levels)))
    ax.set_xticklabels(alpha_levels, fontsize=9)
    ax.set_yticks(range(len(mu_levels)))
    ax.set_yticklabels(mu_levels, fontsize=9)
    for i in range(len(mu_levels)):
        for j in range(len(alpha_levels)):
            val = matrix[i, j]
            if not np.isnan(val):
                ax.text(j, i, f'{val:.4f}', ha='center', va='center', fontsize=8)
    fig.colorbar(im, ax=ax, shrink=0.8)
    ax.set_xlabel(alpha_key)
    ax.set_ylabel(mu_key)
    ax.set_title(f'{metric_name} by {mu_key} and {alpha_key}')
    fig.tight_layout()
    fig.savefig('figures/mu_sensitivity_heatmap.png', dpi=FIGURE_DPI)
    plt.close(fig)

def generate_figures() -> None:
    """Read results.csv, generate convergence curves, variance, accuracy comparison and mu heatmap figures."""
    if not os.path.exists('results.csv'):
        return
    try:
        df = pd.read_csv('results.csv')
    except pd.errors.EmptyDataError:
        return
    if df.empty:
        return
    os.makedirs('figures', exist_ok=True)
    _generate_convergence_curves(df)
    _generate_grouped_bar(df, 'test_accuracy_variance', 'variance_comparison.png', 'test_accuracy_variance', error_col=None)
    _generate_grouped_bar(df, 'final_test_accuracy_mean', 'accuracy_comparison.png', 'final_test_accuracy_mean', error_col='final_test_accuracy_std')
    _generate_mu_heatmap(df)
_CONVERGENCE_MAX_COLS: int = 3
