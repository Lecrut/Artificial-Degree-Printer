"""Generates visualizations of the experiment results, including a comparison bar chart and a learning curve plot."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

_FIG_WIDTH: int = 10
_FIG_HEIGHT: int = 6
_BAR_WIDTH: float = 0.35
_FIGURE_DPI: int = 150
_Y_MAX_BAR: float = 1.1
_GRID_ALPHA: float = 0.6
_X_OFFSET_FACTOR: float = 0.5
_MIN_Y_CURVE: float = 0.0
_MAX_Y_CURVE: float = 1.0
_LINE_WIDTH: float = 2.0
_DEFAULT_COLOR: str = '#999999'
_COLOR_Q_LEARNING: str = '#4C72B0'
_COLOR_RANDOM: str = '#DD8452'


def generate_figures() -> None:
    """Reads 'results.csv' and 'learning_curve.csv' from the workspace root, creating the 'figures/' directory if it does not exist. It generates two figures. The first is a grouped bar chart comparing the 'win_rate', 'draw_rate', and 'loss_rate' metrics for the 'q_learning' and 'random' methods, saved to 'figures/results_comparison.png'. The second is a line plot of the learning curve from 'learning_curve.csv' (mapping 'episode' to 'win_rate' if available, otherwise 'reward'), saved to 'figures/learning_curve.png'. Returns None."""
    results_path = Path('results.csv')
    if not results_path.exists():
        raise FileNotFoundError(f'Expected results file not found: {results_path}')
    
    fig_dir = Path('figures')
    fig_dir.mkdir(exist_ok=True)
    
    df_results = pd.read_csv(results_path)
    if 'metric' not in df_results.columns or 'method' not in df_results.columns or 'value' not in df_results.columns:
        raise ValueError("results.csv must contain 'metric', 'method', and 'value' columns.")

    metrics_to_plot = ['win_rate', 'draw_rate', 'loss_rate']
    methods_to_plot = ['q_learning', 'random']
    
    # Filter to relevant data
    df_metrics = df_results[df_results['metric'].isin(metrics_to_plot) & df_results['method'].isin(methods_to_plot)]
    if df_metrics.empty:
        raise ValueError('No data found for plotting metrics.')

    # Aggregate to mean if 'setting' column exists, to avoid duplicated rows
    if 'setting' in df_metrics.columns:
        aggregate_df = df_metrics.groupby(['method', 'metric'])['value'].mean().reset_index()
    else:
        aggregate_df = df_metrics.drop_duplicates(subset=['method', 'metric'], keep='first')

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x = range(len(metrics_to_plot))
    plot_data = {}

    for method in methods_to_plot:
        method_df = aggregate_df[aggregate_df['method'] == method]
        if method_df.empty:
            continue
        values = []
        for m in metrics_to_plot:
            m_df = method_df[method_df['metric'] == m]
            if not m_df.empty:
                val = m_df['value'].iloc[0]
                # Ensure it's a float and handle NaN explicitly if needed, though bar chart treats NaN as 0
                values.append(float(val) if pd.notna(val) else 0.0)
            else:
                values.append(0.0)
        plot_data[method] = values

    if not plot_data:
        plt.close(fig)
        raise ValueError('No methods found in data for plotting.')

    colors = {'q_learning': _COLOR_Q_LEARNING, 'random': _COLOR_RANDOM}
    n_methods = len(methods_to_plot)
    for i, method in enumerate(methods_to_plot):
        if method in plot_data:
            pos = i * _BAR_WIDTH
            values = plot_data[method]
            # Center the bar groups on the ticks
            ax.bar([xi + pos for xi in x], values, _BAR_WIDTH, label=method, color=colors.get(method, _DEFAULT_COLOR))

    # Position X ticks at the center of the groups
    center_offset = _BAR_WIDTH * (n_methods - 1) * _X_OFFSET_FACTOR
    ax.set_xticks([xi + center_offset for xi in x])
    ax.set_xticklabels(metrics_to_plot)
    ax.set_ylabel('Rate')
    ax.set_title('Comparison of Q-Learning and Random Agent Performance')
    ax.set_ylim(0, _Y_MAX_BAR)
    ax.legend()

    output_path_bar = fig_dir / 'results_comparison.png'
    fig.savefig(output_path_bar, dpi=_FIGURE_DPI, bbox_inches='tight')
    plt.close(fig)

    # Plot learning curve
    learning_curve_path = Path('learning_curve.csv')
    if learning_curve_path.exists():
        try:
            df_curve = pd.read_csv(learning_curve_path)
        except Exception:
            df_curve = pd.DataFrame()
        
        if not df_curve.empty:
            # Determine the target column for the plot
            target_col = None
            for col in ['win_rate', 'reward', 'rate', 'value']:
                if col in df_curve.columns:
                    target_col = col
                    break
            
            # Determine the X-axis column
            x_col = 'episode'
            if 'x' in df_curve.columns:
                x_col = 'x'
            elif 'step' in df_curve.columns:
                x_col = 'step'
            
            if target_col and x_col in df_curve.columns:
                # If multiple seeds exist, plot the average curve
                plot_df = df_curve[[x_col, target_col]]
                if 'seed' in df_curve.columns and df_curve['seed'].nunique() > 1:
                    plot_df = df_curve.groupby(x_col)[target_col].mean().reset_index()

                fig_curve, ax_curve = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
                
                ax_curve.plot(plot_df[x_col], plot_df[target_col], color=_COLOR_Q_LEARNING, linewidth=_LINE_WIDTH)
                
                ax_curve.set_xlabel('Episode')
                ax_curve.set_ylabel(target_col.replace('_', ' ').title())
                ax_curve.set_title('Q-Learning Learning Curve')
                
                # Adjust Y-limits based on data
                y_min = max(_MIN_Y_CURVE, plot_df[target_col].min())
                y_max = min(_MAX_Y_CURVE, max(1.0, plot_df[target_col].max()))
                ax_curve.set_ylim(y_min, y_max)
                
                ax_curve.grid(True, linestyle='--', alpha=_GRID_ALPHA)
                
                output_path_curve = fig_dir / 'learning_curve.png'
                fig_curve.savefig(output_path_curve, dpi=_FIGURE_DPI, bbox_inches='tight')
                plt.close(fig_curve)