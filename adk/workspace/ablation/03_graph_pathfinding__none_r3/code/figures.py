"""Read results.csv after the experiment and produce publication-ready figures into figures/ with error bars across repetitions."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from parameters import DENSITY_LEVELS, WEIGHT_LEVELS, LABELS, RESULTS_FILENAME, FIGURES_DIR


def create_figures() -> None:
    """Read results.csv (the tidy CSV written by experiment_runner.py with columns method, metric, value, std_dev, n_runs, setting) and produce exactly four publication-ready figures into FIGURES_DIR ('figures'), creating the directory if it does not exist. The four figures are: (1) nodes_expanded.png — a grouped bar chart of mean nodes_expanded by obstacle density for each weight level (weighted_astar method only, grouped by weight), with error bars representing one standard deviation across repetitions; (2) cost_ratio.png — a grouped bar chart of mean cost_ratio (C/C*) by weight level for each obstacle density (weighted_astar method only), with error bars; (3) pareto.png — a scatter plot of mean nodes_expanded (y-axis) vs. mean cost_ratio (y-axis or x-axis per density) for weighted_astar, coloured and grouped by weight level, showing the Pareto trade-off between node expansions and sub-optimality; (4) success_rate.png — a grouped bar chart of success_rate by density for each weight level, with error bars. Each figure uses the human-readable label from LABELS for axes and legends (e.g. LABELS['nodes_expanded'] for the y-axis of figure 1, LABELS['cost_ratio'] for figure 2, LABELS['success_rate'] for figure 4). Methods in legends use LABELS values ('Dijkstra', 'WA*'). Setting keys parsed from the 'setting' column include 'density' and 'weight' (semicolon-separated key=value pairs). For figure 1 the x-axis is density, bars are grouped by weight. For figure 2 the x-axis is weight, bars are grouped by density. For figure 3 each point is one (density, weight) combination for weighted_astar; x-axis is cost_ratio, y-axis is nodes_expanded, colour or marker encodes weight. For figure 4 the x-axis is density, bars are grouped by weight. Figures are saved as PNG at 300 dpi inside FIGURES_DIR. If results.csv does not exist, raises FileNotFoundError. If results.csv is empty (no data rows), raises ValueError with a descriptive message. The function takes no arguments; it is the harness-callable plots entrypoint."""
    if not os.path.isfile(RESULTS_FILENAME):
        raise FileNotFoundError(f"Results file not found: {RESULTS_FILENAME}")

    df = pd.read_csv(RESULTS_FILENAME)
    if df.empty:
        raise ValueError(f"Results file {RESULTS_FILENAME} contains no data rows")

    def parse_setting(s: str) -> dict[str, str]:
        if pd.isna(s) or s == '':
            return {}
        return dict(part.split('=', 1) for part in s.split(';'))

    df[['density', 'weight']] = df['setting'].apply(
        lambda s: pd.Series(parse_setting(s))
    ).reindex(columns=['density', 'weight'])

    os.makedirs(FIGURES_DIR, exist_ok=True)

    wa = df[df['method'] == 'weighted_astar'].copy()
    wa['density'] = pd.to_numeric(wa['density'])
    wa['weight'] = pd.to_numeric(wa['weight'])

    _fig_nodes_expanded(wa)
    _fig_cost_ratio(wa)
    _fig_pareto(wa)
    _fig_success_rate(wa)


def _fig_nodes_expanded(wa: pd.DataFrame) -> None:
    data = wa[wa['metric'] == 'nodes_expanded']
    if data.empty:
        return
    densities = sorted(data['density'].unique())
    weights = sorted(data['weight'].unique())
    n_d, n_w = len(densities), len(weights)
    width = 0.8 / n_w
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, w in enumerate(weights):
        means, stds = [], []
        for d in densities:
            rows = data[(data['density'] == d) & (data['weight'] == w)]
            means.append(rows['value'].mean() if not rows.empty else 0)
            stds.append(rows['std_dev'].mean() if not rows.empty else 0)
        x = np.arange(n_d) + i * width - 0.4 + width / 2
        ax.bar(x, means, width, yerr=stds, label=LABELS.get('weight', f'W={w}'), capsize=3)
    ax.set_xticks(np.arange(n_d))
    ax.set_xticklabels([LABELS.get('density', str(d)) for d in densities])
    ax.set_xlabel(LABELS.get('density', 'Obstacle density'))
    ax.set_ylabel(LABELS.get('nodes_expanded', 'Nodes expanded'))
    ax.legend()
    path = os.path.join(FIGURES_DIR, 'nodes_expanded.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close(fig)


def _fig_cost_ratio(wa: pd.DataFrame) -> None:
    data = wa[wa['metric'] == 'cost_ratio']
    if data.empty:
        return
    densities = sorted(data['density'].unique())
    weights = sorted(data['weight'].unique())
    n_w, n_d = len(weights), len(densities)
    width = 0.8 / n_d
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, d in enumerate(densities):
        means, stds = [], []
        for w in weights:
            rows = data[(data['density'] == d) & (data['weight'] == w)]
            means.append(rows['value'].mean() if not rows.empty else 0)
            stds.append(rows['std_dev'].mean() if not rows.empty else 0)
        x = np.arange(n_w) + i * width - 0.4 + width / 2
        ax.bar(x, means, width, yerr=stds, label=LABELS.get('density', f'{d}'), capsize=3)
    ax.set_xticks(np.arange(n_w))
    ax.set_xticklabels([LABELS.get('weight', str(w)) for w in weights])
    ax.set_xlabel(LABELS.get('weight', 'Weight'))
    ax.set_ylabel(LABELS.get('cost_ratio', 'Cost ratio C/C*'))
    ax.legend()
    path = os.path.join(FIGURES_DIR, 'cost_ratio.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close(fig)


def _fig_pareto(wa: pd.DataFrame) -> None:
    ne = wa[wa['metric'] == 'nodes_expanded'].groupby(
        ['density', 'weight'], as_index=False
    ).agg({'value': 'mean'}).rename(columns={'value': 'nodes_expanded'})
    cr = wa[wa['metric'] == 'cost_ratio'].groupby(
        ['density', 'weight'], as_index=False
    ).agg({'value': 'mean'}).rename(columns={'value': 'cost_ratio'})
    data = ne.merge(cr, on=['density', 'weight'])
    if data.empty:
        return
    weights = sorted(data['weight'].unique())
    markers = ['o', 's', '^', 'D', 'v', 'P', 'X', '*']
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, w in enumerate(weights):
        sub = data[data['weight'] == w]
        ax.scatter(sub['cost_ratio'], sub['nodes_expanded'],
                   label=LABELS.get('weight', f'W={w}'), marker=markers[i % len(markers)], s=60)
    ax.set_xlabel(LABELS.get('cost_ratio', 'Cost ratio C/C*'))
    ax.set_ylabel(LABELS.get('nodes_expanded', 'Nodes expanded'))
    ax.legend()
    path = os.path.join(FIGURES_DIR, 'pareto.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close(fig)


def _fig_success_rate(wa: pd.DataFrame) -> None:
    data = wa[wa['metric'] == 'success_rate']
    if data.empty:
        return
    densities = sorted(data['density'].unique())
    weights = sorted(data['weight'].unique())
    n_d, n_w = len(densities), len(weights)
    width = 0.8 / n_w
    fig, ax = plt.subplots(figsize=(8, 5))
    for i, w in enumerate(weights):
        means, stds = [], []
        for d in densities:
            rows = data[(data['density'] == d) & (data['weight'] == w)]
            means.append(rows['value'].mean() if not rows.empty else 0)
            stds.append(rows['std_dev'].mean() if not rows.empty else 0)
        x = np.arange(n_d) + i * width - 0.4 + width / 2
        ax.bar(x, means, width, yerr=stds, label=LABELS.get('weight', f'W={w}'), capsize=3)
    ax.set_xticks(np.arange(n_d))
    ax.set_xticklabels([LABELS.get('density', str(d)) for d in densities])
    ax.set_xlabel(LABELS.get('density', 'Obstacle density'))
    ax.set_ylabel(LABELS.get('success_rate', 'Success rate'))
    ax.legend()
    path = os.path.join(FIGURES_DIR, 'success_rate.png')
    fig.savefig(path, dpi=300, bbox_inches='tight')
    plt.close(fig)
