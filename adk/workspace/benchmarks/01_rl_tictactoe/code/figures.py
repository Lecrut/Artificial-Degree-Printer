"""Reads results.csv and generates publication-quality figures including win-rate heatmaps over the hyperparameter grid and baseline comparison bar-charts saved into the figures/ directory."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
FIGURES_DIR: str = 'figures'
RESULTS_CSV: str = 'results.csv'
METHOD_PROPOSAL: str = 'q_learning'
METHOD_BASELINE: str = 'randomized_q'
METRIC_PRIMARY: str = 'win_rate'
SETTING_KEYS: list[str] = ['learning_rate', 'epsilon', 'gamma']
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 6.0
_CM_Q: str = 'YlOrRd'
_CM_B: str = 'Blues'
_BAR_COLORS: tuple[str, str] = ('#4C72B0', '#DD8452')
_DPI: int = 150

def _parse_setting(setting: str) -> dict[str, float]:
    """Parse a semicolon-delimited setting string into key-value float pairs."""
    if pd.isna(setting) or str(setting).strip() == '':
        return {}
    result: dict[str, float] = {}
    for pair in str(setting).split(';'):
        if '=' in pair:
            k, v = pair.split('=', 1)
            result[k.strip()] = float(v.strip())
    return result

def generate_figures() -> None:
    """Read results.csv and write publication-quality figures into figures/.

    Generates (1) win-rate heatmaps over the hyperparameter grid for q_learning
    and (2) a grouped bar-chart comparing q_learning (best config) vs baseline.
    Raises FileNotFoundError if results.csv does not exist.
    """
    if not os.path.exists(RESULTS_CSV):
        raise FileNotFoundError(f"Results file '{RESULTS_CSV}' not found.")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = pd.read_csv(RESULTS_CSV)
    df['setting_dict'] = df['setting'].apply(_parse_setting)
    for key in SETTING_KEYS:
        df[key] = df['setting_dict'].apply(lambda d, k=key: d.get(k, np.nan))
    sns.set_theme(style='whitegrid')
    _generate_heatmaps(df)
    _generate_comparison_bar_chart(df)

def _generate_heatmaps(df: pd.DataFrame) -> None:
    """Generate win-rate heatmaps over the hyperparameter grid for both methods.

    For each method, filters rows where metric == win_rate, then produces
    2-D heatmaps for every pair of setting keys sliced by the third key.
    """
    wr_df = df[df['metric'] == METRIC_PRIMARY].copy()
    has_setting = wr_df['setting'].notna().any() and (wr_df['setting'].astype(str).str.strip() != '').any()
    if not has_setting:
        return
    df_agg = wr_df[wr_df['setting'].notna() & (wr_df['setting'].astype(str).str.strip() != '')]
    if df_agg.empty:
        return
    for method_name in [METHOD_PROPOSAL, METHOD_BASELINE]:
        method_df = df_agg[df_agg['method'] == method_name]
        if method_df.empty:
            continue
        for fixed_key in SETTING_KEYS:
            var_keys = [k for k in SETTING_KEYS if k != fixed_key]
            if len(var_keys) < 2:
                continue
            x_key, y_key = (var_keys[0], var_keys[1])
            for fixed_val in sorted(method_df[fixed_key].dropna().unique()):
                subset = method_df[method_df[fixed_key] == fixed_val]
                if subset.empty:
                    continue
                pivot = subset.pivot_table(values='value', index=y_key, columns=x_key, aggfunc='mean')
                if pivot.empty:
                    continue
                cm = _CM_Q if method_name == METHOD_PROPOSAL else _CM_B
                fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
                sns.heatmap(pivot, annot=True, fmt='.3f', cmap=cm, ax=ax, linewidths=0.5)
                ax.set_title(f'{method_name}: {METRIC_PRIMARY} ({x_key} vs {y_key} at {fixed_key}={fixed_val:g})')
                ax.set_xlabel(x_key)
                ax.set_ylabel(y_key)
                plt.tight_layout()
                safe_metric = METRIC_PRIMARY.replace('_', '-')
                fname = f'heatmap_{method_name}_{safe_metric}_{fixed_key}{fixed_val:g}.png'
                fig.savefig(os.path.join(FIGURES_DIR, fname), dpi=_DPI)
                plt.close(fig)

def _generate_comparison_bar_chart(df: pd.DataFrame) -> None:
    """Generate grouped bar-chart of aggregate metrics between q_learning
    at its best configuration (single hyperparameter combination with highest
    mean win_rate) and baseline.
    """
    metrics = ['win_rate', 'draw_rate', 'loss_rate']
    available_metrics = [m for m in metrics if m in df['metric'].unique()]
    if not available_metrics:
        return
    bar_data: list[dict[str, object]] = []
    agg_df = df[df['setting'].isna() | (df['setting'].astype(str).str.strip() == '')]
    for method_name in [METHOD_PROPOSAL, METHOD_BASELINE]:
        method_agg = agg_df[agg_df['method'] == method_name]
        if method_agg.empty:
            method_agg = df[df['method'] == method_name]
        if method_agg.empty:
            continue
        if method_name == METHOD_PROPOSAL:
            setting_df = df[(df['method'] == METHOD_PROPOSAL) & df['setting'].notna() & (df['setting'].astype(str).str.strip() != '') & (df['metric'] == METRIC_PRIMARY)]
            if not setting_df.empty:
                group_cols = [k for k in SETTING_KEYS if k in setting_df.columns]
                if group_cols:
                    config_means = setting_df.groupby(group_cols)['value'].mean()
                    if not config_means.empty:
                        best_key = config_means.idxmax()
                        if not isinstance(best_key, tuple):
                            best_key = (best_key,)
                        best_config_mask = np.ones(len(setting_df), dtype=bool)
                        for col, val in zip(group_cols, best_key):
                            best_config_mask &= setting_df[col] == val
                        best_config_df = setting_df[best_config_mask]
                        method_agg = best_config_df[best_config_df['metric'].isin(available_metrics)]
        for metric in available_metrics:
            metric_rows = method_agg[method_agg['metric'] == metric]
            if metric_rows.empty:
                continue
            mean_val = float(metric_rows['value'].mean())
            if 'std_dev' in metric_rows.columns:
                std_series = metric_rows['std_dev']
                std_val = float(std_series.mean()) if std_series.notna().any() else 0.0
            else:
                raw_std = metric_rows['value'].std()
                std_val = float(raw_std) if not np.isnan(raw_std) else 0.0
            if 'n_runs' in metric_rows.columns:
                n_runs_mean = metric_rows['n_runs'].mean()
                n_runs_val = int(n_runs_mean) if not pd.isna(n_runs_mean) else len(metric_rows)
            else:
                n_runs_val = len(metric_rows)
            bar_data.append({'method': method_name, 'metric': metric, 'mean': mean_val, 'std': std_val, 'n_runs': n_runs_val})
    if not bar_data:
        return
    bar_df = pd.DataFrame(bar_data)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    methods_present = bar_df['method'].unique()
    n_methods = len(methods_present)
    n_metrics = len(available_metrics)
    bar_width = 0.35 / max(n_methods, 1)
    x = np.arange(n_metrics)
    for idx, method_name in enumerate(methods_present):
        method_bars = bar_df[bar_df['method'] == method_name]
        means: list[float] = []
        stds: list[float] = []
        for metric in available_metrics:
            row = method_bars[method_bars['metric'] == metric]
            means.append(float(row['mean'].iloc[0]) if not row.empty else 0.0)
            stds.append(float(row['std'].iloc[0]) if not row.empty else 0.0)
        offset = (idx - (n_methods - 1) / 2.0) * bar_width
        color = _BAR_COLORS[idx % len(_BAR_COLORS)]
        ax.bar(x + offset, means, bar_width, yerr=stds, label=str(method_name), color=color, capsize=3, edgecolor='black', linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(available_metrics)
    ax.set_ylabel('Rate')
    ax.set_title('Outcome Rates: Q-Learning (best config) vs Baseline')
    ax.legend()
    ax.set_ylim(0, 1.05)
    plt.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, 'comparison_bar_chart.png'), dpi=_DPI)
    plt.close(fig)
