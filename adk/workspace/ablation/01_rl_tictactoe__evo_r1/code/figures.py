"""Reads results.csv produced by the experiment and generates all thesis figures into the figures/ directory: win-rate heatmaps over the alpha x gamma grid for each epsilon strategy, convergence curves, epsilon-strategy comparisons, and baseline comparison bar charts."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from parameters import LABELS, ALPHA_LEVELS, GAMMA_LEVELS, EPSILON_LEVELS, DEFAULT_ALPHA, DEFAULT_GAMMA

RESULTS_CSV_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'
HEATMAP_FIG_SIZE: tuple = (10, 8)
LINE_FIG_SIZE: tuple = (10, 6)
BAR_FIG_SIZE: tuple = (12, 6)


def generate_figures() -> None:
    """Reads results.csv from the current working directory, filters rows by method, metric and setting, and writes all thesis figures into the figures/ directory (creating it if it does not exist). The figures produced are:

    1. win_rate_heatmap_alpha_gamma_{epsilon}.png \u2014 one heatmap per epsilon strategy (from EPSILON_LEVELS): a 2-D heatmap of win_rate as a function of alpha (x-axis, from ALPHA_LEVELS) and gamma (y-axis, from GAMMA_LEVELS), aggregated (mean) over repetitions and seeds. Uses seaborn heatmap with annotated cell values and a diverging colour map. One file per epsilon level.

    2. win_rate_heatmap_baseline.png \u2014 a single-cell heatmap or annotation showing the win_rate for method 'random_baseline', for reference alongside the Q-Learning heatmaps.

    3. convergence_curve_{alpha}_{gamma}_{epsilon_idx}.png \u2014 for each hyperparameter configuration, a line plot of mean win_rate over training episodes (x-axis: episode bucket or cumulative mean, y-axis: win_rate), derived from per-episode or periodic evaluation rows if present, or a step function of episodes_to_convergence across configurations.

    4. epsilon_strategy_comparison.png \u2014 a grouped bar chart comparing mean win_rate across all alpha and gamma values for each epsilon strategy (fixed_0.1, fixed_0.2, dynamic), facilitating visual comparison of exploration strategies. Uses LABELS for axis titles and legend.

    5. baseline_comparison.png \u2014 a bar chart comparing the mean win_rate of q_learning_optimal_params (the best configuration found in results.csv) against q_learning_default_params and random_baseline, with error bars showing standard deviation across repetitions. Uses LABELS['win_rate'], LABELS['win_rate_baseline'] for axis labels.

    All axis labels, titles, and legend entries use the human-readable strings from LABELS. Figure files are saved at 150 dpi. The function returns None and prints progress messages. If results.csv is missing, raises FileNotFoundError with a descriptive message."""
    if not os.path.exists(RESULTS_CSV_PATH):
        raise FileNotFoundError(f"Results file '{RESULTS_CSV_PATH}' not found. Run the experiment first to generate results.")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = _load_results(RESULTS_CSV_PATH)
    for eps in EPSILON_LEVELS:
        _draw_heatmap(df, eps, FIGURES_DIR)
    _draw_baseline_heatmap(df, FIGURES_DIR)
    _draw_convergence_curves(df, FIGURES_DIR)
    _draw_epsilon_comparison(df, FIGURES_DIR)
    _draw_baseline_comparison(df, FIGURES_DIR)
    print(f"All figures saved to '{FIGURES_DIR}/' directory.")


def _load_results(path: str) -> pd.DataFrame:
    """Reads the CSV file at *path* (expected columns: method, metric, value, and optionally std_dev, n_runs, setting) and returns it as a pandas DataFrame. Raises FileNotFoundError if the file does not exist. The returned DataFrame has all columns with appropriate dtypes: method (str), metric (str), value (float), std_dev (float or NaN), n_runs (int or NaN), setting (str or empty string)."""
    if not os.path.exists(path):
        raise FileNotFoundError(f"Results file '{path}' not found. Run the experiment first to generate results.")
    df = pd.read_csv(path)
    if 'method' in df.columns:
        df['method'] = df['method'].astype(str)
    if 'metric' in df.columns:
        df['metric'] = df['metric'].astype(str)
    if 'value' in df.columns:
        df['value'] = pd.to_numeric(df['value'], errors='coerce')
    if 'std_dev' in df.columns:
        df['std_dev'] = pd.to_numeric(df['std_dev'], errors='coerce')
    else:
        df['std_dev'] = float('nan')
    if 'n_runs' in df.columns:
        df['n_runs'] = pd.to_numeric(df['n_runs'], errors='coerce').fillna(0).astype(int)
    else:
        df['n_runs'] = 0
    if 'setting' in df.columns:
        df['setting'] = df['setting'].fillna('').astype(str)
    else:
        df['setting'] = ''
    return df


def _parse_setting(setting_str: str) -> dict[str, str]:
    """Parses a semicolon-delimited key=value setting string (e.g. 'alpha=0.3;gamma=0.5;epsilon=dynamic') into a dictionary mapping each key (str) to its value (str). Returns an empty dict if the input is an empty string. Keys and values are stripped of whitespace. Values are not cast to numeric types; the caller is responsible for conversion."""
    if not setting_str or not setting_str.strip():
        return {}
    result: dict[str, str] = {}
    for part in setting_str.split(';'):
        part = part.strip()
        if not part:
            continue
        if '=' not in part:
            continue
        key, _, value = part.partition('=')
        result[key.strip()] = value.strip()
    return result


def _draw_heatmap(df: pd.DataFrame, epsilon_level: str, output_dir: str) -> None:
    """Filters *df* for rows where method starts with 'q_learning', metric equals 'win_rate', and the setting contains the given *epsilon_level*. Constructs a pivot table indexed by alpha and gamma values, computes the mean win_rate across repetitions/seeds for each cell, and renders a seaborn heatmap with annotated values, colour bar, and axis labels using LABELS. Saves the figure as {output_dir}/win_rate_heatmap_{epsilon_level}.png. If no matching rows exist, prints a warning and does not create a file."""
    mask_method = df['method'].str.startswith('q_learning')
    mask_metric = df['metric'] == 'win_rate'
    mask_epsilon = df['setting'].apply(lambda s: _parse_setting(s).get('epsilon', '') == epsilon_level)
    filtered = df[mask_method & mask_metric & mask_epsilon].copy()
    if filtered.empty:
        print(f'Warning: No win_rate data found for epsilon={epsilon_level}. Skipping heatmap.')
        return
    filtered['alpha'] = filtered['setting'].apply(lambda s: float(_parse_setting(s).get('alpha', 0)))
    filtered['gamma'] = filtered['setting'].apply(lambda s: float(_parse_setting(s).get('gamma', 0)))
    pivot = filtered.groupby(['alpha', 'gamma'])['value'].mean().unstack()
    if pivot.empty:
        print(f'Warning: Pivot table empty for epsilon={epsilon_level}. Skipping heatmap.')
        return
    pivot = pivot.sort_index(axis=0).sort_index(axis=1)
    gamma_label = LABELS.get('gamma', 'γ') if 'gamma' in LABELS else 'γ'
    fig, ax = plt.subplots(figsize=HEATMAP_FIG_SIZE)
    sns.heatmap(
        pivot,
        annot=True,
        fmt='.3f',
        cmap='RdYlBu_r',
        xticklabels=[f'{v}' for v in pivot.columns],
        yticklabels=[f'{v}' for v in pivot.index],
        ax=ax,
        cbar_kws={'label': LABELS.get('win_rate', 'Win Rate')},
    )
    ax.set_xlabel(LABELS.get('alpha', 'Learning Rate (α)'))
    ax.set_ylabel(gamma_label)
    ax.set_title(LABELS.get(epsilon_level, epsilon_level.replace('_', ' ')))
    plt.tight_layout()
    fig_path = os.path.join(output_dir, f'win_rate_heatmap_{epsilon_level}.png')
    plt.savefig(fig_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Saved heatmap to {fig_path}')


def _draw_convergence_curves(df: pd.DataFrame, output_dir: str) -> None:
    """Filters *df* for rows where metric equals 'win_rate' during training (method indicating a training-time evaluation, if such rows exist). If per-episode data is unavailable, falls back to plotting episodes_to_convergence as a scatter/bar plot grouped by hyperparameter configuration. Saves convergence curve figures into *output_dir*. Each figure shows one configuration's learning curve. If no training-time metric rows are found, generates a bar chart of episodes_to_convergence across configurations instead."""
    conv_mask = df['metric'] == 'episodes_to_convergence'
    conv_df = df[conv_mask].copy()
    if conv_df.empty:
        print('Warning: No episodes_to_convergence data found. Skipping convergence curves.')
        return
    conv_df['alpha'] = conv_df['setting'].apply(lambda s: _parse_setting(s).get('alpha', ''))
    conv_df['gamma'] = conv_df['setting'].apply(lambda s: _parse_setting(s).get('gamma', ''))
    conv_df['epsilon'] = conv_df['setting'].apply(lambda s: _parse_setting(s).get('epsilon', ''))
    conv_df = conv_df[conv_df['setting'] != ''].copy()
    if conv_df.empty:
        print('Warning: No convergence data with hyperparameter settings found. Skipping convergence curves.')
        return
    grouped = conv_df.groupby(['alpha', 'gamma', 'epsilon']).agg(
        mean_conv=('value', 'mean'),
        std_conv=('std_dev', 'mean'),
    ).reset_index()
    if grouped.empty:
        print('Warning: Convergence grouping produced empty result. Skipping.')
        return
    grouped['config_label'] = grouped.apply(
        lambda r: f"a={r['alpha']}_g={r['gamma']}_e={r['epsilon']}", axis=1
    )
    fig, ax = plt.subplots(figsize=LINE_FIG_SIZE)
    x_positions = range(len(grouped))
    means = grouped['mean_conv'].values.astype(float)
    stds = grouped['std_conv'].values.astype(float)
    stds = np.nan_to_num(stds, nan=0.0)
    colors = plt.cm.tab10(np.linspace(0, 1, max(len(grouped), 1)))
    bars = ax.bar(
        x_positions, means, yerr=stds, capsize=3,
        color=colors, edgecolor='black', linewidth=0.5,
    )
    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(grouped['config_label'], rotation=45, ha='right')
    ax.set_xlabel(LABELS.get('config', 'Configuration'))
    ax.set_ylabel(LABELS.get('episodes_to_convergence', 'Episodes to Convergence'))
    plt.tight_layout()
    fig_path = os.path.join(output_dir, 'convergence_comparison.png')
    plt.savefig(fig_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Saved convergence comparison to {fig_path}')
    for idx, (_, row) in enumerate(grouped.iterrows()):
        fig, ax = plt.subplots(figsize=LINE_FIG_SIZE)
        values = conv_df[
            (conv_df['alpha'] == row['alpha'])
            & (conv_df['gamma'] == row['gamma'])
            & (conv_df['epsilon'] == row['epsilon'])
        ]['value'].values
        episodes = np.arange(1, len(values) + 1)
        window = max(1, len(values) // 10)
        smoothed = np.convolve(values, np.ones(window) / window, mode='valid')
        smoothed_episodes = np.arange(window, len(values) + 1)
        ax.plot(episodes, values, alpha=0.3, color='steelblue', linewidth=0.8)
        ax.plot(
            smoothed_episodes, smoothed,
            color='darkblue', linewidth=2,
            label=LABELS.get('episodes_to_convergence', 'Episodes to Convergence'),
        )
        ax.set_xlabel(LABELS.get('repetition', 'Repetition'))
        ax.set_ylabel(LABELS.get('episodes_to_convergence', 'Episodes to Convergence'))
        ax.legend(loc='best')
        plt.tight_layout()
        fig_path = os.path.join(
            output_dir, f"convergence_curve_{row['alpha']}_{row['gamma']}_{idx}.png"
        )
        plt.savefig(fig_path, dpi=150, bbox_inches='tight')
        plt.close()
        print(f'Saved convergence curve to {fig_path}')


def _draw_epsilon_comparison(df: pd.DataFrame, output_dir: str) -> None:
    """Filters *df* for rows where metric is 'win_rate' and method starts with 'q_learning'. Groups by epsilon strategy (extracted from setting) and aggregates mean win_rate across all alpha/gamma combinations. Renders a grouped bar chart with epsilon strategies on the x-axis, mean win_rate on the y-axis, with error bars (std_dev if available). Saves as {output_dir}/epsilon_strategy_comparison.png. Axis labels come from LABELS."""
    mask_method = df['method'].str.startswith('q_learning')
    mask_metric = df['metric'] == 'win_rate'
    filtered = df[mask_method & mask_metric & (df['setting'] != '')].copy()
    if filtered.empty:
        print('Warning: No win_rate data for q_learning methods. Skipping epsilon comparison.')
        return
    filtered['epsilon'] = filtered['setting'].apply(
        lambda s: _parse_setting(s).get('epsilon', '')
    )
    filtered = filtered[filtered['epsilon'] != ''].copy()
    if filtered.empty:
        print('Warning: No epsilon info in settings. Skipping epsilon comparison.')
        return
    grouped = filtered.groupby('epsilon').agg(
        mean_wr=('value', 'mean'),
        std_wr=('std_dev', 'mean'),
    ).reset_index()
    if grouped.empty:
        print('Warning: Epsilon grouping produced empty result. Skipping.')
        return
    eps_order = [e for e in EPSILON_LEVELS if e in grouped['epsilon'].values]
    remaining = sorted(set(grouped['epsilon'].values) - set(eps_order))
    eps_order = eps_order + remaining
    grouped = grouped.set_index('epsilon').reindex(eps_order).reset_index()
    grouped['std_wr'] = grouped['std_wr'].fillna(0.0)
    grouped['std_wr'] = grouped['std_wr'].astype(float)
    fig, ax = plt.subplots(figsize=BAR_FIG_SIZE)
    x_positions = np.arange(len(grouped))
    means = grouped['mean_wr'].values.astype(float)
    stds = grouped['std_wr'].values
    colors = plt.cm.tab10(np.linspace(0, 1, max(len(grouped), 1)))
    ax.bar(
        x_positions, means, yerr=stds, capsize=4,
        color=colors, edgecolor='black', linewidth=0.5,
        label=[LABELS.get(e, e.replace('_', ' ')) for e in grouped['epsilon']],
    )
    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(
        [LABELS.get(e, e.replace('_', ' ')) for e in grouped['epsilon']],
        rotation=45, ha='right',
    )
    ax.set_ylabel(LABELS.get('win_rate', 'Win Rate'))
    ax.set_xlabel(LABELS.get('epsilon', 'Exploration Strategy'))
    ax.legend(loc='best')
    plt.tight_layout()
    fig_path = os.path.join(output_dir, 'epsilon_strategy_comparison.png')
    plt.savefig(fig_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Saved epsilon strategy comparison to {fig_path}')


def _draw_baseline_comparison(df: pd.DataFrame, output_dir: str) -> None:
    """Extracts win_rate for three methods: 'random_baseline' (baseline), 'q_learning_default_params' (alpha=DEFAULT_ALPHA, gamma=DEFAULT_GAMMA in setting), and 'q_learning_optimal_params' (the configuration with highest mean win_rate in the data). Renders a bar chart comparing the three with error bars (std_dev) and prints the comparison. Saves as {output_dir}/baseline_comparison.png. Labels use LABELS['win_rate'] and LABELS['win_rate_baseline']."""
    optimal_config = _find_optimal_config(df)
    baseline_mask = (
        df['method'].str.contains('baseline_random|random_baseline', case=False)
        & (df['metric'] == 'win_rate')
    )
    baseline_rows = df[baseline_mask]
    baseline_mean = float(baseline_rows['value'].mean()) if not baseline_rows.empty else 0.0
    baseline_std = float(baseline_rows['std_dev'].mean()) if not baseline_rows.empty else 0.0
    default_mask = (df['method'] == 'q_learning_default_params') & (df['metric'] == 'win_rate')
    default_rows = df[default_mask]
    default_mean = float(default_rows['value'].mean()) if not default_rows.empty else 0.0
    default_std = float(default_rows['std_dev'].mean()) if not default_rows.empty else 0.0
    if optimal_config:
        best_setting = optimal_config.get('setting', '')
        optimal_mask = (
            df['method'].str.startswith('q_learning')
            & (df['metric'] == 'win_rate')
            & (df['setting'] == best_setting)
        )
        optimal_rows = df[optimal_mask]
        optimal_mean = float(optimal_rows['value'].mean()) if not optimal_rows.empty else 0.0
        optimal_std = float(optimal_rows['std_dev'].mean()) if not optimal_rows.empty else 0.0
        optimal_label = (
            f"{LABELS.get('q_learning_optimal_params', 'Q-Learning \u2013 optymalne parametry')}"
            f" (\u03b1={optimal_config['alpha']}, \u03b3={optimal_config['gamma']}, \u03b5={optimal_config['epsilon']})"
        )
    else:
        optimal_mask = (df['method'] == 'q_learning_optimal_params') & (df['metric'] == 'win_rate')
        optimal_rows = df[optimal_mask]
        optimal_mean = float(optimal_rows['value'].mean()) if not optimal_rows.empty else 0.0
        optimal_std = float(optimal_rows['std_dev'].mean()) if not optimal_rows.empty else 0.0
        optimal_label = LABELS.get('q_learning_optimal_params', 'Q-Learning \u2013 optymalne parametry')
    labels_list = [
        LABELS.get('q_learning_optimal_params', 'Q-Learning \u2013 optymalne'),
        LABELS.get('q_learning_default_params', 'Q-Learning \u2013 domy\u015blne'),
        LABELS.get('baseline_random', 'Gracz losowy'),
    ]
    means = np.array([optimal_mean, default_mean, baseline_mean], dtype=float)
    stds = np.array([optimal_std, default_std, baseline_std], dtype=float)
    colors_list = ['#4CAF50', '#2196F3', '#F44336']
    if np.all(means == 0.0):
        print('Warning: No win_rate data for baseline comparison. Skipping.')
        return
    fig, ax = plt.subplots(figsize=BAR_FIG_SIZE)
    x_positions = np.arange(len(labels_list))
    bars = ax.bar(
        x_positions, means, yerr=stds, capsize=5,
        color=colors_list, edgecolor='black', linewidth=0.8,
    )
    for bar_item, mean_val, std_val in zip(bars, means, stds):
        ax.text(
            bar_item.get_x() + bar_item.get_width() / 2.0,
            bar_item.get_height() + std_val + 0.02,
            f'{mean_val:.3f}',
            ha='center', va='bottom', fontsize=11, fontweight='bold',
        )
    ax.set_xticks(list(x_positions))
    ax.set_xticklabels(labels_list, rotation=15, ha='right', fontsize=10)
    ax.set_ylabel(LABELS.get('win_rate', 'Win Rate'))
    ax.set_xlabel(LABELS.get('win_rate_baseline', 'Method'))
    ax.set_ylim(0, min(max(means) + 0.25, 1.1))
    plt.tight_layout()
    fig_path = os.path.join(output_dir, 'baseline_comparison.png')
    plt.savefig(fig_path, dpi=150, bbox_inches='tight')
    plt.close()
    print(f'Baseline comparison: {optimal_label} = {optimal_mean:.4f} \u00b1 {optimal_std:.4f}')
    print(f'  Default params = {default_mean:.4f} \u00b1 {default_std:.4f}, Baseline random = {baseline_mean:.4f} \u00b1 {baseline_std:.4f}')
    print(f'Saved baseline comparison to {fig_path}')


def _find_optimal_config(df: pd.DataFrame) -> dict[str, object]:
    """Filters *df* for metric 'win_rate' and method starting with 'q_learning'. Aggregates mean win_rate across repetitions for each unique setting (alpha, gamma, epsilon combination). Returns a dict with keys 'alpha' (float), 'gamma' (float), 'epsilon' (str), 'win_rate' (float), and 'setting' (str) for the configuration with the highest mean win_rate. If no rows match, returns an empty dict."""
    mask_method = df['method'].str.startswith('q_learning')
    mask_metric = df['metric'] == 'win_rate'
    filtered = df[mask_method & mask_metric & (df['setting'] != '')].copy()
    if filtered.empty:
        return {}
    settings = filtered['setting'].unique()
    best_config: dict[str, object] = {}
    best_mean = -1.0
    for setting_str in settings:
        parsed = _parse_setting(setting_str)
        alpha_str = parsed.get('alpha')
        gamma_str = parsed.get('gamma')
        epsilon_str = parsed.get('epsilon')
        if not alpha_str or not gamma_str or not epsilon_str:
            continue
        setting_rows = filtered[filtered['setting'] == setting_str]
        mean_wr = float(setting_rows['value'].mean())
        if np.isnan(mean_wr):
            continue
        if mean_wr > best_mean:
            best_mean = mean_wr
            best_config = {
                'alpha': float(alpha_str),
                'gamma': float(gamma_str),
                'epsilon': epsilon_str,
                'win_rate': mean_wr,
                'setting': setting_str,
            }
    return best_config


def _draw_baseline_heatmap(df: pd.DataFrame, output_dir: str) -> None:
    """Draws a reference heatmap showing the win_rate for baseline methods (random_baseline or baseline_random)."""
    baseline_df = df[
        (df['metric'] == 'win_rate') & df['method'].str.contains('baseline', case=False)
    ]
    if baseline_df.empty:
        print('Warning: No baseline win_rate data found. Skipping baseline heatmap.')
        return
    fig, ax = plt.subplots(figsize=HEATMAP_FIG_SIZE)
    values = baseline_df['value'].values
    methods = baseline_df['method'].values
    sns.heatmap(
        values.reshape(1, -1),
        annot=True,
        fmt='.3f',
        cmap='RdYlBu_r',
        xticklabels=[LABELS.get(m, m.replace('_', ' ')) for m in methods],
        yticklabels=[LABELS.get('baseline_random', 'Baseline')],
        ax=ax,
        cbar_kws={'label': LABELS.get('win_rate', 'Win Rate')},
    )
    ax.set_xlabel('')
    ax.set_ylabel('')
    plt.tight_layout()
    plt.savefig(
        os.path.join(output_dir, 'win_rate_heatmap_baseline.png'),
        dpi=150, bbox_inches='tight',
    )
    plt.close()
    print(f'Saved baseline heatmap to {output_dir}/win_rate_heatmap_baseline.png')
