"""Read results.csv and optional training_history.csv from the workspace root and produce all thesis figures (learning curves, comparison bar charts, metric distributions) into the figures/ directory."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from parameters import EVALUATION_INTERVAL, LABELS
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_FIG_DPI: int = 150
_RESULTS_FILENAME: str = 'results.csv'
_HISTORY_FILENAME: str = 'training_history.csv'
_FIGURES_DIR: str = 'figures'
_ROLLING_WINDOW: int = 50
_BAR_WIDTH: float = 0.35

def _plot_learning_curve(figures_dir: Path) -> None:
    """Plot rolling win_rate against episode index for q_learning from training_history.csv."""
    history_path = Path(_HISTORY_FILENAME)
    if not history_path.exists():
        print(f'WARNING: {_HISTORY_FILENAME} not found, skipping learning curve figure')
        return
    history = pd.read_csv(history_path)
    if 'method' in history.columns:
        history = history[history['method'] == 'q_learning'].copy()
    if 'episode' not in history.columns or 'outcome' not in history.columns:
        print(f'WARNING: unexpected {_HISTORY_FILENAME} format, skipping learning curve')
        return
    history['is_win'] = (history['outcome'] == 1.0).astype(float)
    if 'seed' in history.columns:
        episodes_sorted = sorted(history['episode'].unique())
        n_episodes = len(episodes_sorted)
        seeds = history['seed'].unique()
        seed_curves = []
        for s in seeds:
            seed_data = history[history['seed'] == s].sort_values('episode')
            if len(seed_data) == n_episodes:
                seed_curves.append(seed_data['is_win'].to_numpy())
            else:
                seed_curves.append(seed_data.groupby('episode')['is_win'].mean().reindex(episodes_sorted).to_numpy())
        seed_matrix = np.array(seed_curves)
        mean_curve = seed_matrix.mean(axis=0)
        std_curve = seed_matrix.std(axis=0)
    else:
        mean_curve = history.groupby('episode')['is_win'].mean().to_numpy()
        std_curve = np.zeros_like(mean_curve)
        episodes_sorted = sorted(history['episode'].unique())
    episode_indices = np.arange(len(mean_curve))
    window = min(EVALUATION_INTERVAL, max(1, len(mean_curve) // 10))
    rolling_mean = pd.Series(mean_curve).rolling(window=window, min_periods=1).mean().to_numpy() if len(mean_curve) >= window else mean_curve
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    if std_curve.std() > 0 or np.any(std_curve > 0):
        ax.fill_between(episode_indices, rolling_mean - std_curve, rolling_mean + std_curve, alpha=0.2, color='steelblue')
    ax.plot(episode_indices, rolling_mean, color='steelblue', linewidth=2)
    ax.set_xlabel(LABELS.get('episode', 'episode'))
    ax.set_ylabel(LABELS.get('win_rate', 'win_rate'))
    ax.legend([LABELS.get('q_learning', 'q_learning')])
    fig.savefig(figures_dir / 'learning_curve.png', dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_comparison_bar_chart(df: pd.DataFrame, figures_dir: Path) -> None:
    """Plot grouped bar chart comparing win_rate, draw_rate, loss_rate between methods."""
    metrics_to_plot = ['win_rate', 'draw_rate', 'loss_rate']
    agg = df[df['setting'].isna() | (df['setting'].astype(str) == '')]
    if agg.empty:
        agg = df.groupby(['method', 'metric']).agg(value=('value', 'mean'), std_dev=('std_dev', 'mean')).reset_index()
        agg['setting'] = ''
    methods = df['method'].unique().tolist()
    n_metrics = len(metrics_to_plot)
    n_methods = len(methods)
    if n_methods == 0:
        return
    indices = np.arange(n_metrics)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    has_data = False
    for i, method in enumerate(methods):
        means: list[float] = []
        stds: list[float] = []
        for metric in metrics_to_plot:
            rows = agg[(agg['method'] == method) & (agg['metric'] == metric)]
            if not rows.empty:
                means.append(float(rows['value'].iloc[0]))
                std_val = float(rows['std_dev'].iloc[0]) if 'std_dev' in rows.columns else 0.0
                if np.isnan(std_val):
                    std_val = 0.0
                stds.append(std_val)
            else:
                means.append(0.0)
                stds.append(0.0)
        if any((v != 0.0 for v in means)):
            has_data = True
            offset = (i - (n_methods - 1) / 2.0) * _BAR_WIDTH
            ax.bar(indices + offset, means, _BAR_WIDTH, yerr=stds, label=LABELS.get(method, method.replace('_', ' ')), capsize=3)
    if has_data:
        ax.set_xticks(indices)
        ax.set_xticklabels([LABELS.get(m, m.replace('_', ' ')) for m in metrics_to_plot])
        ax.set_ylabel('Wartość')
        ax.legend()
        fig.savefig(figures_dir / 'comparison_bar_chart.png', dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_metric_distributions(df: pd.DataFrame, figures_dir: Path) -> None:
    """Plot box plots of win_rate, draw_rate, loss_rate distributions for q_learning across settings."""
    metrics_to_plot = ['win_rate', 'draw_rate', 'loss_rate']
    setting_mask = df['setting'].notna() & (df['setting'].astype(str) != '')
    ql_data = df[(df['method'] == 'q_learning') & setting_mask]
    plot_data: list[np.ndarray] = []
    plot_labels: list[str] = []
    for metric in metrics_to_plot:
        rows = ql_data[ql_data['metric'] == metric]
        values = rows['value'].dropna().to_numpy()
        if len(values) > 0:
            plot_data.append(values)
            plot_labels.append(LABELS.get(metric, metric.replace('_', ' ')))
    if not plot_data:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.boxplot(data=plot_data, ax=ax)
    ax.set_xticks(range(len(plot_labels)))
    ax.set_xticklabels(plot_labels)
    ax.set_ylabel('Wartość')
    ax.legend([LABELS.get('q_learning', 'q_learning')])
    fig.savefig(figures_dir / 'metric_distributions.png', dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)

def generate_plots() -> None:
    """Read results.csv and optionally training_history.csv, then produce all thesis figures into figures/."""
    results_path = Path(_RESULTS_FILENAME)
    if not results_path.exists():
        raise FileNotFoundError(f'{_RESULTS_FILENAME} not found in workspace root')
    df = pd.read_csv(results_path)
    if 'setting' not in df.columns:
        df['setting'] = ''
    figures_dir = Path(_FIGURES_DIR)
    figures_dir.mkdir(exist_ok=True)
    _plot_learning_curve(figures_dir)
    _plot_comparison_bar_chart(df, figures_dir)
    _plot_metric_distributions(df, figures_dir)
