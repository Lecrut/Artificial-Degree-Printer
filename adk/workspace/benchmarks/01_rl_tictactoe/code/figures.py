"""Reads results.csv from the workspace root and generates PNG figures into figures/ illustrating the impact of Q-Learning hyperparameters on effectiveness metrics and baseline comparison."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

RESULTS_CSV_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'

_METRICS: list[str] = ['win_rate', 'draw_rate', 'loss_rate', 'avg_reward']
_HYPERPARAMS: list[str] = ['alpha', 'gamma', 'epsilon']
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_DPI: int = 150
_BAR_WIDTH_FACTOR: float = 0.8
_MIN_HYPERPARAM_VALUES: int = 2


def _safe_filename(name: str) -> str:
    """Replace non-alphanumeric characters with underscores."""
    return ''.join(c if c.isalnum() else '_' for c in name)


def _parse_setting(setting_str: object) -> dict[str, str]:
    """Parse a semicolon-delimited key=value setting string into a dict."""
    if not isinstance(setting_str, str) or not setting_str.strip():
        return {}
    result: dict[str, str] = {}
    for pair in setting_str.split(';'):
        pair = pair.strip()
        if '=' in pair:
            key, _, value = pair.partition('=')
            result[key.strip()] = value.strip()
    return result


def _has_setting_values(df: pd.DataFrame) -> bool:
    """Return True if the DataFrame has a non-empty 'setting' column."""
    return 'setting' in df.columns and df['setting'].notna().any()


def _generate_hyperparameter_plots(df: pd.DataFrame) -> None:
    """For each metric and hyperparameter, draw a line plot averaging over the other two hyperparameters."""
    for metric in _METRICS:
        mdf = df[(df['metric'] == metric) & df['setting'].notna() & (df['setting'] != '')]
        if mdf.empty:
            continue

        parsed = mdf['setting'].apply(_parse_setting)
        mdf = mdf.copy()
        for hp in _HYPERPARAMS:
            mdf[hp] = parsed.apply(lambda d: d.get(hp, ''))

        for hp in _HYPERPARAMS:
            unique_vals = sorted(mdf[hp].unique())
            if len(unique_vals) < _MIN_HYPERPARAM_VALUES:
                continue

            other_hps = [h for h in _HYPERPARAMS if h != hp]
            if not other_hps:
                continue

            combos: set[tuple[str, ...]] = set()
            for _, row in mdf.iterrows():
                combos.add(tuple(row[h] for h in other_hps))

            fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
            for combo in sorted(combos):
                mask = np.ones(len(mdf), dtype=bool)
                for h, v in zip(other_hps, combo):
                    mask &= (mdf[h] == v).values
                subset = mdf[mask]
                x_vals: list[float] = []
                y_means: list[float] = []
                y_stds: list[float] = []
                for uv in unique_vals:
                    uv_rows = subset[subset[hp] == uv]
                    if uv_rows.empty:
                        continue
                    x_vals.append(float(uv))
                    y_means.append(float(uv_rows['value'].mean()))
                    y_stds.append(float(uv_rows['value'].std()) if len(uv_rows) > 1 else 0.0)
                if x_vals:
                    label = ', '.join(f'{h}={v}' for h, v in zip(other_hps, combo))
                    ax.errorbar(x_vals, y_means, yerr=y_stds, label=label, capsize=3, marker='o')

            ax.set_xlabel(hp)
            ax.set_ylabel(metric)
            ax.set_title(f'{metric} vs {hp}')
            ax.legend(fontsize='small')
            fig.tight_layout()
            fname = os.path.join(FIGURES_DIR, f'{_safe_filename(metric)}_vs_{_safe_filename(hp)}.png')
            fig.savefig(fname, dpi=_DPI)
            plt.close(fig)


def _generate_baseline_comparison(df: pd.DataFrame) -> None:
    """Generate a grouped bar chart comparing all metrics between methods."""
    sub = df[(df['setting'].isna() | (df['setting'] == ''))]
    if sub.empty:
        return
    methods = sorted(sub['method'].unique())
    metrics_present = [m for m in _METRICS if m in sub['metric'].unique()]
    if not metrics_present:
        return

    n_methods = len(methods)
    n_metrics = len(metrics_present)
    bar_width = _BAR_WIDTH_FACTOR / max(n_methods, 1)
    x = np.arange(n_metrics)

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for i, method in enumerate(methods):
        offset = (i - n_methods / 2 + 0.5) * bar_width
        means: list[float] = []
        stds: list[float] = []
        for metric in metrics_present:
            vals = sub[(sub['method'] == method) & (sub['metric'] == metric)]['value']
            means.append(float(vals.mean()) if not vals.empty else 0.0)
            stds.append(float(vals.std()) if len(vals) > 1 else 0.0)
        ax.bar(x + offset, means, bar_width, yerr=stds, capsize=3, label=method)

    ax.set_xticks(x)
    ax.set_xticklabels(metrics_present)
    ax.set_ylabel('Value')
    ax.set_title('Baseline Comparison Across Metrics')
    ax.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'baseline_comparison.png'), dpi=_DPI)
    plt.close(fig)


def generate_plots() -> None:
    """Read results.csv and write PNG figures into FIGURES_DIR illustrating hyperparameter impact, convergence, and baseline comparison."""
    if not os.path.isfile(RESULTS_CSV_PATH):
        return
    df = pd.read_csv(RESULTS_CSV_PATH)
    if df.empty:
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    _generate_hyperparameter_plots(df)
    _generate_baseline_comparison(df)
