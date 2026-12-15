"""Reads results.csv produced by experiment.py and writes comparison figures (ROC curves, F1-score distributions, per-anomaly-type breakdowns) into the figures/ directory."""
import os
import matplotlib
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
FIGURES_DIR: str = 'figures'
RESULTS_CSV: str = 'results.csv'

def generate_figures() -> None:
    """Reads results.csv and produces comparison figures as PNGs inside the figures/ directory."""
    import warnings
    if not os.path.exists(RESULTS_CSV):
        warnings.warn(f"Results file '{RESULTS_CSV}' not found; skipping figure generation.")
        return
    df = pd.read_csv(RESULTS_CSV)
    if df.empty:
        warnings.warn(f"Results file '{RESULTS_CSV}' is empty; skipping figure generation.")
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    _TOLERANCE = 1e-09
    methods = sorted(df['method'].dropna().unique())
    method_palette = dict(zip(methods, sns.color_palette('husl', len(methods))))
    _METRIC_F1 = 'point_adjusted_f1'
    _FILE_BAR = 'f1_comparison.png'
    _FIG_WIDTH_BAR = 8
    _FIG_HEIGHT_BAR = 5
    df_f1 = df[df['metric'] == _METRIC_F1].copy()
    if not df_f1.empty:
        if 'setting' in df_f1.columns:
            df_f1_agg = df_f1[df_f1['setting'].isna() | (df_f1['setting'].astype(str).str.strip() == '')]
            if df_f1_agg.empty:
                df_f1_agg = df_f1.groupby('method', as_index=False).agg(value=('value', 'mean'), std_dev=('value', lambda x: float(np.std(x, ddof=1)) if len(x) > 1 else 0.0))
        else:
            df_f1_agg = df_f1.copy()
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH_BAR, _FIG_HEIGHT_BAR))
        if 'std_dev' in df_f1_agg.columns:
            ax.errorbar(df_f1_agg['method'], df_f1_agg['value'], yerr=df_f1_agg['std_dev'], fmt='s', color='black', capsize=5, markersize=10)
        else:
            ax.bar(df_f1_agg['method'], df_f1_agg['value'], color='steelblue')
        ax.set_ylabel(_METRIC_F1)
        ax.set_title(f'{_METRIC_F1} comparison')
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR, _FILE_BAR), dpi=150)
        plt.close(fig)
    _FILE_BOX = 'f1_distribution.png'
    _FIG_WIDTH_BOX = 8
    _FIG_HEIGHT_BOX = 5
    df_f1_dist = df[df['metric'] == _METRIC_F1].copy()
    if 'setting' in df_f1_dist.columns:
        has_settings = df_f1_dist['setting'].notna() & (df_f1_dist['setting'].astype(str).str.strip() != '')
        df_f1_dist = df_f1_dist[has_settings]
    if not df_f1_dist.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH_BOX, _FIG_HEIGHT_BOX))
        sns.boxplot(data=df_f1_dist, x='method', y='value', hue='method', palette=method_palette, ax=ax, legend=False)
        sns.stripplot(data=df_f1_dist, x='method', y='value', color='black', size=4, alpha=0.5, ax=ax)
        ax.set_ylabel(_METRIC_F1)
        ax.set_title(f'{_METRIC_F1} distribution across settings')
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR, _FILE_BOX), dpi=150)
        plt.close(fig)
    _FILE_BREAKDOWN = 'per_type_breakdown.png'
    _FIG_WIDTH_BREAKDOWN = 18
    _FIG_HEIGHT_BREAKDOWN = 5
    if 'setting' in df.columns:
        setting_col = df['setting'].fillna('').astype(str)
        mask_f1 = (df['metric'] == _METRIC_F1) & setting_col.str.contains('anomaly_type')
        mask_prec = (df['metric'] == 'precision') & setting_col.str.contains('anomaly_type')
        mask_rec = (df['metric'] == 'recall') & setting_col.str.contains('anomaly_type')
        df_f1_types = df[mask_f1].copy()
        df_prec_types = df[mask_prec].copy()
        df_rec_types = df[mask_rec].copy()

        def _parse_atype(s: str) -> str:
            for kv in s.split(';'):
                if kv.startswith('anomaly_type='):
                    return kv.split('=', 1)[1]
            return s
        if not df_f1_types.empty:
            df_f1_types['anomaly_type'] = df_f1_types['setting'].apply(_parse_atype)
            df_prec_types['anomaly_type'] = df_prec_types['setting'].apply(_parse_atype)
            df_rec_types['anomaly_type'] = df_rec_types['setting'].apply(_parse_atype)
            fig, axes = plt.subplots(1, 3, figsize=(_FIG_WIDTH_BREAKDOWN, _FIG_HEIGHT_BREAKDOWN))
            for ax, df_sub, title in [(axes[0], df_f1_types, _METRIC_F1), (axes[1], df_prec_types, 'precision'), (axes[2], df_rec_types, 'recall')]:
                if not df_sub.empty:
                    sns.barplot(data=df_sub, x='anomaly_type', y='value', hue='method', palette=method_palette, ax=ax)
                ax.set_title(title)
                ax.set_xlabel('anomaly_type')
                ax.set_ylabel('value')
                ax.tick_params(axis='x', rotation=45)
                ax.grid(True, alpha=0.3)
            fig.suptitle('Per-anomaly-type breakdown', y=1.02)
            fig.tight_layout()
            fig.savefig(os.path.join(FIGURES_DIR, _FILE_BREAKDOWN), dpi=150, bbox_inches='tight')
            plt.close(fig)
    _METRIC_AUC = 'auc_roc'
    _FILE_AUC = 'auc_roc_comparison.png'
    _FIG_WIDTH_AUC = 8
    _FIG_HEIGHT_AUC = 5
    df_auc = df[df['metric'] == _METRIC_AUC].copy()
    if not df_auc.empty:
        if 'setting' in df_auc.columns:
            df_auc_agg = df_auc[df_auc['setting'].isna() | (df_auc['setting'].astype(str).str.strip() == '')]
            if df_auc_agg.empty:
                df_auc_agg = df_auc.groupby('method', as_index=False).agg(value=('value', 'mean'), std_dev=('value', lambda x: float(np.std(x, ddof=1)) if len(x) > 1 else 0.0))
        else:
            df_auc_agg = df_auc.copy()
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH_AUC, _FIG_HEIGHT_AUC))
        if 'std_dev' in df_auc_agg.columns:
            ax.errorbar(df_auc_agg['method'], df_auc_agg['value'], yerr=df_auc_agg['std_dev'], fmt='D', color='black', capsize=5, markersize=10)
        else:
            ax.bar(df_auc_agg['method'], df_auc_agg['value'], color='teal')
        ax.set_ylabel(_METRIC_AUC)
        ax.set_title(f'{_METRIC_AUC} comparison')
        ax.grid(True, alpha=0.3)
        fig.tight_layout()
        fig.savefig(os.path.join(FIGURES_DIR, _FILE_AUC), dpi=150)
        plt.close(fig)
