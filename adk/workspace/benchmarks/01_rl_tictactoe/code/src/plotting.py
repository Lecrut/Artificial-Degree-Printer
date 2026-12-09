"""Generates experiment figures from the results.csv file."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
import os
_RESULTS_FILENAME: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_LEARNING_CURVE_FILENAME: str = 'learning_curve.png'
_COMPARISON_FILENAME: str = 'final_win_rate_comparison.png'

def generate_plots() -> None:
    """Reads the 'results.csv' file from the workspace root and writes figures into the 'figures' directory."""
    if not os.path.exists(_RESULTS_FILENAME):
        raise FileNotFoundError(f'Results file not found: {_RESULTS_FILENAME}')
    df: pd.DataFrame = pd.read_csv(_RESULTS_FILENAME)
    if df.empty:
        raise ValueError('Results file is empty')
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    _tab10_colors: list[str] = ['#1f77b4', '#ff7f0e', '#2ca02c', '#d62728', '#9467bd', '#8c564b', '#e377c2', '#7f7f7f', '#bcbd22', '#17becf']
    if 'setting' in df.columns:
        epoch_mask = df['setting'].astype(str).str.contains('epoch=', na=False)
        epoch_rows = df[epoch_mask].copy()
        if not epoch_rows.empty:

            def _get_epoch(s: str) -> int | None:
                parts = s.split(';')
                for p in parts:
                    if p.startswith('epoch='):
                        try:
                            return int(p.split('=', 1)[1])
                        except (ValueError, IndexError):
                            return None
                return None
            epoch_rows['epoch'] = epoch_rows['setting'].apply(_get_epoch)
            epoch_rows = epoch_rows.dropna(subset=['epoch'])
            epoch_rows['epoch'] = epoch_rows['epoch'].astype(int)
            if not epoch_rows.empty:
                curve_df = epoch_rows.sort_values(by='epoch')
                fig, ax = plt.subplots(figsize=(8, 6))
                methods = curve_df['method'].unique()
                for i, method in enumerate(methods):
                    method_data = curve_df[curve_df['method'] == method]
                    ax.plot(method_data['epoch'], method_data['value'], marker='o', linestyle='-', color=_tab10_colors[i % len(_tab10_colors)], label=method)
                random_mask = df['method'] == 'random_policy'
                if random_mask.any():
                    random_agg = df[random_mask & (df['metric'] == 'final_win_rate')]
                    if 'setting' in random_agg.columns:
                        random_agg = random_agg[random_agg['setting'].isna() | (random_agg['setting'] == '')]
                    if not random_agg.empty:
                        baseline_val = random_agg['value'].iloc[0]
                        ax.axhline(y=baseline_val, color='red', linestyle='--', alpha=0.7, label='Random Policy Baseline')
                ax.set_xlabel('Epochs')
                ax.set_ylabel('Win Rate')
                ax.set_title('Learning Curve: Win Rate vs Epochs')
                ax.legend()
                ax.grid(True)
                fig_path = os.path.join(_FIGURES_DIR, _LEARNING_CURVE_FILENAME)
                fig.savefig(fig_path, dpi=150, bbox_inches='tight')
                plt.close(fig)
    final_rate_mask = df['metric'] == 'final_win_rate'
    comparison_df = df[final_rate_mask].copy()
    if not comparison_df.empty:
        if 'setting' in comparison_df.columns:
            agg_mask = comparison_df['setting'].isna() | (comparison_df['setting'] == '')
            comp_data = comparison_df[agg_mask] if agg_mask.any() else comparison_df
        else:
            comp_data = comparison_df
        bar_data = comp_data.groupby('method')['value'].mean()
        if not bar_data.empty:
            fig, ax = plt.subplots(figsize=(8, 6))
            bar_colors = [_tab10_colors[i % len(_tab10_colors)] for i in range(len(bar_data))]
            bars = ax.bar(bar_data.index, bar_data.values, color=bar_colors)
            for bar in bars:
                height = bar.get_height()
                ax.annotate(f'{height:.2f}', xy=(bar.get_x() + bar.get_width() / 2, height), xytext=(0, 3), textcoords='offset points', ha='center', va='bottom')
            ax.set_xlabel('Method')
            ax.set_ylabel('Win Rate')
            ax.set_title('Final Win Rate Comparison')
            ax.set_ylim(0, 1.1)
            ax.grid(axis='y', linestyle='--', alpha=0.7)
            fig_path = os.path.join(_FIGURES_DIR, _COMPARISON_FILENAME)
            fig.savefig(fig_path, dpi=150, bbox_inches='tight')
            plt.close(fig)

def _parse_epoch_from_setting(setting: str) -> int:
    """Parses the epoch value from a setting string like 'epoch=100'."""
    try:
        parts = setting.split(';')
        for part in parts:
            if part.startswith('epoch='):
                return int(part.split('=')[1])
        return -1
    except (ValueError, IndexError):
        return -1
