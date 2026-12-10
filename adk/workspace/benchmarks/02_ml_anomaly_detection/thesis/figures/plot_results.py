"""Reads results.csv and produces publication-quality figures: F1 comparison bar chart, per-anomaly-type breakdown, and score distributions."""
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import os

def generate_figures() -> None:
    """Reads results.csv from the workspace root and produces publication-quality figures into the figures/ directory."""
    _FIG_WIDTH = 8.0
    _FIG_HEIGHT = 5.0
    _BAR_WIDTH = 0.35
    _DPI = 200
    _COLORS = ['#4C72B0', '#DD8452']
    sns.set_theme(style='whitegrid', palette='muted')
    csv_path = os.path.join(os.path.dirname(__file__), '..', 'results.csv')
    csv_path = os.path.normpath(csv_path)
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f'results.csv not found at {csv_path}')
    df = pd.read_csv(csv_path)
    if df.empty:
        raise FileNotFoundError('results.csv is empty')
    out_dir = os.path.dirname(os.path.abspath(__file__))
    os.makedirs(out_dir, exist_ok=True)
    methods = sorted(df['method'].unique())
    f1_df = df[df['metric'] == 'f1_score'].copy()
    if f1_df.empty:
        f1_df = df.copy()
    if 'setting' in f1_df.columns:
        f1_agg = f1_df.groupby('method')['value'].agg(['mean', 'std']).reset_index()
    else:
        f1_agg = f1_df.groupby('method')['value'].agg(['mean', 'std']).reset_index()
    f1_agg['std'] = f1_agg['std'].fillna(0.0)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x = np.arange(len(f1_agg))
    ax.bar(x, f1_agg['mean'], yerr=f1_agg['std'], capsize=5, width=_BAR_WIDTH, color=_COLORS[:len(f1_agg)], edgecolor='black', linewidth=0.5)
    ax.set_xticks(x)
    ax.set_xticklabels(f1_agg['method'], fontsize=11)
    ax.set_ylabel('F1 Score', fontsize=12)
    ax.set_title('F1 Score Comparison Between Methods', fontsize=13, fontweight='bold')
    ax.set_ylim(0, 1.05)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, 'f1_comparison.png'), dpi=_DPI)
    plt.close(fig)
    anomaly_types: list[str] = []
    if 'setting' in df.columns:
        setting_vals = df['setting'].dropna().unique()
        for sv in setting_vals:
            for part in str(sv).split(';'):
                if '=' in part:
                    key, val = part.split('=', 1)
                    if key.strip() == 'anomaly_type':
                        anomaly_types.append(val.strip())
    anomaly_types = sorted(set(anomaly_types))
    if anomaly_types:
        f1_setting = df[(df['metric'] == 'f1_score') & df['setting'].notna()].copy()
        rows_for_breakdown: list[dict[str, object]] = []
        for sv in f1_setting['setting'].unique():
            for part in str(sv).split(';'):
                if '=' in part:
                    key, val = part.split('=', 1)
                    if key.strip() == 'anomaly_type':
                        rows_for_breakdown.append({'method': f1_setting.loc[sv == f1_setting['setting'], 'method'].iloc[0], 'anomaly_type': val.strip(), 'value': f1_setting.loc[sv == f1_setting['setting'], 'value'].mean()})
        breakdown_df = pd.DataFrame(rows_for_breakdown)
        if not breakdown_df.empty:
            pivot = breakdown_df.groupby(['anomaly_type', 'method'])['value'].mean().reset_index()
            fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
            n_types = len(anomaly_types)
            x = np.arange(n_types)
            for i, method in enumerate(methods):
                method_data = pivot[pivot['method'] == method]
                vals = [method_data.loc[method_data['anomaly_type'] == t, 'value'].mean() for t in anomaly_types]
                ax.bar(x + i * _BAR_WIDTH, vals, width=_BAR_WIDTH, label=method, color=_COLORS[i % len(_COLORS)], edgecolor='black', linewidth=0.5)
            ax.set_xticks(x + _BAR_WIDTH / 2)
            ax.set_xticklabels(anomaly_types, fontsize=11)
            ax.set_ylabel('F1 Score', fontsize=12)
            ax.set_title('F1 Score by Anomaly Type', fontsize=13, fontweight='bold')
            ax.legend(fontsize=10)
            ax.set_ylim(0, 1.05)
            ax.spines['top'].set_visible(False)
            ax.spines['right'].set_visible(False)
            fig.tight_layout()
            fig.savefig(os.path.join(out_dir, 'f1_per_anomaly_type.png'), dpi=_DPI)
            plt.close(fig)
    f1_dist = df[df['metric'] == 'f1_score'].copy()
    if f1_dist.empty:
        f1_dist = df.copy()
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.violinplot(data=f1_dist, x='method', y='value', palette=_COLORS[:len(methods)], inner='box', ax=ax)
    ax.set_ylabel('F1 Score', fontsize=12)
    ax.set_xlabel('Method', fontsize=12)
    ax.set_title('F1 Score Distribution by Method', fontsize=13, fontweight='bold')
    ax.set_ylim(0, 1.05)
    ax.spines['top'].set_visible(False)
    ax.spines['right'].set_visible(False)
    fig.tight_layout()
    fig.savefig(os.path.join(out_dir, 'f1_distributions.png'), dpi=_DPI)
    plt.close(fig)
