"""Reads results.csv and tasks_detail.csv from the workspace root and produces bar charts comparing token cost, replan counts, repair cycles and elapsed time across status categories and datasets, plus a scatter plot identifying disproportionately costly tasks; writes figures into figures/."""
import os
import sys
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
try:
    from parameters import LABELS
except ImportError:
    LABELS: dict[str, str] = {}
_FIG_DIR: str = 'figures'
_DPI: int = 150
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 6.0
_METRIC_TO_FILE: dict[str, str] = {'median_total_tokens': 'bar_tokens.png', 'median_replan_count': 'bar_replan_count.png', 'median_repair_cycles': 'bar_repair_cycles.png', 'median_elapsed_seconds': 'bar_elapsed_seconds.png', 'completion_rate': 'bar_completion_rate.png'}
_STATUS_GROUP_COLORS: dict[str, str] = {'completed': '#2ecc71', 'gapped': '#f39c12', 'failed': '#e74c3c'}

def _label(name: str) -> str:
    """Return a human-readable label from LABELS or fallback to humanized name."""
    return LABELS.get(name, name.replace('_', ' '))

def plot_results() -> None:
    """Reads results.csv and tasks_detail.csv from the workspace root (paths resolved relative to the current working directory). Bar charts are derived from results.csv; the scatter plot is derived from tasks_detail.csv. Writes the following figure files into the figures/ directory (created if absent): 1) figures/bar_tokens.png — bar chart comparing median_total_tokens across method groups and settings; 2) figures/bar_replan_count.png — bar chart comparing median_replan_count across method groups and settings; 3) figures/bar_repair_cycles.png — bar chart comparing median_repair_cycles across method groups and settings; 4) figures/bar_elapsed_seconds.png — bar chart comparing median_elapsed_seconds across method groups and settings; 5) figures/bar_completion_rate.png — bar chart comparing completion_rate across method groups and settings. 6) figures/scatter_costly_tasks.png — scatter plot reading tasks_detail.csv with columns task_id, dataset, status, status_group, total_tokens, elapsed_seconds, is_disproportionate; plots elapsed_seconds (x-axis) versus total_tokens (y-axis), with points colour-coded by status_group (completed, gapped, failed); points where is_disproportionate is True are annotated with their task_id. If results.csv does not exist or is empty, raises FileNotFoundError with a clear message. If tasks_detail.csv does not exist or is empty, the scatter plot is silently skipped and a warning is printed; all bar charts are still produced. Axis labels use LABELS from parameters.py where applicable, otherwise hard-coded English strings. Each figure is saved at 150 DPI with tight bounding box. The function takes no arguments."""
    if not os.path.exists('results.csv'):
        raise FileNotFoundError('results.csv not found in the workspace root. Run the experiment entrypoint first to generate results.')
    results = pd.read_csv('results.csv')
    if results.empty:
        raise FileNotFoundError('results.csv is empty. Run the experiment entrypoint first.')
    os.makedirs(_FIG_DIR, exist_ok=True)
    has_setting = 'setting' in results.columns and results['setting'].notna().any()
    has_dataset = 'dataset' in results.columns and results['dataset'].notna().any()
    for metric, filename in _METRIC_TO_FILE.items():
        if metric not in results.columns:
            continue
        metric_data = results[results['metric'] == metric].copy()
        if metric_data.empty:
            continue
        if has_setting:
            chart_data = metric_data[metric_data['setting'].notna() & (metric_data['setting'] != '')]
        else:
            chart_data = metric_data
        if chart_data.empty:
            chart_data = metric_data
        if (chart_data['value'] == 0).all():
            continue
        if has_dataset:
            datasets = sorted(chart_data['dataset'].dropna().unique())
        else:
            datasets = [None]
        n_datasets = len(datasets)
        if n_datasets > 1:
            fig, axes = plt.subplots(1, n_datasets, figsize=(_FIG_WIDTH * n_datasets, _FIG_HEIGHT), sharey=True)
            if n_datasets == 1:
                axes = [axes]
            axes_iterable = axes if n_datasets > 1 else [axes]
        else:
            fig, ax_single = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
            axes_iterable = [ax_single]
        for di, dataset_key in enumerate(datasets):
            ax = axes_iterable[di]
            if dataset_key is not None:
                ds_data = chart_data[chart_data['dataset'] == dataset_key]
            else:
                ds_data = chart_data
            if ds_data.empty:
                continue
            if has_setting and (not ds_data['setting'].isna().all()):
                settings = sorted(ds_data['setting'].dropna().unique())
                methods = sorted(ds_data['method'].unique())
                n_methods = len(methods)
                n_settings = len(settings)
                bar_width = 0.8 / max(n_settings, 1)
                x = list(range(len(methods)))
                for i, setting in enumerate(settings):
                    subset = ds_data[ds_data['setting'] == setting]
                    values = []
                    for method in methods:
                        row = subset[subset['method'] == method]
                        values.append(row['value'].values[0] if len(row) > 0 else 0)
                    offset = i * bar_width - (n_settings - 1) * bar_width / 2
                    ax.bar([xi + offset for xi in x], values, bar_width, label=_label(setting))
                ax.set_xticks(x)
                ax.set_xticklabels([_label(m) for m in methods], rotation=45, ha='right')
                ax.legend()
            else:
                methods = sorted(ds_data['method'].unique())
                values = []
                for method in methods:
                    row = ds_data[ds_data['method'] == method]
                    values.append(row['value'].values[0] if len(row) > 0 else 0)
                ax.bar(range(len(methods)), values)
                ax.set_xticks(range(len(methods)))
                ax.set_xticklabels([_label(m) for m in methods], rotation=45, ha='right')
            ax.set_xlabel(_label('method'))
            ax.set_ylabel(_label(metric))
            if dataset_key is not None and n_datasets > 1:
                ax.set_title(_label(dataset_key))
        fig.tight_layout()
        fig.savefig(os.path.join(_FIG_DIR, filename), dpi=_DPI, bbox_inches='tight')
        plt.close(fig)
    if not os.path.exists('tasks_detail.csv'):
        print('WARNING: tasks_detail.csv not found; skipping scatter plot.', file=sys.stderr)
        return
    tasks = pd.read_csv('tasks_detail.csv')
    if tasks.empty:
        print('WARNING: tasks_detail.csv is empty; skipping scatter plot.', file=sys.stderr)
        return
    required_cols = {'task_id', 'status_group', 'total_tokens', 'elapsed_seconds'}
    missing_cols = required_cols - set(tasks.columns)
    if missing_cols:
        print(f'WARNING: tasks_detail.csv missing columns {missing_cols}; skipping scatter plot.', file=sys.stderr)
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for status_group, color in _STATUS_GROUP_COLORS.items():
        subset = tasks[tasks['status_group'] == status_group]
        if subset.empty:
            continue
        ax.scatter(subset['elapsed_seconds'], subset['total_tokens'], c=color, label=_label(status_group), alpha=0.7, edgecolors='white', linewidth=0.5)
    if 'is_disproportionate' in tasks.columns:
        disproportionate = tasks[tasks['is_disproportionate'] == True]
        for _, row in disproportionate.iterrows():
            ax.annotate(str(row['task_id']), (row['elapsed_seconds'], row['total_tokens']), fontsize=7, rotation=45, ha='left', va='bottom', alpha=0.8)
    ax.set_xlabel(_label('elapsed_seconds'))
    ax.set_ylabel(_label('total_tokens'))
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(_FIG_DIR, 'scatter_costly_tasks.png'), dpi=_DPI, bbox_inches='tight')
    plt.close(fig)
