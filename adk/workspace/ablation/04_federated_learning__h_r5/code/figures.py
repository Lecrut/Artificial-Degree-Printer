"""Read results.csv and produce publication-quality figures (grouped box/violin plot of final test accuracy per method and Dirichlet alpha level, bar chart of mean final accuracy and inter-repetition variance across methods) into figures/."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from matplotlib.patches import Patch
from parameters import LABELS
_DPI = 150
_FIG_WIDTH = 10.0
_FIG_HEIGHT = 5.0
_BAR_WIDTH = 8.0
_BAR_HEIGHT = 5.0
_BAR_OFFSET_FACTOR = 0.38

def generate_figures() -> None:
    """Read 'results.csv' and write publication-quality PNG figures into 'figures/'."""
    sns.set_style('whitegrid')
    sns.set_context('paper')
    if not os.path.exists('results.csv'):
        raise FileNotFoundError('results.csv not found. Run the experiment first.')
    df = pd.read_csv('results.csv')
    os.makedirs('figures', exist_ok=True)
    palette = sns.color_palette('colorblind', 8)
    _render_boxplot(df, palette)
    _render_bar_chart(df, palette)

def _render_boxplot(df: pd.DataFrame, palette: list) -> None:
    """Render grouped boxplot of final test accuracy by method and alpha level."""
    ta = df[(df['metric'] == 'test_accuracy') & df['setting'].notna() & (df['setting'] != '')].copy()
    if ta.empty:
        print("WARNING: No 'test_accuracy' rows with non-empty 'setting' found -- skipping boxplot.")
        return
    ta['alpha'] = ta['setting'].apply(lambda s: _extract_key(s, 'dirichlet_alpha'))
    if (ta['alpha'] == '').all():
        ta['alpha'] = ta['setting'].apply(lambda s: _extract_key(s, 'alpha'))
    methods = sorted(ta['method'].unique())
    alphas = sorted(ta['alpha'].unique(), key=lambda a: float(a) if a else 0.0)
    plot_df = ta[['method', 'alpha', 'value']].copy()
    plot_df['method'] = pd.Categorical(plot_df['method'], categories=methods, ordered=True)
    plot_df['alpha'] = pd.Categorical(plot_df['alpha'], categories=alphas, ordered=True)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.boxplot(data=plot_df, x='method', y='value', hue='alpha', ax=ax, palette=palette[:len(alphas)], width=0.7, gap=0.15)
    method_labels = [LABELS.get(m, m.replace('_', ' ')) for m in methods]
    ax.set_xticks(range(len(methods)))
    ax.set_xticklabels(method_labels, fontsize=9)
    ax.set_xlabel(LABELS.get('method', 'method'))
    ax.set_ylabel(LABELS.get('test_accuracy', 'test accuracy'))
    alpha_handles = [Patch(facecolor=palette[i % len(palette)], label=LABELS.get('alpha', 'alpha')) for i, a in enumerate(alphas)]
    ax.legend(handles=alpha_handles, title=LABELS.get('dirichlet_alpha', 'dirichlet alpha'), fontsize=8, title_fontsize=9, loc='best')
    fig.tight_layout()
    fig.savefig(os.path.join('figures', 'accuracy_boxplot.png'), dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def _render_bar_chart(df: pd.DataFrame, palette: list) -> None:
    """Render grouped bar chart of aggregate accuracy and variance per method."""
    agg = df[df['setting'].isna() | (df['setting'] == '')].copy()
    bar_metrics = ['test_accuracy', 'accuracy_variance']
    bar_data = agg[agg['metric'].isin(bar_metrics)]
    if bar_data.empty:
        print("WARNING: No aggregate 'test_accuracy' or 'accuracy_variance' rows found -- skipping bar chart.")
        return
    metrics_present = [m for m in bar_metrics if m in bar_data['metric'].unique()]
    methods = sorted(bar_data['method'].unique())
    n_methods = len(methods)
    n_metrics = len(metrics_present)
    fig, ax = plt.subplots(figsize=(_BAR_WIDTH, _BAR_HEIGHT))
    x = np.arange(n_methods)
    width = _BAR_OFFSET_FACTOR / n_metrics if n_metrics > 1 else _BAR_OFFSET_FACTOR
    patch_handles: list = []
    for mi, metric in enumerate(metrics_present):
        m_rows = bar_data[bar_data['metric'] == metric]
        vals: list = []
        errs: list = []
        has_err: bool = False
        for method in methods:
            row = m_rows[m_rows['method'] == method]
            if row.empty:
                vals.append(0.0)
                errs.append(0.0)
            else:
                v = row['value'].iloc[0]
                vals.append(float(v) if pd.notna(v) else 0.0)
                if 'std_dev' in row.columns and pd.notna(row['std_dev'].iloc[0]):
                    errs.append(float(row['std_dev'].iloc[0]))
                    has_err = True
                else:
                    errs.append(0.0)
        offset = (mi - (n_metrics - 1) / 2.0) * width
        color = palette[mi % len(palette)]
        label = LABELS.get(metric, metric.replace('_', ' '))
        yerr_arg = errs if has_err else None
        ax.bar(x + offset, vals, width, label=label, color=color, yerr=yerr_arg, capsize=3, error_kw={'lw': 1})
        patch_handles.append(Patch(facecolor=color, label=label))
    method_labels = [LABELS.get(m, m.replace('_', ' ')) for m in methods]
    ax.set_xticks(x)
    ax.set_xticklabels(method_labels, fontsize=9)
    ax.set_xlabel(LABELS.get('method', 'method'))
    ax.set_ylabel(LABELS.get('value', 'value'))
    ax.legend(handles=patch_handles, fontsize=8, loc='best')
    ax.grid(True, axis='y', alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join('figures', 'accuracy_bar.png'), dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def _extract_key(setting: str, key: str) -> str:
    """Extract *key*'s value from a semicolon-delimited key=value string."""
    for part in str(setting).split(';'):
        if '=' in part:
            k, _, v = part.partition('=')
            if k.strip() == key:
                return v.strip()
    return ''
