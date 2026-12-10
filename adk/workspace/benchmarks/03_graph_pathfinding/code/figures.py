"""Reads results.csv and produces publication-quality figures for the WA* vs Dijkstra experiment: node expansion reduction vs weight, suboptimality ratio vs weight, and inflection-point identification."""
import os
import pandas as pd
import numpy as np
import matplotlib
import matplotlib.pyplot as plt
from config import PATH_COST_SUBOPTIMALITY_THRESHOLD
RESULTS_CSV_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'

def create_plots() -> None:
    """Reads results.csv (method, metric, value, std_dev, n_runs, setting), creates the figures/ directory if absent, and writes three PNG figures into it. Uses an empty setting column as the aggregate row per (method, metric) and parses key=value pairs from non-empty setting strings. Figure 1 (node_expansions_vs_weight.png): line plot of mean node expansions versus epsilon weight, one line per grid-size-and-density setting, with Dijkstra shown as a horizontal reference line; labels, legend, and grid enabled. Figure 2 (suboptimality_vs_weight.png): line plot of mean path_cost_suboptimality_ratio versus epsilon weight, with a horizontal dashed line at PATH_COST_SUBOPTIMALITY_THRESHOLD marking the 5% acceptance criterion; one line per setting. Figure 3 (inflection_point.png): numerical derivative of both the mean expansion-reduction fraction and the mean suboptimality ratio with respect to epsilon (from the aggregate rows), plotted on twin y-axes, with a vertical dashed line at the inflection point epsilon* where suboptimality growth overtakes further expansion-reduction gain. Each figure is saved as a PNG at publication quality (at least 300 dpi). If results.csv is missing or any expected metric is absent, the function raises FileNotFoundError or ValueError respectively. If no valid inflection point can be identified, figure 3 is omitted and a warning is printed."""
    matplotlib.use('Agg')
    df = _load_results(RESULTS_CSV_PATH)
    expected_metrics = {'node_expansions', 'path_cost_suboptimality_ratio'}
    metrics_in_df = set(df['metric'].unique())
    if not expected_metrics.issubset(metrics_in_df):
        missing = expected_metrics - metrics_in_df
        raise ValueError(f'Missing expected metrics in results: {missing}')
    os.makedirs(FIGURES_DIR, exist_ok=True)
    dijkstra_mask = df['method'].str.lower().str.contains('dijkstra') & (df['setting'] == '') & (df['metric'] == 'node_expansions')
    dijkstra_rows = df[dijkstra_mask]
    if dijkstra_rows.empty:
        raise ValueError('No Dijkstra aggregate node_expansions row found')
    dijkstra_expansions = float(dijkstra_rows['value'].iloc[0])
    wa_mask = ~df['method'].str.lower().str.contains('dijkstra') & (df['setting'] != '') & (df['metric'] == 'node_expansions')
    wa_expansions = df[wa_mask].copy()
    _plot_expansion_reduction(wa_expansions, dijkstra_expansions, os.path.join(FIGURES_DIR, 'node_expansions_vs_weight.png'))
    wa_subopt_mask = ~df['method'].str.lower().str.contains('dijkstra') & (df['setting'] != '') & (df['metric'] == 'path_cost_suboptimality_ratio')
    wa_subopt = df[wa_subopt_mask].copy()
    _plot_suboptimality(wa_subopt, os.path.join(FIGURES_DIR, 'suboptimality_vs_weight.png'))
    agg_mask = (df['setting'] == '') & df['metric'].isin(['node_expansions', 'path_cost_suboptimality_ratio'])
    agg_df = df[agg_mask].copy()
    wa_agg_mask = ~agg_df['method'].str.lower().str.contains('dijkstra')
    wa_agg = agg_df[wa_agg_mask]
    setting_epsilons: dict[float, float] = {}
    all_setting_rows = df[df['setting'] != '']
    for _, row in all_setting_rows.iterrows():
        params = _parse_setting(row['setting'])
        if 'epsilon' in params:
            setting_epsilons[float(params['epsilon'])] = float(params['epsilon'])
    if not setting_epsilons:
        epsilons_list = [0.0]
    else:
        epsilons_list = sorted(setting_epsilons.keys())
    reduction_fracs: list[float] = []
    subopts: list[float] = []
    for eps in epsilons_list:
        eps_str = repr(eps)
        eps_str_alt = f'{eps:g}'
        node_mask = wa_agg['metric'] == 'node_expansions'
        subopt_mask = wa_agg['metric'] == 'path_cost_suboptimality_ratio'
        node_eps_mask = node_mask & wa_agg['setting'].apply(lambda s: f'epsilon={eps_str}' in s or f'epsilon={eps_str_alt}' in s or f'epsilon={eps}' in s)
        subopt_eps_mask = subopt_mask & wa_agg['setting'].apply(lambda s: f'epsilon={eps_str}' in s or f'epsilon={eps_str_alt}' in s or f'epsilon={eps}' in s)
        node_val = wa_agg[node_eps_mask]['value']
        subopt_val = wa_agg[subopt_eps_mask]['value']
        if node_val.empty or subopt_val.empty:
            reduction_fracs.append(0.0)
            subopts.append(0.0)
        else:
            reduction_fracs.append(float(1.0 - node_val.iloc[0] / dijkstra_expansions))
            subopts.append(float(subopt_val.iloc[0]))
    try:
        inflection = _find_inflection_point(epsilons_list, reduction_fracs, subopts)
        _plot_inflection_point(wa_agg, os.path.join(FIGURES_DIR, 'inflection_point.png'))
    except (ValueError, IndexError) as exc:
        print(f'WARNING: inflection-point figure omitted: {exc}')

def _load_results(csv_path: str) -> pd.DataFrame:
    """Reads the CSV file at csv_path and returns a DataFrame with columns 'method', 'metric', 'value', 'std_dev', 'n_runs', 'setting'. Rows where setting is an empty string are aggregate rows. Raises FileNotFoundError if csv_path does not exist."""
    if not os.path.exists(csv_path):
        raise FileNotFoundError(f'Results CSV not found: {csv_path}')
    df = pd.read_csv(csv_path)
    if 'setting' not in df.columns:
        df['setting'] = ''
    df['setting'] = df['setting'].fillna('').astype(str)
    return df

def _parse_setting(setting_str: str) -> dict[str, str]:
    """Parses a semicolon-delimited key=value setting string (e.g. 'grid_size=100;density=0.2') into a dict mapping each key (str) to its value (str). Returns an empty dict for an empty string."""
    if not setting_str:
        return {}
    result: dict[str, str] = {}
    for pair in setting_str.split(';'):
        pair = pair.strip()
        if '=' in pair:
            key, _, value = pair.partition('=')
            result[key.strip()] = value.strip()
    return result

def _plot_expansion_reduction(aggregate: pd.DataFrame, dijkstra_expansions: float, output_path: str) -> None:
    """Creates and saves a line plot of mean node_expansions versus epsilon for each grid-size-and-density setting. aggregate is the subset of the results DataFrame containing only rows where metric is 'node_expansions' and setting is non-empty, indexed and grouped so that epsilon can be extracted from the setting or from the WEIGHT_VALUES correspondence. A horizontal reference line at dijkstra_expansions is drawn. The figure is saved as a PNG at output_path."""
    fig, ax = plt.subplots(figsize=(8, 5))
    if aggregate.empty:
        ax.axhline(y=dijkstra_expansions, color='red', linestyle='--', label='Dijkstra (reference)')
        ax.set_xlabel('Epsilon (WA* weight)')
        ax.set_ylabel('Mean Node Expansions')
        ax.set_title('WA* Node Expansions vs Weight')
        ax.legend()
        ax.grid(True)
        fig.tight_layout()
        fig.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        return
    settings_parsed = aggregate['setting'].apply(_parse_setting)
    aggregate = aggregate.copy()
    aggregate['_epsilon'] = settings_parsed.apply(lambda d: float(d.get('epsilon', 0.0)))
    aggregate['_group'] = settings_parsed.apply(lambda d: f"size={d.get('grid_size', '?')},density={d.get('density', '?')}")
    for group_label, group_df in aggregate.groupby('_group'):
        sorted_group = group_df.sort_values('_epsilon')
        ax.plot(sorted_group['_epsilon'], sorted_group['value'], marker='o', label=group_label)
    ax.axhline(y=dijkstra_expansions, color='red', linestyle='--', linewidth=1.5, label='Dijkstra (reference)')
    ax.set_xlabel('Epsilon (WA* weight)')
    ax.set_ylabel('Mean Node Expansions')
    ax.set_title('WA* Node Expansions vs Weight')
    ax.legend()
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)

def _plot_suboptimality(aggregate: pd.DataFrame, output_path: str) -> None:
    """Creates and saves a line plot of mean path_cost_suboptimality_ratio versus epsilon for each grid-size-and-density setting. A horizontal dashed line at PATH_COST_SUBOPTIMALITY_THRESHOLD is drawn. The figure is saved as a PNG at output_path."""
    fig, ax = plt.subplots(figsize=(8, 5))
    if aggregate.empty:
        ax.axhline(y=PATH_COST_SUBOPTIMALITY_THRESHOLD, color='red', linestyle='--', label=f'Threshold ({PATH_COST_SUBOPTIMALITY_THRESHOLD})')
        ax.set_xlabel('Epsilon (WA* weight)')
        ax.set_ylabel('Path Cost Suboptimality Ratio')
        ax.set_title('Suboptimality Ratio vs Weight')
        ax.legend()
        ax.grid(True)
        fig.tight_layout()
        fig.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
        return
    settings_parsed = aggregate['setting'].apply(_parse_setting)
    aggregate = aggregate.copy()
    aggregate['_epsilon'] = settings_parsed.apply(lambda d: float(d.get('epsilon', 0.0)))
    aggregate['_group'] = settings_parsed.apply(lambda d: f"size={d.get('grid_size', '?')},density={d.get('density', '?')}")
    for group_label, group_df in aggregate.groupby('_group'):
        sorted_group = group_df.sort_values('_epsilon')
        ax.plot(sorted_group['_epsilon'], sorted_group['value'], marker='s', label=group_label)
    ax.axhline(y=PATH_COST_SUBOPTIMALITY_THRESHOLD, color='red', linestyle='--', linewidth=1.5, label=f'Threshold ({PATH_COST_SUBOPTIMALITY_THRESHOLD})')
    ax.set_xlabel('Epsilon (WA* weight)')
    ax.set_ylabel('Path Cost Suboptimality Ratio')
    ax.set_title('Suboptimality Ratio vs Weight')
    ax.legend()
    ax.grid(True)
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)

def _plot_inflection_point(aggregate: pd.DataFrame, output_path: str) -> None:
    """Computes the numerical derivative of the mean node-expansion reduction fraction and the mean suboptimality ratio with respect to epsilon from the aggregate rows (empty setting), then plots both derivatives on twin y-axes. A vertical dashed line marks the inflection point epsilon*, defined as the smallest epsilon at which the suboptimality derivative exceeds the expansion-reduction derivative in magnitude, indicating that further weight increases yield diminishing node-expansion gains at accelerating suboptimality cost. Saves the figure as a PNG at output_path. If no valid inflection point exists, raises ValueError."""
    from config import WEIGHT_VALUES
    node_rows = aggregate[aggregate['metric'] == 'node_expansions']
    subopt_rows = aggregate[aggregate['metric'] == 'path_cost_suboptimality_ratio']
    dijkstra_mask = node_rows['value'] == node_rows['value'].max()
    if dijkstra_mask.any():
        dijkstra_exp = float(node_rows[dijkstra_mask]['value'].iloc[0])
    else:
        dijkstra_exp = float(node_rows['value'].max())
    epsilons: list[float] = sorted(WEIGHT_VALUES)
    reduction_fracs: list[float] = []
    subopts: list[float] = []
    for eps in epsilons:
        eps_str = repr(eps)
        eps_str_alt = f'{eps:g}'
        node_eps_mask = node_rows['setting'].apply(lambda s: f'epsilon={eps_str}' in s or f'epsilon={eps_str_alt}' in s or f'epsilon={eps}' in s)
        subopt_eps_mask = subopt_rows['setting'].apply(lambda s: f'epsilon={eps_str}' in s or f'epsilon={eps_str_alt}' in s or f'epsilon={eps}' in s)
        node_val = node_rows[node_eps_mask]['value']
        subopt_val = subopt_rows[subopt_eps_mask]['value']
        if len(node_val) > 0 and len(subopt_val) > 0:
            reduction_fracs.append(float(1.0 - float(node_val.iloc[0]) / dijkstra_exp))
            subopts.append(float(subopt_val.iloc[0]))
        else:
            reduction_fracs.append(0.0)
            subopts.append(0.0)
    if len(epsilons) < 3:
        raise ValueError('Not enough aggregate data points to compute inflection point')
    inflection_eps = _find_inflection_point(epsilons, reduction_fracs, subopts)
    deriv_reduc = np.gradient(reduction_fracs, epsilons)
    deriv_subopt = np.gradient(subopts, epsilons)
    fig, ax1 = plt.subplots(figsize=(8, 5))
    ax1.set_xlabel('Epsilon (WA* weight)')
    ax1.set_ylabel('d(Reduction fraction)/d(epsilon)', color='blue')
    ax1.plot(epsilons, deriv_reduc, 'b-o', label='Expansion reduction derivative')
    ax1.tick_params(axis='y', labelcolor='blue')
    ax1.grid(True, alpha=0.3)
    ax2 = ax1.twinx()
    ax2.set_ylabel('d(Suboptimality ratio)/d(epsilon)', color='orange')
    ax2.plot(epsilons, deriv_subopt, 'r-s', label='Suboptimality derivative')
    ax2.tick_params(axis='y', labelcolor='red')
    ax1.axvline(x=inflection_eps, color='green', linestyle='--', linewidth=1.5, label=f'Inflection epsilon*={inflection_eps:.2f}')
    lines1, labels1 = ax1.get_legend_handles_labels()
    lines2, labels2 = ax2.get_legend_handles_labels()
    ax1.legend(lines1 + lines2, labels1 + labels2, loc='best')
    ax1.set_title('Inflection Point: Derivatives vs Weight')
    fig.tight_layout()
    fig.savefig(output_path, dpi=300, bbox_inches='tight')
    plt.close(fig)

def _find_inflection_point(epsilons: list[float], reduction_fractions: list[float], suboptimalities: list[float]) -> float:
    """Computes the numerical derivative of reduction_fractions and suboptimalities with respect to epsilons (element-wise), then returns the smallest epsilon at which the suboptimality derivative exceeds the absolute value of the expansion-reduction derivative, indicating the inflection point epsilon*. All input lists must be the same length and sorted by epsilon. Raises ValueError if the lists are too short (fewer than three elements) or no inflection point can be identified."""
    if len(epsilons) < 3:
        raise ValueError(f'Lists too short for inflection detection: {len(epsilons)} elements (need >= 3)')
    if not len(epsilons) == len(reduction_fractions) == len(suboptimalities):
        raise ValueError('All input lists must have the same length')
    deriv_reduc = np.gradient(reduction_fractions, epsilons)
    deriv_subopt = np.gradient(suboptimalities, epsilons)
    for i in range(len(epsilons)):
        if deriv_subopt[i] > abs(deriv_reduc[i]):
            return float(epsilons[i])
    raise ValueError('No inflection point could be identified')
