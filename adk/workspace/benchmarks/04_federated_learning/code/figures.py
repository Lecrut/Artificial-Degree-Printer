"""Reads results.csv and round_accuracies.csv from the workspace root and produces convergence and summary comparison plots for the federated learning experiment."""
import os
import warnings
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 6.0
_BAND_ALPHA: float = 0.2
_BAR_WIDTH: float = 0.25
_DPI: int = 150
_METHOD_ORDER: list[str] = ['FedAvg', 'FedProx_mu=0.01', 'FedProx_mu=0.1', 'AdaptiveFedProx']
_COLOUR_MAP: dict[str, str] = {'FedAvg': '#1f77b4', 'FedProx_mu=0.01': '#ff7f0e', 'FedProx_mu=0.1': '#2ca02c', 'AdaptiveFedProx': '#d62728'}
_MARKER_MAP: dict[str, str] = {'FedAvg': 'o', 'FedProx_mu=0.01': 's', 'FedProx_mu=0.1': '^', 'AdaptiveFedProx': 'D'}

def _colour_for(method: str) -> str:
    """Return a consistent colour for the given method name."""
    return _COLOUR_MAP.get(method, '#7f7f7f')

def _marker_for(method: str) -> str:
    """Return a consistent marker for the given method name."""
    return _MARKER_MAP.get(method, 'x')

def _method_sort_key(method: str) -> int:
    """Return sort key so that known methods appear first in declared order."""
    try:
        return _METHOD_ORDER.index(method)
    except ValueError:
        return len(_METHOD_ORDER)

def _parse_setting(setting: str) -> tuple[float | None, float | None]:
    """Extract alpha and straggler_rate from a setting string."""
    alpha: float | None = None
    straggler_rate: float | None = None
    if pd.isna(setting) or setting == '':
        return (alpha, straggler_rate)
    for part in str(setting).split(';'):
        if '=' not in part:
            continue
        key, _, val = part.partition('=')
        try:
            if key.strip() == 'alpha':
                alpha = float(val.strip())
            elif key.strip() == 'straggler_rate':
                straggler_rate = float(val.strip())
        except ValueError:
            pass
    return (alpha, straggler_rate)

def _condition_key(row: pd.Series) -> tuple[float | None, float | None]:
    """Extract alpha and straggler_rate from a dataframe row."""
    if 'setting' in row.index:
        return _parse_setting(row['setting'])
    alpha_val = row.get('alpha', None)
    sr_val = row.get('straggler_rate', None)
    alpha = float(alpha_val) if alpha_val is not None and (not (isinstance(alpha_val, float) and np.isnan(alpha_val))) else None
    sr = float(sr_val) if sr_val is not None and (not (isinstance(sr_val, float) and np.isnan(sr_val))) else None
    return (alpha, sr)

def _create_convergence_plots() -> None:
    """Create per-condition convergence line plots from round_accuracies.csv."""
    if not os.path.exists('round_accuracies.csv'):
        warnings.warn('round_accuracies.csv not found; skipping convergence plots.')
        return
    df = pd.read_csv('round_accuracies.csv')
    required_cols = {'method', 'setting', 'seed', 'round', 'accuracy'}
    if not required_cols.issubset(df.columns):
        missing = required_cols - set(df.columns)
        warnings.warn(f'round_accuracies.csv missing required columns {missing}; skipping convergence plots.')
        return
    conditions: set[tuple[str, str]] = set()
    cond_labels: list[tuple[tuple[str, str], float | None, float | None]] = []
    for _, row in df.iterrows():
        alpha, sr = _condition_key(row)
        a_str = str(alpha) if alpha is not None else ''
        sr_str = str(sr) if sr is not None else ''
        cond = (a_str, sr_str)
        if cond not in conditions:
            conditions.add(cond)
            cond_labels.append((cond, alpha, sr))
    for (alpha_str, sr_str), alpha_val, sr_val in cond_labels:
        mask = np.zeros(len(df), dtype=bool)
        for idx, row in df.iterrows():
            a, s = _condition_key(row)
            a_str_row = str(a) if a is not None else ''
            s_str_row = str(s) if s is not None else ''
            if a_str_row == alpha_str and s_str_row == sr_str:
                mask[idx] = True
        sub = df[mask].copy()
        if sub.empty:
            continue
        methods = sorted(sub['method'].unique(), key=_method_sort_key)
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for method in methods:
            mdata = sub[sub['method'] == method]
            grouped = mdata.groupby('round')['accuracy']
            means = grouped.mean()
            stds = grouped.std().fillna(0)
            rounds = means.index.values
            colour = _colour_for(method)
            ax.plot(rounds, means.values, label=method, color=colour, linewidth=1.5)
            ax.fill_between(rounds, means.values - stds.values, means.values + stds.values, alpha=_BAND_ALPHA, color=colour)
        title = f'Convergence: alpha={alpha_str}, straggler_rate={sr_str}'
        ax.set_title(title)
        ax.set_xlabel('Round')
        ax.set_ylabel('Test Accuracy')
        ax.legend()
        fig.tight_layout()
        safe_a = alpha_str.replace('.', '_').replace('-', 'neg') if alpha_str else 'all'
        safe_s = sr_str.replace('.', '_').replace('-', 'neg') if sr_str else 'all'
        fname = f'figures/convergence_alpha{safe_a}_straggler{safe_s}.png'
        fig.savefig(fname, dpi=_DPI)
        plt.close(fig)

def _save_grouped_bar_chart(valid: pd.DataFrame, methods: list[str], settings_list: np.ndarray, metric: str, ylabel: str, title: str, filename: str, has_settings: bool, use_std_dev: bool=False) -> None:
    """Create and save a grouped bar chart for a single metric."""
    if metric not in valid.columns:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    n_methods = len(methods)
    n_settings = len(settings_list)
    x = np.arange(n_settings)
    for i, method in enumerate(methods):
        offsets = np.linspace(-(_BAR_WIDTH * n_methods) / 2 + _BAR_WIDTH / 2, _BAR_WIDTH * n_methods / 2 - _BAR_WIDTH / 2, n_methods)
        positions = x + offsets[i]
        vals: list[float] = []
        errs: list[float] = []
        for s_idx in range(n_settings):
            if has_settings:
                row = valid[(valid['method'] == method) & (valid['setting'] == settings_list[s_idx])]
            else:
                row = valid[valid['method'] == method]
            if row.empty:
                vals.append(0.0)
                errs.append(0.0)
                continue
            val = row[metric].mean()
            vals.append(float(val) if not np.isnan(val) else 0.0)
            if use_std_dev and 'std_dev' in row.columns:
                std_vals = row['std_dev'].dropna()
                errs.append(float(std_vals.mean()) if len(std_vals) > 0 else 0.0)
            elif len(row) > 1:
                std_val = row[metric].std(ddof=0)
                errs.append(float(std_val) if not np.isnan(std_val) else 0.0)
            else:
                errs.append(0.0)
        colour = _colour_for(method)
        ax.bar(positions, vals, _BAR_WIDTH, label=method, color=colour, yerr=errs, capsize=3)
    if has_settings:
        ax.set_xticks(x)
        ax.set_xticklabels([str(s) for s in settings_list], rotation=45, ha='right')
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.legend()
    fig.tight_layout()
    fig.savefig(filename, dpi=_DPI)
    plt.close(fig)

def _create_summary_bar_charts(df: pd.DataFrame) -> None:
    """Create grouped bar charts comparing methods across settings for all metrics."""
    has_settings = 'setting' in df.columns and df['setting'].notna().any()
    if has_settings:
        df = df.copy()
        valid = df[df['setting'].notna() & (df['setting'] != '')].copy()
        if valid.empty:
            return
        settings_list = valid['setting'].unique()
        methods = sorted(valid['method'].unique(), key=_method_sort_key)
    else:
        valid = df.copy()
        if valid.empty:
            return
        methods = sorted(valid['method'].unique(), key=_method_sort_key)
        settings_list = np.array(['Default'])
    _save_grouped_bar_chart(valid, methods, settings_list, metric='test_accuracy', ylabel='Test Accuracy', title='Final Test Accuracy by Method and Setting', filename='figures/accuracy_comparison.png', has_settings=has_settings, use_std_dev=True)
    _save_grouped_bar_chart(valid, methods, settings_list, metric='accuracy_std', ylabel='Accuracy Std', title='Accuracy Standard Deviation by Method and Setting', filename='figures/accuracy_std_comparison.png', has_settings=has_settings)
    _save_grouped_bar_chart(valid, methods, settings_list, metric='rounds_to_target', ylabel='Rounds to Target', title='Rounds to Target Accuracy by Method and Setting', filename='figures/rounds_to_target_comparison.png', has_settings=has_settings)

def create_figures() -> None:
    """Reads 'results.csv' from the current working directory and 'round_accuracies.csv' from the current working directory. Creates the 'figures/' directory if it does not exist and writes PNG plots into it. If 'round_accuracies.csv' exists (with columns 'method', 'setting', 'seed', 'round', 'accuracy'), produces per-condition convergence line plots: for each unique (alpha, straggler_rate) condition parsed from the 'setting' column, a single figure overlaying mean test accuracy across repetitions for each method (FedAvg, FedProx_mu_0.01, FedProx_mu_0.1, AdaptiveFedProx), with shaded standard-deviation bands. Each such figure is saved as 'figures/convergence_alpha{alpha}_straggler{rate}.png'. Regardless of whether round_accuracies.csv is present, always produces summary bar-chart figures from 'results.csv': (1) a grouped bar chart of final test_accuracy per method across settings with error bars from std_dev, saved as 'figures/accuracy_comparison.png'; (2) a grouped bar chart of accuracy_std per method across settings, saved as 'figures/accuracy_std_comparison.png'; (3) a grouped bar chart of rounds_to_target per method across settings, saved as 'figures/rounds_to_target_comparison.png'. The 'setting' column in results.csv is parsed with keys 'key=value;key=value' to extract 'alpha' and 'straggler_rate' as grouping dimensions. Uses a consistent colour and marker scheme across all figures so that methods are visually comparable. If results.csv is missing, raises FileNotFoundError. If results.csv is empty or has no recognisable data rows, returns silently without writing figures."""
    if not os.path.exists('results.csv'):
        raise FileNotFoundError('results.csv not found in the current working directory.')
    df = pd.read_csv('results.csv')
    if df.empty or len(df) == 0:
        return
    if 'method' not in df.columns:
        return
    os.makedirs('figures', exist_ok=True)
    _create_convergence_plots()
    _create_summary_bar_charts(df)
