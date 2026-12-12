"""Read results.csv and produce publication-quality figures into figures/ directory."""
import os
from typing import List
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from scipy import stats as scipy_stats
FIGURES_DIR: str = 'figures'
RESULTS_CSV: str = 'results.csv'

def plot_results() -> None:
    """Read results.csv and write publication-quality figures into figures/."""
    os.makedirs(FIGURES_DIR, exist_ok=True)
    if not os.path.exists(RESULTS_CSV):
        raise FileNotFoundError(f'Results file not found: {RESULTS_CSV}')
    results_df = pd.read_csv(RESULTS_CSV)
    if results_df.empty:
        raise FileNotFoundError(f'Results file is empty: {RESULTS_CSV}')
    required_cols = {'method', 'metric', 'value'}
    if not required_cols.issubset(set(results_df.columns)):
        raise ValueError(f'Missing required columns: {required_cols}')
    f1_df = results_df[results_df['metric'] == 'f1_score'].copy()
    if f1_df.empty:
        raise ValueError('No f1_score metric found in results.csv')
    _plot_f1_comparison(f1_df)
    _plot_variability_analysis(results_df)

def _get_ci_bounds(mean: float, std: float, n: int) -> tuple[float, float]:
    """Return CI lower and upper bounds using t-distribution."""
    from parameters import CONFIDENCE_LEVEL
    if n <= 1 or std == 0:
        return (mean, mean)
    ci = scipy_stats.t.interval(CONFIDENCE_LEVEL, df=n - 1, loc=mean, scale=std / np.sqrt(n))
    return (ci[0], ci[1])

def _setup_style() -> None:
    """Apply a clean, consistent publication style."""
    sns.set_style('whitegrid')
    plt.rcParams.update({'figure.dpi': 150, 'savefig.dpi': 300, 'savefig.bbox': 'tight', 'font.size': 11, 'axes.titlesize': 13, 'axes.labelsize': 12, 'legend.fontsize': 10})

def _plot_f1_comparison(f1_df: pd.DataFrame) -> None:
    """Create grouped bar chart comparing F1 scores between methods."""
    _setup_style()
    methods = sorted(f1_df['method'].unique())
    has_settings = 'setting' in f1_df.columns and f1_df['setting'].notna().any()
    if has_settings:
        settings = sorted(f1_df['setting'].dropna().unique())
        agg_df = f1_df[f1_df['setting'].isna()]
        per_setting_df = f1_df[f1_df['setting'].notna()]
        if agg_df.empty:
            raise ValueError('No aggregate F1 rows found (empty setting)')
        n_settings = len(settings)
        ncols = min(n_settings, 4)
        nrows = (n_settings + ncols - 1) // ncols
        fig, axes = plt.subplots(nrows, ncols, figsize=(5 * ncols, 4 * nrows), squeeze=False, constrained_layout=True)
        axes_flat = axes.flatten()
        _draw_grouped_bars(axes_flat[0], agg_df, methods, title='Overall F1 Score Comparison')
        for idx, setting in enumerate(settings):
            ax = axes_flat[idx + 1] if idx + 1 < len(axes_flat) else None
            if ax is None:
                continue
            sub_df = per_setting_df[per_setting_df['setting'] == setting]
            sub_agg = f1_df[f1_df['setting'] == setting]
            _draw_grouped_bars(ax, sub_agg, methods, title=f'Setting: {setting}')
        for idx in range(n_settings + 1, len(axes_flat)):
            axes_flat[idx].set_visible(False)
        fig.suptitle('F1 Score Comparison: Random Subspace vs Z-Score', y=1.02, fontsize=14, fontweight='bold')
        fig.savefig(os.path.join(FIGURES_DIR, 'f1_comparison.png'))
        plt.close(fig)
    else:
        fig, ax = plt.subplots(figsize=(7, 5), constrained_layout=True)
        _draw_grouped_bars(ax, f1_df, methods, title='F1 Score Comparison')
        fig.savefig(os.path.join(FIGURES_DIR, 'f1_comparison.png'))
        plt.close(fig)

def _draw_grouped_bars(ax: matplotlib.axes.Axes, df: pd.DataFrame, methods: List[str], title: str='') -> None:
    """Draw a grouped bar chart with 95% CI error bars for given methods."""
    palette = sns.color_palette('colorblind', len(methods))
    positions = np.arange(len(methods))
    bar_width = 0.5
    means: List[float] = []
    ci_lower: List[float] = []
    ci_upper: List[float] = []
    for i, method in enumerate(methods):
        method_df = df[df['method'] == method]
        if method_df.empty:
            means.append(0.0)
            ci_lower.append(0.0)
            ci_upper.append(0.0)
            continue
        mean_val = float(method_df['value'].mean())
        means.append(mean_val)
        if 'std_dev' in method_df.columns and 'n_runs' in method_df.columns:
            std_val = float(method_df['std_dev'].mean())
            n_val = int(method_df['n_runs'].mean())
            lo, hi = _get_ci_bounds(mean_val, std_val, n_val)
            ci_lower.append(lo)
            ci_upper.append(hi)
        elif 'std_f1' in method_df.columns:
            std_val = float(method_df['std_f1'].mean())
            n_val = int(method_df.get('n_runs', pd.Series([1])).mean())
            lo, hi = _get_ci_bounds(mean_val, std_val, max(n_val, 1))
            ci_lower.append(lo)
            ci_upper.append(hi)
        else:
            ci_lower.append(mean_val)
            ci_upper.append(mean_val)
    err_low = [m - lo for m, lo in zip(means, ci_lower)]
    err_high = [hi - m for m, hi in zip(means, ci_upper)]
    bars = ax.bar(positions, means, bar_width, yerr=[err_low, err_high], capsize=5, color=palette, edgecolor='black', linewidth=0.6, label=methods, error_kw={'elinewidth': 1.2, 'capthick': 1.2})
    for bar, mean_val in zip(bars, means):
        x_pos = float(bar.get_x() + bar.get_width() / 2)
        y_pos = float(bar.get_height()) + 0.01
        ax.text(x_pos, y_pos, f'{mean_val:.3f}', ha='center', va='bottom', fontsize=9)
    ax.set_xticks(positions)
    ax.set_xticklabels(methods, rotation=15, ha='right')
    ax.set_ylabel('F1 Score')
    ax.set_title(title)
    ax.set_ylim(0, max(1.05, max(means) * 1.25 if means else 1.05))
    ax.legend(loc='upper right', framealpha=0.8)

def _plot_variability_analysis(results_df: pd.DataFrame) -> None:
    """Create variability analysis plot showing std_f1 per method."""
    _setup_style()
    std_col = None
    for col in ('std_f1', 'std_dev'):
        if col in results_df.columns:
            std_col = col
            break
    if std_col is None:
        raise ValueError('No std_f1 or std_dev column found in results.csv')
    f1_rows = results_df[results_df['metric'] == 'f1_score'].copy()
    if f1_rows.empty:
        raise ValueError('No f1_score rows for variability analysis')
    methods = sorted(f1_rows['method'].unique())
    has_settings = 'setting' in f1_rows.columns and f1_rows['setting'].notna().any()
    if has_settings:
        settings = sorted(f1_rows['setting'].dropna().unique())
        plot_data = []
        labels = []
        for method in methods:
            for setting in settings:
                subset = f1_rows[(f1_rows['method'] == method) & (f1_rows['setting'] == setting)]
                if not subset.empty:
                    val = float(subset[std_col].mean())
                    plot_data.append(val)
                    labels.append(f'{method}\n{setting}')
        for method in methods:
            agg = f1_rows[(f1_rows['method'] == method) & f1_rows['setting'].isna()]
            if not agg.empty:
                val = float(agg[std_col].mean())
                plot_data.append(val)
                labels.append(f'{method}\n[ALL]')
        if not plot_data:
            raise ValueError('No data points for variability analysis')
        fig, ax = plt.subplots(figsize=(max(10, len(plot_data) * 1.2), 6), constrained_layout=True)
        sns.boxplot(x=[l.split('\n')[1] for l in labels], y=plot_data, hue=[l.split('\n')[0] for l in labels], ax=ax, palette='colorblind')
        ax.set_ylabel('Standard Deviation of F1 Score')
        ax.set_xlabel('Setting')
        ax.set_title('Variability Analysis: Std F1 per Method Across Settings')
        ax.tick_params(axis='x', rotation=30)
        ax.legend(title='Method', loc='upper right')
        fig.savefig(os.path.join(FIGURES_DIR, 'variability_analysis.png'))
        plt.close(fig)
    else:
        fig, ax = plt.subplots(figsize=(7, 5), constrained_layout=True)
        palette = sns.color_palette('colorblind', len(methods))
        positions = np.arange(len(methods))
        std_vals = []
        for method in methods:
            method_df = f1_rows[f1_rows['method'] == method]
            std_vals.append(float(method_df[std_col].mean()))
        ax.bar(positions, std_vals, 0.5, color=palette, edgecolor='black', linewidth=0.6, label=methods)
        for i, (pos, val) in enumerate(zip(positions, std_vals)):
            ax.text(float(pos), val + 0.005, f'{val:.4f}', ha='center', va='bottom', fontsize=9)
        ax.set_xticks(positions)
        ax.set_xticklabels(methods)
        ax.set_ylabel('Standard Deviation of F1 Score')
        ax.set_title('Variability Analysis: F1 Score Standard Deviation by Method')
        ax.set_ylim(0, max(std_vals) * 1.3 if std_vals else 1.0)
        ax.legend()
        fig.savefig(os.path.join(FIGURES_DIR, 'variability_analysis.png'))
        plt.close(fig)
