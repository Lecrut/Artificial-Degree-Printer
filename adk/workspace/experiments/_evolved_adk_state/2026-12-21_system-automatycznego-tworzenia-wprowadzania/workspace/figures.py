"""Reads results.csv produced by experiment.py and generates all thesis figures (pipeline execution time, verification pass rates, error recovery rate, retry distribution) into the figures/ directory."""
import os
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns

def generate_figures() -> None:
    """Reads 'results.csv' from the workspace root (columns: method, metric, value, optionally std_dev, n_runs, setting) and writes PNG figures into the 'figures/' directory, creating it if it does not exist. Produces the following charts: (1) verification_pass_rate comparison between 'task_graph_pipeline' and 'linear_pipeline' as a grouped bar chart saved to 'figures/verification_pass_rate.png'; (2) execution_time comparison as a grouped bar chart with optional error bars (std_dev) saved to 'figures/execution_time.png'; (3) error_recovery_rate comparison as a grouped bar chart saved to 'figures/error_recovery_rate.png'; (4) a per-setting breakdown of verification_pass_rate for each method (grouped by setting key=value combinations) saved to 'figures/verification_pass_rate_by_setting.png'. Each chart uses clear axis labels, a legend, and a title. The function is idempotent: calling it multiple times overwrites previous figures. If 'results.csv' does not exist or is empty the function returns without error, producing no figures. Two calls with the same results.csv produce identical figures."""
    _CSV_PATH = 'results.csv'
    _FIG_DIR = 'figures'
    _FIG_WIDTH = 8
    _FIG_HEIGHT = 5
    _DPI = 150
    _BAR_ALPHA = 0.85
    _ERROR_CAP = 0.25
    if not os.path.isfile(_CSV_PATH):
        return
    df = pd.read_csv(_CSV_PATH)
    if df.empty:
        return
    os.makedirs(_FIG_DIR, exist_ok=True)
    methods = df['method'].unique().tolist()
    metrics = df['metric'].unique().tolist()
    for metric in metrics:
        metric_df = df[df['metric'] == metric]
        if metric_df.empty:
            continue
        agg_df = metric_df[metric_df['setting'].isna()] if 'setting' in metric_df.columns else metric_df.copy()
        if agg_df.empty:
            agg_df = metric_df.groupby('method').agg({'value': 'mean', **({'std_dev': 'mean'} if 'std_dev' in metric_df.columns else {})}).reset_index()
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        sns.barplot(data=agg_df, x='method', y='value', hue='method', ax=ax, palette='colorblind', alpha=_BAR_ALPHA, legend=False, errorbar='sd' if 'std_dev' in agg_df.columns else None, capsize=_ERROR_CAP)
        ax.set_title(metric.replace('_', ' ').title())
        ax.set_xlabel('Method')
        ax.set_ylabel(metric.replace('_', ' ').title())
        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(handles, labels, loc='best')
        fig.tight_layout()
        safe_name = metric.replace(' ', '_').replace('/', '_')
        fig.savefig(os.path.join(_FIG_DIR, f'{safe_name}.png'), dpi=_DPI)
        plt.close(fig)
    if 'verification_pass_rate' in df['metric'].unique() and 'setting' in df.columns:
        setting_df = df[(df['metric'] == 'verification_pass_rate') & df['setting'].notna()]
        if not setting_df.empty:
            fig, ax = plt.subplots(figsize=(10, 6))
            sns.barplot(data=setting_df, x='setting', y='value', hue='method', ax=ax, palette='colorblind', alpha=_BAR_ALPHA)
            ax.set_title('Verification Pass Rate by Setting')
            ax.set_xlabel('Setting')
            ax.set_ylabel('Verification Pass Rate')
            ax.legend(title='Method', loc='best')
            ax.tick_params(axis='x', rotation=45)
            fig.tight_layout()
            fig.savefig(os.path.join(_FIG_DIR, 'verification_pass_rate_by_setting.png'), dpi=_DPI)
            plt.close(fig)
