"""Read results.csv from the workspace root and produce all thesis figures (convergence curves per alpha, accuracy bar charts, mu-trajectory plots, straggler impact plots, timing comparisons) into the figures/ directory."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from parameters import LABELS, DIRICHLET_ALPHA_LEVELS, STRAGGLER_FRACTIONS, MU_FIXED_LEVELS


def create_figures() -> None:
    """Read results.csv from the workspace root, create the figures/ directory if needed, and produce all thesis figures as PNG files.

    Uses LABELS from parameters for axis labels and legends. Applies seaborn styling.
    The DataFrame from results.csv has columns: method, metric, value, std_dev, n_runs,
    setting, communication_round, mu, dirichlet_alpha, straggler_fraction.
    Aggregate rows have setting='' and communication_round=-1.
    Per-round rows have setting containing dirichlet_alpha={alpha};straggler_fraction={frac}
    and communication_round>=0.
    The method column has values 'fedavg', 'fedprox_fixed', 'adaptive_fedprox';
    the specific fixed-mu value for fedprox_fixed rows is in the 'mu' column.
    Writes: convergence_alpha{a}.png per alpha level; accuracy_bar_chart.png;
    mu_trajectory.png; straggler_impact.png; timing_comparison.png.
    Raises FileNotFoundError if results.csv does not exist.
    """
    _FIGURES_DIR = 'figures'
    _RESULTS_PATH = 'results.csv'
    _FIG_DPI = 300
    _FIG_WIDTH = 8.0
    _FIG_HEIGHT = 5.0
    _STRAGGLER_ALPHA = DIRICHLET_ALPHA_LEVELS[1]  # mid-level alpha=1.0
    _METHOD_ORDER = ['fedavg', 'fedprox_fixed', 'adaptive_fedprox']
    _METHOD_COLORS = ['#4C72B0', '#DD8452', '#55A868']

    if not os.path.exists(_RESULTS_PATH):
        raise FileNotFoundError(f'{_RESULTS_PATH} not found. Run the experiment first to generate results.')

    os.makedirs(_FIGURES_DIR, exist_ok=True)
    sns.set_theme(style='whitegrid')
    df = pd.read_csv(_RESULTS_PATH)

    # Ensure required columns exist before any filtering
    for col in ['communication_round', 'setting', 'std_dev', 'mu', 'dirichlet_alpha', 'straggler_fraction']:
        if col not in df.columns:
            df[col] = np.nan

    # Ensure communication_round is numeric for comparisons
    df['communication_round'] = pd.to_numeric(df['communication_round'], errors='coerce')

    per_round = df[df['communication_round'].notna() & (df['communication_round'] >= 0)].copy()
    agg = df[(df['setting'].isna()) | (df['setting'] == '')].copy()

    _color_map: dict[str, str] = dict(zip(_METHOD_ORDER, _METHOD_COLORS))

    # ---- Convergence curves per alpha level ----
    for alpha in DIRICHLET_ALPHA_LEVELS:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        any_data = False
        for method in _METHOD_ORDER:
            setting_mask = per_round['setting'].fillna('').str.contains(f'dirichlet_alpha={alpha}')
            mask = (per_round['metric'] == 'test_accuracy') & (per_round['method'] == method) & setting_mask
            sub = per_round[mask]
            if sub.empty or 'communication_round' not in sub.columns:
                continue
            sub = sub.sort_values('communication_round')
            if sub.empty:
                continue
            any_data = True
            rounds = sub['communication_round'].values
            mean_acc = sub['value'].values
            std_acc = sub['std_dev'].fillna(0.0).values if 'std_dev' in sub.columns else np.zeros_like(mean_acc)
            label = LABELS.get(method, method.replace('_', ' '))
            ax.plot(rounds, mean_acc, marker='o', markersize=4, label=label, color=_color_map.get(method))
            ax.fill_between(rounds, mean_acc - std_acc, mean_acc + std_acc, alpha=0.15, color=_color_map.get(method))
        if not any_data:
            plt.close(fig)
            continue
        ax.set_xlabel(LABELS.get('communication_round', 'Communication round'))
        ax.set_ylabel(LABELS.get('test_accuracy', 'Test accuracy'))
        ax.legend()
        fig.savefig(os.path.join(_FIGURES_DIR, f'convergence_alpha{alpha}.png'), dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)

    # ---- Accuracy bar chart (mean final-round test_accuracy per alpha per method) ----
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    bar_data_found = False
    x_positions = np.arange(len(DIRICHLET_ALPHA_LEVELS))
    bar_width = 0.8 / max(len(_METHOD_ORDER), 1)
    for i, method in enumerate(_METHOD_ORDER):
        means: list[float] = []
        stds: list[float] = []
        for alpha in DIRICHLET_ALPHA_LEVELS:
            setting_mask = per_round['setting'].fillna('').str.contains(f'dirichlet_alpha={alpha}')
            mask = (per_round['metric'] == 'test_accuracy') & (per_round['method'] == method) & setting_mask
            sub = per_round[mask]
            if sub.empty or 'communication_round' not in sub.columns:
                means.append(0.0)
                stds.append(0.0)
                continue
            max_round = int(sub['communication_round'].max())
            final = sub[sub['communication_round'] == max_round]
            if final.empty:
                means.append(0.0)
                stds.append(0.0)
                continue
            means.append(float(final['value'].mean()))
            if 'std_dev' in final.columns and pd.notna(final['std_dev'].mean()):
                stds.append(float(final['std_dev'].mean()))
            else:
                stds.append(0.0)
            bar_data_found = True
        if any((v > 0 for v in means)):
            bar_data_found = True
            label = LABELS.get(method, method.replace('_', ' '))
            offset = i * bar_width - (len(_METHOD_ORDER) - 1) * bar_width / 2
            ax.bar(x_positions + offset, means, bar_width, yerr=stds, label=label, color=_color_map.get(method), capsize=3)
    if not bar_data_found:
        plt.close(fig)
    else:
        ax.set_xticks(x_positions)
        ax.set_xticklabels([LABELS.get('dirichlet_alpha', 'Dirichlet \u03b1').split()[0] + f'={a}' for a in DIRICHLET_ALPHA_LEVELS])
        ax.set_xlabel(LABELS.get('dirichlet_alpha', 'Dirichlet \u03b1'))
        ax.set_ylabel(LABELS.get('test_accuracy', 'Test accuracy'))
        ax.legend()
        fig.savefig(os.path.join(_FIGURES_DIR, 'accuracy_bar_chart.png'), dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)

    # ---- Mu trajectory plot (gradient_disagreement per mu level and method) ----
    mu_df = per_round[per_round['metric'] == 'gradient_disagreement'].copy()
    if not mu_df.empty and 'communication_round' in mu_df.columns:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        has_mu_data = False
        for method in _METHOD_ORDER:
            method_df = mu_df[mu_df['method'] == method]
            if method_df.empty:
                continue
            if method == 'fedprox_fixed' and 'mu' in method_df.columns and method_df['mu'].notna().any():
                for mu_val in MU_FIXED_LEVELS:
                    sub = method_df[np.isclose(method_df['mu'], mu_val, atol=1e-9)]
                    if sub.empty or 'communication_round' not in sub.columns:
                        continue
                    avg = sub.groupby('communication_round')['value'].mean().sort_index()
                    if avg.empty or (avg == 0).all():
                        continue
                    has_mu_data = True
                    label = f"{LABELS.get('fedprox_fixed', 'FedProx (fixed \u03bc)')}, \u03bc={mu_val}"
                    ax.plot(avg.index, avg.values, marker='o', markersize=4, label=label)
            else:
                if 'communication_round' not in method_df.columns:
                    continue
                avg = method_df.groupby('communication_round')['value'].mean().sort_index()
                if avg.empty or (avg == 0).all():
                    continue
                has_mu_data = True
                label = LABELS.get(method, method.replace('_', ' '))
                ax.plot(avg.index, avg.values, marker='o', markersize=4, label=label)
        if not has_mu_data:
            plt.close(fig)
        else:
            ax.set_xlabel(LABELS.get('communication_round', 'Communication round'))
            ax.set_ylabel(LABELS.get('gradient_disagreement', 'Gradient disagreement'))
            ax.legend()
            fig.savefig(os.path.join(_FIGURES_DIR, 'mu_trajectory.png'), dpi=_FIG_DPI, bbox_inches='tight')
            plt.close(fig)

    # ---- Straggler impact plot ----
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    has_straggler = False
    for method in _METHOD_ORDER:
        sf_values: list[float] = []
        means: list[float] = []
        stds: list[float] = []
        for sf in STRAGGLER_FRACTIONS:
            setting_mask = (
                per_round['setting'].fillna('').str.contains(f'straggler_fraction={sf}')
                & per_round['setting'].fillna('').str.contains(f'dirichlet_alpha={_STRAGGLER_ALPHA}')
            )
            mask = (per_round['metric'] == 'test_accuracy') & (per_round['method'] == method) & setting_mask
            sub = per_round[mask]
            if sub.empty or 'communication_round' not in sub.columns:
                continue
            max_round = int(sub['communication_round'].max())
            final = sub[sub['communication_round'] == max_round]
            if final.empty:
                continue
            sf_values.append(sf)
            means.append(float(final['value'].mean()))
            if 'std_dev' in final.columns and pd.notna(final['std_dev'].mean()):
                stds.append(float(final['std_dev'].mean()))
            else:
                stds.append(0.0)
            has_straggler = True
        if means and any((v > 0 for v in means)):
            label = LABELS.get(method, method.replace('_', ' '))
            ax.plot(sf_values, means, marker='o', markersize=6, label=label, color=_color_map.get(method))
            if stds:
                ax.fill_between(
                    sf_values,
                    np.array(means) - np.array(stds),
                    np.array(means) + np.array(stds),
                    alpha=0.15,
                    color=_color_map.get(method),
                )
    if not has_straggler:
        plt.close(fig)
    else:
        ax.set_xlabel(LABELS.get('straggler_fraction', 'Straggler fraction'))
        ax.set_ylabel(LABELS.get('test_accuracy', 'Test accuracy'))
        ax.legend()
        fig.savefig(os.path.join(_FIGURES_DIR, 'straggler_impact.png'), dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)

    # ---- Timing comparison bar chart (mean wall_clock_seconds per round) ----
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    timing_means: list[float] = []
    timing_stds: list[float] = []
    timing_labels: list[str] = []
    has_timing = False
    for method in _METHOD_ORDER:
        setting_mask = per_round['setting'].fillna('').str.contains(f'dirichlet_alpha={_STRAGGLER_ALPHA}')
        mask = (per_round['metric'] == 'wall_clock_seconds') & (per_round['method'] == method) & setting_mask
        sub = per_round[mask]
        if sub.empty or 'communication_round' not in sub.columns:
            # Fallback to aggregate rows
            agg_setting_mask = agg['setting'].fillna('').str.contains(f'dirichlet_alpha={_STRAGGLER_ALPHA}')
            agg_mask = (agg['metric'] == 'wall_clock_seconds') & (agg['method'] == method) & agg_setting_mask
            sub_agg = agg[agg_mask]
            if sub_agg.empty:
                continue
            val = float(sub_agg['value'].mean())
            std_col = sub_agg['std_dev'].fillna(0.0) if 'std_dev' in sub_agg.columns else pd.Series([0.0])
            timing_means.append(val)
            timing_stds.append(float(std_col.mean()))
        else:
            per_round_avg = sub.groupby('communication_round')['value'].mean()
            val = float(per_round_avg.mean())
            if 'std_dev' in sub.columns:
                per_round_std = sub.groupby('communication_round')['std_dev'].mean()
                timing_stds.append(float(per_round_std.mean()))
            else:
                timing_stds.append(0.0)
            timing_means.append(val)
        timing_labels.append(LABELS.get(method, method.replace('_', ' ')))
        if val > 0:
            has_timing = True
    if not has_timing:
        plt.close(fig)
    else:
        x_pos = np.arange(len(timing_labels))
        ax.bar(
            x_pos,
            timing_means,
            yerr=timing_stds,
            color=[_color_map.get(m, '#4C72B0') for m in _METHOD_ORDER[:len(timing_labels)]],
            capsize=3,
        )
        ax.set_xticks(x_pos)
        ax.set_xticklabels(timing_labels)
        ax.set_ylabel(LABELS.get('wall_clock_seconds', 'Wall-clock time (s)'))
        fig.savefig(os.path.join(_FIGURES_DIR, 'timing_comparison.png'), dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)
