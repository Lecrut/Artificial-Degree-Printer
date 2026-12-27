"""Read results.csv and training_history.csv from the workspace root and produce publication-quality figures in figures/."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from parameters import LABELS

_RESULTS_CSV: str = 'results.csv'
_TRAINING_CSV: str = 'training_history.csv'
_FIGURES_DIR: str = 'figures'
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 6.0


def plot_results() -> None:
    """Read results and training CSVs and produce publication-quality figures in figures/."""
    if not Path(_RESULTS_CSV).exists():
        raise FileNotFoundError(f"{_RESULTS_CSV} not found in workspace root.")
    if not Path(_TRAINING_CSV).exists():
        raise FileNotFoundError(f"{_TRAINING_CSV} not found in workspace root.")

    sns.set_style("whitegrid")
    results = pd.read_csv(_RESULTS_CSV)
    training = pd.read_csv(_TRAINING_CSV)
    Path(_FIGURES_DIR).mkdir(parents=True, exist_ok=True)

    _plot_win_rate_comparison(results)
    _plot_win_rate_distribution(results)
    _plot_training_convergence(training)


def _plot_win_rate_comparison(results: pd.DataFrame) -> None:
    """Grouped bar chart of win/draw/loss rates per method per setting."""
    metrics_order = [LABELS.get(m, m.replace("_", " ")) for m in ['win_rate', 'draw_rate', 'loss_rate']]
    settings_rows = results[results['setting'].notna() & (results['setting'] != '')]

    methods = sorted(results['method'].unique())
    if settings_rows.empty:
        return

    settings_order = sorted(settings_rows['setting'].unique())
    setting_labels = [LABELS.get(s.split('=', 1)[1] if '=' in s else s, s) for s in settings_order]

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x = np.arange(len(setting_labels))
    width = 0.15

    for i, metric_raw in enumerate(['win_rate', 'draw_rate', 'loss_rate']):
        metric_label = LABELS.get(metric_raw, metric_raw.replace("_", " "))
        has_data = False
        for j, method in enumerate(methods):
            vals = []
            errs = []
            for s in settings_order:
                row = settings_rows[(settings_rows['method'] == method) & (settings_rows['setting'] == s) & (settings_rows['metric'] == metric_raw)]
                if not row.empty:
                    vals.append(row['value'].iloc[0])
                    errs.append(row['std_dev'].iloc[0])
                else:
                    vals.append(0)
                    errs.append(0)
            if any(v > 0 for v in vals):
                has_data = True
                offset = (j - (len(methods) - 1) / 2) * width
                ax.bar(x + offset, vals, width, label=LABELS.get(method, method), yerr=errs, capsize=3)
        if not has_data:
            continue

    if not ax.get_legend_handles_labels()[0]:
        return

    ax.set_xticks(x)
    ax.set_xticklabels(setting_labels)
    ax.set_ylabel(LABELS.get('rate', 'rate'))
    ax.set_ylim(0, 1.05)
    handles, labels = ax.get_legend_handles_labels()
    seen = set()
    unique_handles = []
    unique_labels = []
    for h, l in zip(handles, labels):
        if l not in seen:
            seen.add(l)
            unique_handles.append(h)
            unique_labels.append(l)
    ax.legend(unique_handles, unique_labels)
    fig.savefig(f"{_FIGURES_DIR}/win_rate_comparison.png", bbox_inches="tight")
    plt.close(fig)


def _plot_win_rate_distribution(results: pd.DataFrame) -> None:
    """Violin plot of raw win_rate values for qlearning per setting."""
    ql_rows = results[results['method'] == 'qlearning']
    setting_rows = ql_rows[ql_rows['setting'].notna() & (ql_rows['setting'] != '')]
    if setting_rows.empty:
        return

    settings_order = sorted(setting_rows['setting'].unique())
    setting_labels = [LABELS.get(s.split('=', 1)[1] if '=' in s else s, s) for s in settings_order]

    plot_data = []
    for s in settings_order:
        vals = setting_rows[setting_rows['setting'] == s]['value'].tolist()
        for v in vals:
            if v > 0:
                plot_data.append({'setting': LABELS.get(s.split('=', 1)[1] if '=' in s else s, s), 'value': v})

    if not plot_data:
        return

    df_plot = pd.DataFrame(plot_data)
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.violinplot(data=df_plot, x='setting', y='value', ax=ax)
    ax.set_ylabel(LABELS.get('win_rate', 'win_rate'))
    ax.set_xlabel(LABELS.get('epsilon_strategy', 'epsilon_strategy'))
    ax.set_ylim(0, 1.05)
    fig.savefig(f"{_FIGURES_DIR}/win_rate_distribution.png", bbox_inches="tight")
    plt.close(fig)


def _plot_training_convergence(training: pd.DataFrame) -> None:
    """Training convergence curves per epsilon strategy."""
    strategies = sorted(training['epsilon_strategy'].unique())
    win_rates = training['win_rate'].tolist()
    if not win_rates or all(v == 0 for v in win_rates):
        return

    for strategy in strategies:
        sub = training[training['epsilon_strategy'] == strategy]
        if sub.empty:
            continue

        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))

        run_ids = sub['seed'].unique()
        for run_id in run_ids:
            run_data = sub[sub['seed'] == run_id].sort_values('block')
            ax.plot(run_data['block'], run_data['win_rate'], alpha=0.3, linewidth=0.8)

        mean_by_block = sub.groupby('block')['win_rate'].mean().sort_index()
        ax.plot(mean_by_block.index, mean_by_block.values, linewidth=2.5, color='black')

        ax.set_xlabel(LABELS.get('episode_block', 'episode_block'))
        ax.set_ylabel(LABELS.get('win_rate', 'win_rate'))
        ax.set_ylim(0, 1.05)

        fig.savefig(f"{_FIGURES_DIR}/training_convergence_{strategy}.png", bbox_inches="tight")
        plt.close(fig)
