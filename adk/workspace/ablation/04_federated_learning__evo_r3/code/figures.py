"""Read results.csv and produce convergence, comparison, and heterogeneity-impact figures for the thesis."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import os
from ast import literal_eval
from parameters import LABELS
RESULTS_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_BAR_WIDTH: float = 0.35

def _parse_setting(setting_str: str) -> dict[str, object]:
    """Parse a semicolon-delimited key=value setting string into a dict with coerced numeric values."""
    if not setting_str or (isinstance(setting_str, float) and np.isnan(setting_str)):
        return {}
    result: dict[str, object] = {}
    for part in str(setting_str).split(';'):
        part = part.strip()
        if '=' in part:
            key, val = part.split('=', 1)
            try:
                result[key.strip()] = literal_eval(val.strip())
            except Exception:
                result[key.strip()] = val.strip()
    return result

def _get_method_label(method: str) -> str:
    """Return the display label for a method from LABELS, falling back to a formatted version of the name."""
    return LABELS.get(method, method.replace('_', ' ').title())

def _get_condition_label(condition: str) -> str:
    """Return the display label for a condition key from LABELS, falling back to a formatted version."""
    return LABELS.get(condition, condition.replace('_', ' ').title())

def _get_figure_dpi() -> int:
    """Read FIGURE_DPI from the parameters module at call time, falling back to 300."""
    import parameters
    return getattr(parameters, 'FIGURE_DPI', 300)

def create_figures() -> None:
    """Read results.csv from the workspace root and produce convergence, comparison, and heterogeneity-impact figures."""
    import parameters as _params
    dpi = _get_figure_dpi()
    _fig_width: float = getattr(_params, 'FIG_WIDTH', 8.0)
    _fig_height: float = getattr(_params, 'FIG_HEIGHT', 5.0)
    _bar_width: float = getattr(_params, 'BAR_WIDTH', 0.35)
    os.makedirs(FIGURES_DIR, exist_ok=True)
    sns.set_style('whitegrid')
    if not os.path.exists(RESULTS_PATH):
        return
    try:
        df = pd.read_csv(RESULTS_PATH)
    except Exception:
        return
    if df.empty:
        return
    required_cols = {'method', 'metric', 'value'}
    if not required_cols.issubset(df.columns):
        return
    df['setting'] = df['setting'].fillna('')
    df['std_dev'] = df['std_dev'].fillna(0)
    setting_parsed = df['setting'].apply(_parse_setting)
    if setting_parsed.apply(lambda x: len(x) > 0).any():
        cond_df = pd.DataFrame(setting_parsed.tolist(), index=df.index)
        df = pd.concat([df, cond_df], axis=1)
    if 'dirichlet_alpha' not in df.columns:
        df['dirichlet_alpha'] = np.nan
    if 'straggler_fraction' not in df.columns:
        df['straggler_fraction'] = np.nan
    if 'mu' not in df.columns:
        df['mu'] = np.nan
    df['dirichlet_alpha'] = pd.to_numeric(df['dirichlet_alpha'], errors='coerce')
    df['straggler_fraction'] = pd.to_numeric(df['straggler_fraction'], errors='coerce')
    aggregate = df[df['setting'].astype(str).str.strip() == ''].copy()
    per_setting = df[df['setting'].astype(str).str.strip() != ''].copy()
    methods = sorted(aggregate['method'].unique().tolist()) if not aggregate.empty else sorted(df['method'].unique().tolist())
    if not aggregate.empty:
        acc_agg = aggregate[aggregate['metric'] == 'final_accuracy']
        std_agg = aggregate[aggregate['metric'] == 'accuracy_std']
        if not acc_agg.empty:
            fig, ax = plt.subplots(figsize=(_fig_width, _fig_height))
            has_any = False
            for method in methods:
                m_data = acc_agg[acc_agg['method'] == method]
                if m_data.empty:
                    continue
                has_any = True
                x_vals = sorted(m_data['dirichlet_alpha'].dropna().unique()) if m_data['dirichlet_alpha'].notna().any() else [0]
                if not x_vals:
                    x_vals = [0]
                y_vals = []
                for xv in x_vals:
                    subset = m_data[m_data['dirichlet_alpha'] == xv]
                    y_vals.append(subset['value'].mean() if not subset.empty else 0.0)
                y_vals = np.array(y_vals, dtype=float)
                std_vals = np.zeros(len(x_vals))
                m_std = std_agg[std_agg['method'] == method]
                if not m_std.empty:
                    for idx, xv in enumerate(x_vals):
                        s = m_std[m_std['dirichlet_alpha'] == xv]
                        std_vals[idx] = s['value'].mean() if not s.empty else 0.0
                label = _get_method_label(method)
                ax.errorbar(x_vals, y_vals, yerr=std_vals, marker='o', linestyle='-', capsize=4, label=label)
            if has_any:
                xlabel = _get_condition_label('dirichlet_alpha')
                ylabel = LABELS.get('final_accuracy', 'Final Accuracy')
                ax.set_xlabel(xlabel)
                ax.set_ylabel(ylabel)
                ax.legend()
                fig.tight_layout()
                fig.savefig(os.path.join(FIGURES_DIR, 'convergence_accuracy.png'), dpi=dpi, bbox_inches='tight')
            plt.close(fig)
    if not per_setting.empty:
        acc_set = per_setting[per_setting['metric'] == 'final_accuracy']
        if not acc_set.empty:
            has_straggler = acc_set['straggler_fraction'].notna().any()
            has_alpha = acc_set['dirichlet_alpha'].notna().any()
            alpha_levels = sorted(acc_set['dirichlet_alpha'].dropna().unique()) if has_alpha else []
            straggler_levels = sorted(acc_set['straggler_fraction'].dropna().unique()) if has_straggler else []
            if alpha_levels and straggler_levels:
                n_alphas = len(alpha_levels)
                fig, axes = plt.subplots(1, n_alphas, figsize=(_fig_width * n_alphas / max(n_alphas, 1), _fig_height), squeeze=False)
                axes_flat = axes.flatten()
                has_any = False
                for i, alpha in enumerate(alpha_levels):
                    ax = axes_flat[i]
                    for j, method in enumerate(methods):
                        m_data = acc_set[(acc_set['method'] == method) & (acc_set['dirichlet_alpha'] == alpha)]
                        means = []
                        for sf in straggler_levels:
                            subset = m_data[m_data['straggler_fraction'] == sf]
                            means.append(subset['value'].mean() if not subset.empty else 0.0)
                        x_pos = np.arange(len(straggler_levels)) + j * _bar_width
                        ax.bar(x_pos, means, width=_bar_width, label=_get_method_label(method))
                        has_any = True
                    ax.set_xticks(np.arange(len(straggler_levels)) + _bar_width * (len(methods) - 1) / 2)
                    ax.set_xticklabels([str(s) for s in straggler_levels])
                    ax.set_xlabel(_get_condition_label('straggler_fraction'))
                    ax.set_ylabel(LABELS.get('final_accuracy', 'Final Accuracy'))
                    if i == 0:
                        ax.legend()
                if has_any:
                    fig.tight_layout()
                    fig.savefig(os.path.join(FIGURES_DIR, 'final_accuracy_vs_heterogeneity.png'), dpi=dpi, bbox_inches='tight')
                plt.close(fig)
    if not aggregate.empty:
        loss_agg = aggregate[aggregate['metric'] == 'final_loss']
        if not loss_agg.empty:
            alpha_levels = sorted(loss_agg['dirichlet_alpha'].dropna().unique())
            fig, ax = plt.subplots(figsize=(_fig_width, _fig_height))
            has_any = False
            if not alpha_levels:
                for j, method in enumerate(methods):
                    m_data = loss_agg[loss_agg['method'] == method]
                    val = m_data['value'].mean() if not m_data.empty else 0.0
                    x_pos = np.arange(1) + j * _bar_width
                    ax.bar(x_pos, [val], width=_bar_width, label=_get_method_label(method))
                    has_any = True
                ax.set_xticks([_bar_width * (len(methods) - 1) / 2])
                ax.set_xticklabels(['all'])
                ax.set_xlabel('Condition')
            else:
                for j, method in enumerate(methods):
                    vals = []
                    for alpha in alpha_levels:
                        m_data = loss_agg[(loss_agg['method'] == method) & (loss_agg['dirichlet_alpha'] == alpha)]
                        vals.append(m_data['value'].mean() if not m_data.empty else 0.0)
                    x_pos = np.arange(len(alpha_levels)) + j * _bar_width
                    ax.bar(x_pos, vals, width=_bar_width, label=_get_method_label(method))
                    has_any = True
                ax.set_xticks(np.arange(len(alpha_levels)) + _bar_width * (len(methods) - 1) / 2)
                ax.set_xticklabels([str(a) for a in alpha_levels])
                ax.set_xlabel(_get_condition_label('dirichlet_alpha'))
            ax.set_ylabel(LABELS.get('final_loss', 'Final Loss'))
            if has_any:
                ax.legend()
                fig.tight_layout()
                fig.savefig(os.path.join(FIGURES_DIR, 'final_loss_comparison.png'), dpi=dpi, bbox_inches='tight')
            plt.close(fig)
    if not aggregate.empty:
        conv_agg = aggregate[aggregate['metric'] == 'convergence_round']
        if not conv_agg.empty:
            alpha_levels = sorted(conv_agg['dirichlet_alpha'].dropna().unique())
            fig, ax = plt.subplots(figsize=(_fig_width, _fig_height))
            has_any = False
            if not alpha_levels:
                for j, method in enumerate(methods):
                    m_data = conv_agg[conv_agg['method'] == method]
                    val = m_data['value'].mean() if not m_data.empty else 0.0
                    x_pos = np.arange(1) + j * _bar_width
                    ax.bar(x_pos, [val], width=_bar_width, label=_get_method_label(method))
                    has_any = True
                ax.set_xticks([_bar_width * (len(methods) - 1) / 2])
                ax.set_xticklabels(['all'])
                ax.set_xlabel('Condition')
            else:
                for j, method in enumerate(methods):
                    vals = []
                    for alpha in alpha_levels:
                        m_data = conv_agg[(conv_agg['method'] == method) & (conv_agg['dirichlet_alpha'] == alpha)]
                        vals.append(m_data['value'].mean() if not m_data.empty else 0.0)
                    x_pos = np.arange(len(alpha_levels)) + j * _bar_width
                    ax.bar(x_pos, vals, width=_bar_width, label=_get_method_label(method))
                    has_any = True
                ax.set_xticks(np.arange(len(alpha_levels)) + _bar_width * (len(methods) - 1) / 2)
                ax.set_xticklabels([str(a) for a in alpha_levels])
                ax.set_xlabel(_get_condition_label('dirichlet_alpha'))
            ax.set_ylabel(LABELS.get('convergence_round', 'Convergence Round'))
            if has_any:
                ax.legend()
                fig.tight_layout()
                fig.savefig(os.path.join(FIGURES_DIR, 'convergence_round_comparison.png'), dpi=dpi, bbox_inches='tight')
            plt.close(fig)
