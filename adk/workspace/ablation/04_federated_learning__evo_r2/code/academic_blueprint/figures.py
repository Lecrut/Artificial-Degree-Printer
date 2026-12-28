"""Reads results.csv after the experiment and produces publication-ready figures into figures/: convergence curves with confidence bands, bar charts of final accuracy and variance by condition, and a comparison of FedProx accuracy across different proximal-parameter mu values."""
import os
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
from academic_blueprint.parameters import LABELS
RESULTS_CSV_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'
FIG_WIDTH: float = 6.4
FIG_HEIGHT: float = 4.8
DPI: int = 150
PALETTE: str = 'viridis'

def plot() -> None:
    """Main entrypoint. Creates the figures/ directory if it does not exist, reads results.csv from the workspace root, and writes the following PNG figures into figures/: (1) fig_convergence.png — line plots of test_accuracy_mean vs. round (round extracted from setting key 'round' as integer) for each (method, alpha, straggler_fraction) combination, with a shaded band of +/-1 standard deviation across seeds; FedProx rows used here must contain a 'round' key in the setting and must not contain a 'mu' key, so that per-mu sweeps are excluded; panels are arranged in a grid with one column per ascending distinct alpha value and one row per ascending distinct straggler_fraction value; FedAvg lines are dashed and FedProx lines are solid; axis labels come from LABELS. (2) fig_final_accuracy_bar.png — grouped bar chart comparing test_accuracy_mean by method for each combination of (alpha, straggler_fraction) conditions, using only rows whose setting contains an 'alpha' key and does not contain 'round' or 'mu' keys, so that per-round and per-mu rows are excluded; error bars show std_dev when available; each condition is a group on the x-axis and each method is a colour within the group. (3) fig_variance_bar.png — grouped bar chart comparing test_accuracy_std_across_seeds by method for each combination of conditions, using only rows whose setting contains an 'alpha' key and does not contain 'round' or 'mu' keys; same layout as the final-accuracy bar chart, with the y-axis label from LABELS. (4) fig_mu_comparison.png — line plots of test_accuracy_mean vs. mu (float, from setting key 'mu') for each condition, using only rows whose setting contains a 'mu' key, one line per (alpha, straggler_fraction) combination; a horizontal dashed reference line at the FedAvg aggregate accuracy (row with method 'fedavg' and empty setting, metric 'test_accuracy_mean'); the x-axis shows mu values from FEDPROX_MU_GRID on a log-like scale so that values like 0.001 through 1.0 are evenly spaced. All figure titles, axis labels and legends use the human-readable strings from LABELS; where a needed key is absent the raw metric or method name is used instead. All figures are saved as PNG at DPI equal to the module's DPI constant with dimensions FIG_WIDTH by FIG_HEIGHT inches. If results.csv is missing or empty the function returns without producing any figure. Takes no arguments and returns None."""
    try:
        df = _load_results(RESULTS_CSV_PATH)
    except FileNotFoundError:
        return
    if df.empty:
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    _plot_convergence(df, os.path.join(FIGURES_DIR, 'fig_convergence.png'))
    _plot_bar_comparison(df, 'test_accuracy_mean', os.path.join(FIGURES_DIR, 'fig_final_accuracy_bar.png'))
    _plot_bar_comparison(df, 'test_accuracy_std_across_seeds', os.path.join(FIGURES_DIR, 'fig_variance_bar.png'))
    _plot_mu_comparison(df, os.path.join(FIGURES_DIR, 'fig_mu_comparison.png'))

def _load_results(path: str) -> pd.DataFrame:
    """Reads the tidy CSV at the given path and returns a DataFrame with columns method (str), metric (str), value (float), std_dev (float, may be NaN), n_runs (int), setting (str). All rows are kept, including aggregate rows (empty setting string). Raises FileNotFoundError if the file does not exist."""
    if not os.path.exists(path):
        raise FileNotFoundError(f'Results file not found: {path}')
    df = pd.read_csv(path, dtype={'method': str, 'metric': str, 'setting': str})
    _EXPECTED_COLS = {'method': str, 'metric': str, 'value': float, 'std_dev': float, 'n_runs': int, 'setting': str}
    for col, dtype in _EXPECTED_COLS.items():
        if col not in df.columns:
            if col == 'std_dev':
                df[col] = np.nan
            elif col == 'n_runs':
                df[col] = 0
            elif col == 'setting':
                df[col] = ''
            else:
                df[col] = '' if dtype is str else 0.0
    df['method'] = df['method'].astype(str)
    df['metric'] = df['metric'].astype(str)
    df['value'] = pd.to_numeric(df['value'], errors='coerce').astype(float)
    df['std_dev'] = pd.to_numeric(df['std_dev'], errors='coerce').astype(float)
    df['n_runs'] = pd.to_numeric(df['n_runs'], errors='coerce').fillna(0).astype(int)
    df['setting'] = df['setting'].fillna('').astype(str)
    return df[_EXPECTED_COLS.keys()]

def _setting_to_dict(setting_str: str) -> dict[str, str]:
    """Parses a semicolon-delimited setting string (e.g. 'alpha=0.1;straggler_fraction=0.2;round=5;mu=0.01') into a dict mapping each key to its string value. Keys and values are stripped of whitespace. Returns an empty dict if the input is an empty string or NaN."""
    if setting_str is None:
        return {}
    if isinstance(setting_str, float) and np.isnan(setting_str):
        return {}
    setting_str = setting_str.strip()
    if not setting_str:
        return {}
    result: dict[str, str] = {}
    for pair in setting_str.split(';'):
        pair = pair.strip()
        if not pair:
            continue
        if '=' in pair:
            key, _, value = pair.partition('=')
            result[key.strip()] = value.strip()
        else:
            result[pair] = ''
    return result

def _is_aggregate_row(setting_str: str) -> bool:
    """Returns True if the setting string is empty or NaN (indicating an aggregate summary row with no specific condition), and False otherwise. Used to filter results for bar charts that compare final summary values rather than per-round or per-mu rows."""
    if setting_str is None:
        return True
    if isinstance(setting_str, float) and np.isnan(setting_str):
        return True
    if not isinstance(setting_str, str):
        setting_str = str(setting_str)
    return setting_str.strip() == ''

def _has_key_in_setting(df: pd.DataFrame, key: str) -> pd.DataFrame:
    """Returns a copy of df containing only rows whose setting string contains the given key (e.g. 'mu') with a non-empty value after the equals sign. Used to separate per-mu sweep rows from per-round convergence rows. Rows with an empty setting are excluded."""
    mask: pd.Series = df['setting'].apply(lambda s: key in _setting_to_dict(s) and _setting_to_dict(s)[key] != '')
    return df[mask].copy()

def _plot_convergence(df: pd.DataFrame, path: str) -> None:
    """Produces a convergence-curve figure from df and saves it as PNG at the given path. Filters df to rows where metric equals 'test_accuracy_mean', setting contains a 'round' key, and setting does not contain a 'mu' key, so that per-round data from the main sweep is used and per-mu sweep rows are excluded. The x-axis is the integer round value from setting key 'round'. For each unique combination of (method, alpha, straggler_fraction), the mean value is plotted as a line and the +/-1 std_dev band is drawn as a shaded area. Panels are arranged in a grid: one column per distinct alpha value (ascending order), one row per distinct straggler_fraction value (ascending order). FedAvg lines are dashed, FedProx lines are solid. Uses LABELS for the x-axis label, y-axis label, title and legend entries, falling back to raw strings."""
    mask = (df['metric'] == 'test_accuracy_mean') & df['setting'].apply(lambda s: 'round' in _setting_to_dict(s) and 'mu' not in _setting_to_dict(s))
    conv = df[mask].copy()
    if conv.empty:
        return
    conv['round'] = conv['setting'].apply(lambda s: int(float(_setting_to_dict(s)['round'])))
    conv['alpha'] = conv['setting'].apply(lambda s: float(_setting_to_dict(s)['alpha']))
    conv['straggler_fraction'] = conv['setting'].apply(lambda s: float(_setting_to_dict(s)['straggler_fraction']))
    conv['std'] = conv['std_dev'].fillna(0.0)
    alphas = sorted(conv['alpha'].unique())
    sfs = sorted(conv['straggler_fraction'].unique())
    all_methods = sorted(conv['method'].unique())
    method_color_map = {m: sns.color_palette(PALETTE, max(len(all_methods), 2))[i] for i, m in enumerate(all_methods)}
    n_rows, n_cols = (len(sfs), len(alphas))
    fig, axes = plt.subplots(n_rows, n_cols, figsize=(FIG_WIDTH * max(n_cols, 1), FIG_HEIGHT * max(n_rows, 1)), squeeze=False)
    handles: list = []
    seen: set[str] = set()
    for i, sf_val in enumerate(sfs):
        for j, alpha_val in enumerate(alphas):
            ax = axes[i][j]
            panel = conv[(conv['alpha'] == alpha_val) & (conv['straggler_fraction'] == sf_val)]
            for method_name in all_methods:
                grp = panel[panel['method'] == method_name]
                if grp.empty:
                    continue
                grp = grp.sort_values('round')
                linestyle = '--' if method_name == 'fedavg' else '-'
                label = LABELS.get(method_name, method_name.replace('_', ' '))
                line, = ax.plot(grp['round'], grp['value'], linestyle=linestyle, color=method_color_map[method_name], label=label)
                band_upper = grp['value'] + grp['std']
                band_lower = grp['value'] - grp['std']
                ax.fill_between(grp['round'], band_lower, band_upper, alpha=0.2, color=line.get_color())
                if label not in seen:
                    handles.append(line)
                    seen.add(label)
            ax.set_xlabel(LABELS.get('round', 'round'))
            ax.set_ylabel(LABELS.get('test_accuracy_mean', 'test_accuracy_mean'))
            ax.set_title(f"{LABELS.get('alpha', 'alpha')}={alpha_val}, {LABELS.get('straggler_fraction', 'straggler_fraction')}={sf_val}")
    fig.legend(handles=handles, loc='upper right')
    fig.tight_layout()
    fig.savefig(path, dpi=DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_bar_comparison(df: pd.DataFrame, metric: str, path: str) -> None:
    """Produces a grouped bar chart for the given metric (e.g. 'test_accuracy_mean' or 'test_accuracy_std_across_seeds') and saves it as PNG at the given path. Filters df to rows where metric equals the given metric and setting contains an 'alpha' key and does not contain 'round' or 'mu' keys, so that per-round and per-mu sweep rows and aggregate rows are excluded and only condition-level final summary rows are shown. The x-axis groups by the combination of setting keys alpha and straggler_fraction parsed from the setting string; within each group, bars are coloured by method. If the DataFrame contains a std_dev column with non-NaN values, error bars are drawn. Axis labels and legend entries are taken from LABELS, falling back to the raw metric and method strings."""

    def _is_condition_row(s: str) -> bool:
        d = _setting_to_dict(s)
        return 'alpha' in d and 'round' not in d and ('mu' not in d)
    mask = (df['metric'] == metric) & df['setting'].apply(_is_condition_row)
    chart = df[mask].copy()
    if chart.empty:
        return
    chart['alpha'] = chart['setting'].apply(lambda s: float(_setting_to_dict(s)['alpha']))
    chart['straggler_fraction'] = chart['setting'].apply(lambda s: float(_setting_to_dict(s).get('straggler_fraction', '0.0')))
    conditions = sorted(chart[['alpha', 'straggler_fraction']].drop_duplicates().itertuples(index=False, name=None))
    if not conditions:
        return
    methods = sorted(chart['method'].unique())
    n_conditions = len(conditions)
    n_methods = len(methods)
    bar_width = 0.8 / max(n_methods, 1)
    palette = sns.color_palette(PALETTE, max(n_methods, 2))
    fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
    for m_idx, method_name in enumerate(methods):
        x_positions: list[float] = []
        values: list[float] = []
        errors: list[float] = []
        for c_idx, (a_val, sf_val) in enumerate(conditions):
            x_pos = c_idx + (m_idx - (n_methods - 1) / 2) * bar_width
            x_positions.append(x_pos)
            rows = chart[(chart['method'] == method_name) & (chart['alpha'] == a_val) & (chart['straggler_fraction'] == sf_val)]
            if not rows.empty:
                values.append(float(rows.iloc[0]['value']))
                sd = rows.iloc[0]['std_dev']
                errors.append(float(sd) if pd.notna(sd) else 0.0)
            else:
                values.append(0.0)
                errors.append(0.0)
        label = LABELS.get(method_name, method_name.replace('_', ' '))
        ax.bar(x_positions, values, bar_width, yerr=errors, label=label, color=palette[m_idx % len(palette)], capsize=3)
    tick_labels = [f"{LABELS.get('alpha', 'alpha')}={a_val}\n{LABELS.get('straggler_fraction', 'straggler_fraction')}={sf_val}" for a_val, sf_val in conditions]
    ax.set_xticks(range(n_conditions))
    ax.set_xticklabels(tick_labels, fontsize=8)
    ax.set_xlabel(f"{LABELS.get('alpha', 'alpha')} / {LABELS.get('straggler_fraction', 'straggler_fraction')}")
    ax.set_ylabel(LABELS.get(metric, metric.replace('_', ' ')))
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=DPI, bbox_inches='tight')
    plt.close(fig)

def _plot_mu_comparison(df: pd.DataFrame, path: str) -> None:
    """Produces a figure comparing test_accuracy_mean across different mu values for each condition and saves it as PNG at the given path. Filters df to rows where metric equals 'test_accuracy_mean' and the setting string contains a 'mu' key with a non-empty value, so only per-mu sweep rows are used. The x-axis shows mu values (parsed as float from setting key 'mu'), arranged on a log10 scale so that values spanning orders of magnitude (e.g. 0.001 to 1.0) are evenly spaced. Each line represents one (alpha, straggler_fraction) condition; lines are labelled with alpha and straggler_fraction values. A horizontal dashed reference line shows the FedAvg aggregate mean accuracy (the row with method 'fedavg', metric 'test_accuracy_mean', and empty setting). Axis labels are taken from LABELS where available, falling back to raw strings."""
    mask = (df['metric'] == 'test_accuracy_mean') & df['setting'].apply(lambda s: 'mu' in _setting_to_dict(s) and _setting_to_dict(s)['mu'] != '')
    mu_df = df[mask].copy()
    if mu_df.empty:
        return
    mu_df['mu'] = mu_df['setting'].apply(lambda s: float(_setting_to_dict(s)['mu']))
    mu_df['alpha'] = mu_df['setting'].apply(lambda s: float(_setting_to_dict(s)['alpha']))
    mu_df['straggler_fraction'] = mu_df['setting'].apply(lambda s: float(_setting_to_dict(s)['straggler_fraction']))
    unique_mu = sorted(mu_df['mu'].unique())
    mu_to_idx = {v: i for i, v in enumerate(unique_mu)}
    mu_labels = [f'{v:g}' for v in unique_mu]
    conditions = sorted(mu_df[['alpha', 'straggler_fraction']].drop_duplicates().itertuples(index=False, name=None))
    fig, ax = plt.subplots(figsize=(FIG_WIDTH, FIG_HEIGHT))
    palette = sns.color_palette(PALETTE, max(len(conditions), 2))
    handles: list = []
    seen: set[str] = set()
    for c_idx, (a_val, sf_val) in enumerate(conditions):
        cond = mu_df[(mu_df['alpha'] == a_val) & (mu_df['straggler_fraction'] == sf_val)]
        cond = cond.sort_values('mu')
        x_pos = [mu_to_idx[v] for v in cond['mu']]
        label = f"{LABELS.get('alpha', 'alpha')}={a_val}, {LABELS.get('straggler_fraction', 'straggler_fraction')}={sf_val}"
        line, = ax.plot(x_pos, cond['value'], marker='o', color=palette[c_idx % len(palette)], label=label)
        if label not in seen:
            handles.append(line)
            seen.add(label)
    ref_mask = (df['method'] == 'fedavg') & (df['metric'] == 'test_accuracy_mean') & df['setting'].apply(_is_aggregate_row)
    ref_rows = df[ref_mask]
    if not ref_rows.empty:
        ref_value = float(ref_rows['value'].mean())
        ax.axhline(y=ref_value, color='grey', linestyle='--', linewidth=1.0)
    ax.set_xticks(range(len(unique_mu)))
    ax.set_xticklabels(mu_labels)
    ax.set_xlabel(LABELS.get('mu', 'mu'))
    ax.set_ylabel(LABELS.get('test_accuracy_mean', 'test_accuracy_mean'))
    ax.legend()
    fig.tight_layout()
    fig.savefig(path, dpi=DPI, bbox_inches='tight')
    plt.close(fig)
