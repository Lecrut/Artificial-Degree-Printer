"""Read results.csv and produce publication-quality figures in figures/ visualising the relationship between proxy-complexity scores, task-completion quality, and threshold comparison across benchmark categories."""
import os
import logging
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from adk_params import COMPLEXITY_THRESHOLD
from adk_params import FIGURE_DPI
from adk_params import FIGURE_FORMAT

logger = logging.getLogger(__name__)

_RESULTS_FILE: str = 'results.csv'
_FIGURES_DIR: str = 'figures'

METRIC_COMPLEXITY: str = 'composite_complexity_score'
METRIC_COMPLETION: str = 'task_completion_rate'
METRIC_REPAIR: str = 'repair_ratio'


def create_figures() -> None:
    """Read results.csv from the workspace root and produce publication-quality figures saved as files in the figures/ directory using the file format specified by FIGURE_FORMAT. Creates the figures/ directory if it does not exist. Each figure is saved at the resolution given by FIGURE_DPI. Generates at minimum three figures: (1) a bar chart comparing composite_complexity_score across methods (the 'method' column values) with a horizontal reference line at the y-value equal to COMPLEXITY_THRESHOLD, so that each bar can be visually compared against the threshold; (2) a scatter plot of composite_complexity_score (y-axis) versus task_completion_rate (x-axis) with one point per method, optionally coloured or shaped by setting; (3) a grouped bar chart of repair_ratio by method. The results.csv is parsed with pandas and expected to have at least the columns 'method', 'metric', and 'value'; optional columns 'std_dev', 'n_runs', and 'setting' are used when present (e.g. error bars from std_dev, grouping by setting). Aggregate rows (empty 'setting') are used for the primary comparison charts. If results.csv is missing, empty, or contains no rows whose 'metric' matches any of the three declared metrics (composite_complexity_score, task_completion_rate, repair_ratio), the function logs a warning via the logging module and returns without creating any figures. The function takes no required arguments."""
    if not os.path.isfile(_RESULTS_FILE):
        logger.warning('results.csv not found — skipping figure generation.')
        return

    df = pd.read_csv(_RESULTS_FILE)
    if df.empty:
        logger.warning('results.csv contains no rows — skipping figure generation.')
        return

    relevant = df[df['metric'].isin([METRIC_COMPLEXITY, METRIC_COMPLETION, METRIC_REPAIR])]
    if relevant.empty:
        logger.warning(
            'results.csv contains no rows matching declared metrics '
            f'({METRIC_COMPLEXITY}, {METRIC_COMPLETION}, {METRIC_REPAIR}) — skipping figure generation.'
        )
        return

    os.makedirs(_FIGURES_DIR, exist_ok=True)

    _fig_complexity_by_method(df)
    _fig_complexity_vs_completion(df)
    _fig_repair_ratio(df)


def _filter_aggregate(df: pd.DataFrame) -> pd.DataFrame:
    """Return rows with empty/NaN setting (aggregate rows)."""
    if 'setting' not in df.columns:
        return df
    return df[df['setting'].isna() | (df['setting'] == '')]


def _safe_std(series: pd.Series) -> np.ndarray:
    """Coerce a std_dev column to numeric float array, filling non-numeric with 0.0."""
    return pd.to_numeric(series, errors='coerce').fillna(0.0).to_numpy(dtype=float)


def _fig_complexity_by_method(df: pd.DataFrame) -> None:
    """Bar chart of METRIC_COMPLEXITY per method with COMPLEXITY_THRESHOLD reference line."""
    sub = df[(df['metric'] == METRIC_COMPLEXITY)]
    sub = _filter_aggregate(sub).copy()
    if sub.empty:
        logger.warning('No aggregate rows for metric %s — skipping complexity bar chart.', METRIC_COMPLEXITY)
        return

    sub['value'] = pd.to_numeric(sub['value'], errors='coerce').fillna(0.0)
    methods = sub['method'].tolist()
    values = sub['value'].to_numpy(dtype=float)
    std_devs = _safe_std(sub['std_dev']) if 'std_dev' in sub.columns else np.zeros(len(sub))

    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(methods))
    ax.bar(x, values, yerr=std_devs, capsize=4, color='steelblue', edgecolor='black', linewidth=0.5)
    ax.axhline(
        y=COMPLEXITY_THRESHOLD,
        color='crimson',
        linestyle='--',
        linewidth=1.5,
        label=f'COMPLEXITY_THRESHOLD = {COMPLEXITY_THRESHOLD}',
    )
    ax.set_xticks(x)
    ax.set_xticklabels(methods, rotation=30, ha='right')
    ax.set_ylabel('Composite Complexity Score')
    ax.set_title('Composite Complexity Score by Method')
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(_FIGURES_DIR, f'complexity_by_method.{FIGURE_FORMAT}'), dpi=FIGURE_DPI)
    plt.close(fig)


def _fig_complexity_vs_completion(df: pd.DataFrame) -> None:
    """Scatter plot of METRIC_COMPLEXITY (y) vs METRIC_COMPLETION (x) per method."""
    agg = df[df['metric'].isin([METRIC_COMPLEXITY, METRIC_COMPLETION])]
    agg = _filter_aggregate(agg)
    if agg.empty:
        return

    present_metrics = set(agg['metric'].unique())
    if not {METRIC_COMPLEXITY, METRIC_COMPLETION} <= present_metrics:
        logger.warning(
            "Skipping complexity_vs_completion figure: results.csv does not contain both "
            "'%s' and '%s' metrics in aggregate rows.",
            METRIC_COMPLEXITY,
            METRIC_COMPLETION,
        )
        return

    agg = agg.copy()
    agg['value'] = pd.to_numeric(agg['value'], errors='coerce')
    agg = agg.dropna(subset=['value'])

    pivot = agg.pivot_table(index='method', columns='metric', values='value', aggfunc='mean')
    if pivot.empty or METRIC_COMPLEXITY not in pivot.columns or METRIC_COMPLETION not in pivot.columns:
        return

    fig, ax = plt.subplots(figsize=(7, 5))
    for method in pivot.index:
        row = pivot.loc[method]
        ax.scatter(
            float(row[METRIC_COMPLETION]),
            float(row[METRIC_COMPLEXITY]),
            label=str(method),
            s=60,
            edgecolors='black',
            linewidth=0.5,
        )
    ax.set_xlabel('Task Completion Rate')
    ax.set_ylabel('Composite Complexity Score')
    ax.set_title('Complexity vs Task Completion Rate')
    ax.legend(bbox_to_anchor=(1.05, 1), loc='upper left', fontsize='small')
    fig.tight_layout()
    fig.savefig(os.path.join(_FIGURES_DIR, f'complexity_vs_completion.{FIGURE_FORMAT}'), dpi=FIGURE_DPI)
    plt.close(fig)


def _fig_repair_ratio(df: pd.DataFrame) -> None:
    """Grouped bar chart of METRIC_REPAIR by method."""
    sub = df[(df['metric'] == METRIC_REPAIR)]
    sub = _filter_aggregate(sub).copy()
    if sub.empty:
        logger.warning('No aggregate rows for metric %s — skipping repair ratio chart.', METRIC_REPAIR)
        return

    sub['value'] = pd.to_numeric(sub['value'], errors='coerce').fillna(0.0)
    methods = sub['method'].tolist()
    values = sub['value'].to_numpy(dtype=float)
    std_devs = _safe_std(sub['std_dev']) if 'std_dev' in sub.columns else np.zeros(len(sub))

    fig, ax = plt.subplots(figsize=(8, 5))
    x = np.arange(len(methods))
    ax.bar(x, values, yerr=std_devs, capsize=4, color='darkseagreen', edgecolor='black', linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(methods, rotation=30, ha='right')
    ax.set_ylabel('Repair Ratio')
    ax.set_title('Repair Ratio by Method')
    fig.tight_layout()
    fig.savefig(os.path.join(_FIGURES_DIR, f'repair_ratio_by_method.{FIGURE_FORMAT}'), dpi=FIGURE_DPI)
    plt.close(fig)
