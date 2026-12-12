"""Reads results.csv from the workspace root and generates diagnostic figures into the figures/ directory: win-rate distributions by parameter configuration, convergence episode counts, box-plot comparisons between methods, and seed sensitivity analysis."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import matplotlib.lines as ml
import seaborn as sns

_RESULTS_CSV: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_WIN_RATE: str = 'win_rate'
_CONVERGENCE_EPISODES: str = 'convergence_episodes'
_METHOD: str = 'method'
_SETTING: str = 'setting'
_VALUE: str = 'value'
_STD_DEV: str = 'std_dev'
_N_RUNS: str = 'n_runs'
_FIG_DPI: int = 150
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 6.0


def generate_figures() -> None:
    """Reads results.csv from the workspace root (path given by _RESULTS_CSV) and writes diagnostic figures into the figures/ directory (path given by _FIGURES_DIR), creating the directory if it does not exist. Uses pandas to load the CSV and seaborn/matplotlib for plotting. Produces the following figures, each saved as a PNG at _FIG_DPI resolution with dimensions _FIG_WIDTH x _FIG_HEIGHT inches:

    1. figures/win_rate_comparison.png — Box-plot comparing win_rate across methods (e.g. q_learning vs random) using the aggregate rows (where setting is empty). The x-axis labels methods, the y-axis shows win_rate in [0, 1]. If std_dev is available it may be overlaid as error bars on a separate bar chart; otherwise a pure box-plot of per-seed win_rate values is drawn.

    2. figures/win_rate_by_setting.png — For each method, a grouped bar chart or violin plot showing the distribution of win_rate across different settings (parameter configurations found in the setting column). Each setting is a distinct group on the x-axis; the y-axis shows win_rate in [0, 1]. A horizontal dashed line at 0.9 marks the 90% success threshold.

    3. figures/convergence_episodes.png — Bar chart or violin plot showing convergence_episodes by method and setting. Lower is better. If convergence_episodes is not available for some methods (e.g. random baseline), those bars are omitted or shown at zero with a note.

    4. figures/seed_sensitivity.png — For each method, a plot showing per-seed win_rate (or convergence_episodes) variability: e.g. a strip-plot or point-plot with mean marked by a horizontal line, grouped by setting. This visualises how sensitive results are to the random seed.

    If results.csv is missing or empty, the function returns without error (no figures are produced). Column names match those written by experiment_runner.py: method, metric, value, std_dev, n_runs, setting. The function uses the constant metric names _WIN_RATE and _CONVERGENCE_EPISODES to filter rows. No return value; side effects are limited to creating the figures/ directory and writing PNG files into it. Calling the function multiple times overwrites previous figures."""
    _METRIC = 'metric'
    _THRESHOLD = 0.9
    if not os.path.isfile(_RESULTS_CSV):
        return
    try:
        df = pd.read_csv(_RESULTS_CSV)
    except pd.errors.EmptyDataError:
        return
    if df.empty:
        return
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    win_rate_df = df[df[_METRIC] == _WIN_RATE]
    if _SETTING in win_rate_df.columns:
        aggregate_mask = win_rate_df[_SETTING].isna() | (win_rate_df[_SETTING].astype(str).str.strip() == '')
    else:
        aggregate_mask = pd.Series(True, index=win_rate_df.index)
    win_rate_aggregate = win_rate_df[aggregate_mask]
    if not win_rate_aggregate.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        methods = sorted(win_rate_aggregate[_METHOD].unique())
        sns.boxplot(data=win_rate_aggregate, x=_METHOD, y=_VALUE, order=methods, ax=ax)
        ax.set_ylabel('win_rate')
        ax.set_xlabel('method')
        ax.set_title('Win-rate comparison across methods (aggregate)')
        ax.set_ylim(0, 1)
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'win_rate_comparison.png'), dpi=_FIG_DPI)
        plt.close(fig)
    if _SETTING in win_rate_df.columns:
        settings_mask = win_rate_df[_SETTING].notna() & (win_rate_df[_SETTING].astype(str).str.strip() != '')
    else:
        settings_mask = pd.Series(False, index=win_rate_df.index)
    win_rate_settings = win_rate_df[settings_mask]
    if not win_rate_settings.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        sns.violinplot(data=win_rate_settings, x=_SETTING, y=_VALUE, hue=_METHOD, split=True, ax=ax)
        ax.axhline(y=_THRESHOLD, color='red', linestyle='--', linewidth=1.5, label='90% threshold')
        ax.set_ylabel('win_rate')
        ax.set_xlabel('setting')
        ax.set_title('Win-rate by parameter configuration')
        ax.set_ylim(0, 1)
        ax.legend(title='method', bbox_to_anchor=(1.05, 1), loc='upper left')
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'win_rate_by_setting.png'), dpi=_FIG_DPI)
        plt.close(fig)
    conv_df = df[df[_METRIC] == _CONVERGENCE_EPISODES]
    if not conv_df.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        methods_conv = sorted(conv_df[_METHOD].unique())
        sns.violinplot(data=conv_df, x=_METHOD, y=_VALUE, hue=_METHOD, order=methods_conv, legend=False, ax=ax)
        ax.set_ylabel('convergence_episodes')
        ax.set_xlabel('method')
        ax.set_title('Convergence episodes by method')
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'convergence_episodes.png'), dpi=_FIG_DPI)
        plt.close(fig)
    if not win_rate_df.empty:
        has_setting = _SETTING in win_rate_df.columns and win_rate_df[_SETTING].notna().any()
        if has_setting:
            win_rate_sens = win_rate_df[win_rate_df[_SETTING].notna() & (win_rate_df[_SETTING].astype(str).str.strip() != '')].copy()
        else:
            win_rate_sens = win_rate_df.copy()
            win_rate_sens[_SETTING] = 'all'
        if win_rate_sens.empty:
            return
        settings_vals = sorted(win_rate_sens[_SETTING].unique())
        methods_vals = sorted(win_rate_sens[_METHOD].unique())
        n_settings = len(settings_vals)
        n_methods = len(methods_vals)
        group_width = 0.8
        group_sep = float(n_methods * group_width) + 1.5
        x_offset = group_width / (2.0 * n_methods) * 0.8
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for si, setting in enumerate(settings_vals):
            group_start = si * group_sep
            setting_data = win_rate_sens[win_rate_sens[_SETTING] == setting]
            means = setting_data.groupby(_METHOD)[_VALUE].mean()
            for mi, method in enumerate(methods_vals):
                method_data = setting_data[setting_data[_METHOD] == method]
                x_pos = group_start + mi * group_width + group_width / 2.0
                x_left = x_pos - x_offset
                x_right = x_pos + x_offset
                if method in means.index:
                    mean_val = float(means[method])
                    ax.plot([x_left, x_right], [mean_val, mean_val], color='red', linestyle='-', linewidth=1.5, alpha=0.7)
                x_vals = np.full(len(method_data), x_pos)
                y_vals = method_data[_VALUE].values
                ax.scatter(x_vals, y_vals, color='steelblue', alpha=0.6, s=20)
        group_midpoints = [si * group_sep + (n_methods * group_width) / 2.0 for si in range(n_settings)]
        ax.set_xticks(group_midpoints)
        ax.set_xticklabels([str(s) for s in settings_vals])
        ax.set_ylabel('win_rate')
        ax.set_xlabel('setting')
        ax.set_title('Seed sensitivity analysis (win_rate)')
        ax.set_ylim(0, 1)
        legend_elements = [
            ml.Line2D([0], [0], marker='o', color='w', markerfacecolor='steelblue', markersize=6, linestyle='', label='per-seed win_rate'),
            ml.Line2D([0], [0], color='red', linewidth=1.5, label='group mean'),
        ]
        ax.legend(handles=legend_elements, loc='upper right')
        fig.tight_layout()
        fig.savefig(os.path.join(_FIGURES_DIR, 'seed_sensitivity.png'), dpi=_FIG_DPI)
        plt.close(fig)
