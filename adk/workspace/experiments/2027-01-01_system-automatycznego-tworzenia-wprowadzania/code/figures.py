"""Reads results.csv and writes comparison figures into figures/: grouped bar charts for each metric across variants and a cost-effectiveness scatter plot of tokens vs completion rate."""
import os
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from parameters import LABELS, EXTRACTABLE_METRICS, VARIANTS_LEVELS

_FIG_WIDTH: int = 8
_FIG_HEIGHT: int = 5
_SCATTER_FIG_WIDTH: int = 9
_SCATTER_FIG_HEIGHT: int = 6
_MIN_VALID_POINTS: int = 1


def create_figures() -> None:
    """Reads 'results.csv' from the workspace root (columns: method, metric, value, std_dev, n_runs, setting) and writes PNG figures into the 'figures/' directory (created if absent). For each metric in EXTRACTABLE_METRICS a grouped bar chart is written as 'figures/<metric>.png': x-axis groups by method (variant), using LABELS[method] as the display name; y-axis shows the aggregated value (setting is empty or absent). Additionally a scatter plot 'figures/tokens_vs_completion.png' is written: x-axis is tokens_per_task (mean across methods), y-axis is completion_rate (mean across methods), each point labelled with the method name from LABELS. If results.csv is missing or contains no rows, the function returns without writing any figure. Two consecutive calls overwrite previous figures with identical content."""
    if not os.path.isfile('results.csv'):
        return
    df = pd.read_csv('results.csv')
    if df.empty:
        return
    os.makedirs('figures', exist_ok=True)
    agg = df[df['setting'].isna() | (df['setting'] == '')]
    for metric in EXTRACTABLE_METRICS:
        grouped = _group_for_metric(agg, metric)
        if grouped.empty:
            continue
        values = grouped['value'].tolist()
        if all((v == 0 for v in values)):
            continue
        groups = grouped['_group'].tolist()
        display_label = LABELS.get(metric, metric.replace('_', ' '))
        _write_grouped_bar_chart(groups, values, display_label, metric, agg)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        bars = ax.bar(groups, values)
        ax.set_ylabel(display_label)
        ax.bar_label(bars, fmt='%.3g', padding=3)
        fig.tight_layout()
        fig.savefig(f'figures/{metric}.png', bbox_inches='tight')
        plt.close(fig)
    tok_data = agg[agg['metric'] == 'tokens_per_task']
    comp_data = agg[agg['metric'] == 'completion_rate']
    if not tok_data.empty and (not comp_data.empty):
        merged = pd.merge(tok_data[['method', 'value']].rename(columns={'value': 'tokens'}), comp_data[['method', 'value']].rename(columns={'value': 'completion'}), on='method', how='inner')
        valid = merged[(merged['tokens'] != 0) | (merged['completion'] != 0)]
        if len(valid) >= _MIN_VALID_POINTS:
            fig, ax = plt.subplots(figsize=(_SCATTER_FIG_WIDTH, _SCATTER_FIG_HEIGHT))
            ax.scatter(valid['tokens'], valid['completion'])
            for _, row in valid.iterrows():
                label = LABELS.get(row['method'], row['method'].replace('_', ' '))
                ax.annotate(label, (row['tokens'], row['completion']), textcoords='offset points', xytext=(6, 6), fontsize=8)
            ax.set_xlabel(LABELS.get('tokens_per_task', 'tokens_per_task'))
            ax.set_ylabel(LABELS.get('completion_rate', 'completion_rate'))
            fig.tight_layout()
            fig.savefig('figures/tokens_vs_completion.png', bbox_inches='tight')
            plt.close(fig)


def _write_grouped_bar_chart(
    groups: list[str],
    values: list[float],
    display_label: str,
    metric: str,
    agg: pd.DataFrame,
) -> None:
    """Write a grouped bar chart with sub-bars for each variant level within each method group."""
    metric_agg = agg[agg['metric'] == metric]
    if metric_agg.empty:
        return
    methods = metric_agg['method'].unique().tolist()
    method_labels = [LABELS.get(m, m.replace('_', ' ')) for m in methods]
    variant_rows = agg[agg['setting'].isin(VARIANTS_LEVELS)]
    metric_variant_rows = variant_rows[variant_rows['metric'] == metric]
    if metric_variant_rows.empty:
        return
    n_methods = len(method_labels)
    n_variants = len(VARIANTS_LEVELS)
    x = range(n_methods)
    width = 0.8 / n_variants
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for i, variant in enumerate(VARIANTS_LEVELS):
        variant_data = metric_variant_rows[metric_variant_rows['setting'] == variant]
        variant_values = []
        for m in methods:
            m_vals = variant_data[variant_data['method'] == m]['value']
            variant_values.append(m_vals.mean() if not m_vals.empty else 0)
        offset = (i - n_variants / 2 + 0.5) * width
        bars = ax.bar([xi + offset for xi in x], variant_values, width=width, label=LABELS.get(variant, variant))
        ax.bar_label(bars, fmt='%.3g', padding=3)
    ax.set_xticks(list(x))
    ax.set_xticklabels(method_labels)
    ax.set_ylabel(display_label)
    ax.legend()
    fig.tight_layout()
    fig.savefig(f'figures/{metric}_grouped.png', bbox_inches='tight')
    plt.close(fig)


def _group_for_metric(df: pd.DataFrame, metric: str) -> pd.DataFrame:
    """Select rows for a metric from pre-filtered aggregated data (setting empty or absent)."""
    md = df[df['metric'] == metric].copy()
    if md.empty:
        return md
    md['_group'] = md['method'].map(lambda m: LABELS.get(m, m.replace('_', ' ')))
    return md
