"""Generates the comparison plots from results.csv for the paper using named constants for structural dimensions and visual parameters."""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd

NUM_AXES: int = 3
TICK_LABEL_SIZE: int = 8
FIG_WIDTH_FACTOR: float = 4.0
FIG_HEIGHT: float = 4.0
BAR_WIDTH: float = 0.8
BAR_ALPHA: float = 0.8
X_TICK_ROTATION: int = 45
SAVE_DPI: int = 150
CENTER_DIVISOR: float = 2.0
HALF_WIDTH: float = 0.5
TEXT_HEIGHT_DIVISOR: float = 2.0


def create_figures() -> None:
    """Reads `results.csv` from the workspace root and generates comparison plots, writing them to the `figures/` directory."""
    if not os.path.exists('results.csv'):
        return
    df = pd.read_csv('results.csv')
    if df.empty:
        return
    if 'setting' not in df.columns:
        df['setting'] = ''
    
    metrics = [m for m in df['metric'].unique() if m in ['expanded_nodes', 'path_cost', 'suboptimality']]
    if not metrics:
        return
    metrics = metrics[:NUM_AXES]

    fig, axes = plt.subplots(1, len(metrics), figsize=(FIG_WIDTH_FACTOR * len(metrics), FIG_HEIGHT))
    if len(metrics) == 1:
        axes = [axes]

    methods = df['method'].unique().tolist()
    colors = ['tab:blue', 'tab:orange', 'tab:green', 'tab:red', 'tab:purple', 'tab:brown']

    for ax, metric in zip(axes, metrics):
        metric_df = df[df['metric'] == metric]
        if metric_df.empty:
            ax.set_title(f'{metric} (No Data)')
            continue
            
        has_settings = metric_df['setting'].apply(lambda x: str(x).strip() != '').any()
        
        if has_settings:
            # Convert settings to string for safe sorting, preserving original key for lookup
            raw_settings = [s for s in metric_df['setting'].unique() if str(s).strip() != '']
            sorted_settings = sorted(raw_settings, key=lambda x: str(x))
            
            all_methods = []
            for setting in sorted_settings:
                setting_df = metric_df[metric_df['setting'] == setting]
                setting_methods = setting_df['method'].unique().tolist()
                all_methods.extend(setting_methods)
            all_methods = list(dict.fromkeys(all_methods))

            bar_width = BAR_WIDTH / len(sorted_settings)
            x_positions = np.arange(len(all_methods))
            
            for i, setting in enumerate(sorted_settings):
                setting_df = metric_df[metric_df['setting'] == setting]
                values = []
                for m in all_methods:
                    row = setting_df[setting_df['method'] == m]
                    if row.empty:
                        values.append(0)
                    else:
                        values.append(row['value'].mean())
                
                offsets = x_positions - (bar_width * len(sorted_settings) / CENTER_DIVISOR) + bar_width * (i + HALF_WIDTH)
                bars = ax.bar(offsets, values, bar_width, label=f'{setting}', color=colors[i % len(colors)], alpha=BAR_ALPHA)
                for bar in bars:
                    height = bar.get_height()
                    ax.text(bar.get_x() + (bar.get_width() / TEXT_HEIGHT_DIVISOR), height, f'{height:.2f}', ha='center', va='bottom', fontsize=TICK_LABEL_SIZE)
            
            ax.set_xticks(x_positions)
            ax.set_xticklabels(all_methods, rotation=X_TICK_ROTATION, ha='right')
            ax.set_ylabel(metric)
            ax.set_title(f'{metric} by Method and Setting')
            ax.legend()
        else:
            values = []
            for m in methods:
                row = metric_df[metric_df['method'] == m]
                if row.empty:
                    values.append(0)
                else:
                    values.append(row['value'].mean())
            
            x = np.arange(len(methods))
            bars = ax.bar(x, values, color=colors[:len(methods)], alpha=BAR_ALPHA)
            for bar in bars:
                height = bar.get_height()
                ax.text(bar.get_x() + (bar.get_width() / TEXT_HEIGHT_DIVISOR), height, f'{height:.2f}', ha='center', va='bottom', fontsize=TICK_LABEL_SIZE)
            
            ax.set_xticks(x)
            ax.set_xticklabels(methods, rotation=X_TICK_ROTATION, ha='right')
            ax.set_ylabel(metric)
            ax.set_title(f'{metric} (Aggregate)')

    for ax in axes:
        ax.tick_params(axis='both', which='major', labelsize=TICK_LABEL_SIZE)
    plt.tight_layout()
    
    if not os.path.exists('figures'):
        os.makedirs('figures')
    plt.savefig('figures/comparison_plots.png', dpi=SAVE_DPI, bbox_inches='tight')
    plt.close(fig)
