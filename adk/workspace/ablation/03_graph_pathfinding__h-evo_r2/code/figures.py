"""Read results.csv from the workspace root and produce thesis figures in figures/."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

from parameters import LABELS

RESULTS_CSV_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'
METHOD_LABELS: dict = LABELS.get('METHOD_LABELS', {'dijkstra': 'Dijkstra (baseline)', 'weighted_astar': 'Weighted A*'})
METRIC_LABELS: dict = LABELS.get('METRIC_LABELS', {'expansion_count': 'Expansion Count', 'cost_ratio': 'Cost Ratio', 'optimal_found': 'Optimal Found (1=yes)', 'path_length': 'Path Length'})

_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_PALETTE: list = ["#4878D0", "#EE854A"]
_BAR_WIDTH: float = 0.35
_DPI: int = 150


def _parse_setting_col(df: pd.DataFrame, key: str) -> pd.Series:
    """Extract a single setting key value from the semicolon-delimited setting column."""
    def _get(row_setting: str) -> str:
        if pd.isna(row_setting) or row_setting == '':
            return ''
        for pair in row_setting.split(';'):
            k, _, v = pair.partition('=')
            if k.strip() == key:
                return v.strip()
        return ''
    return df['setting'].apply(_get)


def generate_figures() -> None:
    """Read results.csv and write thesis figures into figures/ directory."""
    csv_path = Path(RESULTS_CSV_PATH)
    if not csv_path.exists():
        raise FileNotFoundError(
            f"Results file '{RESULTS_CSV_PATH}' not found in the workspace root. "
            "Run the experiment first to produce results."
        )

    df = pd.read_csv(csv_path)
    if df.empty:
        raise FileNotFoundError(
            f"Results file '{RESULTS_CSV_PATH}' is empty. "
            "Run the experiment to produce results."
        )

    # Separate aggregate rows (empty setting) from per-setting rows
    agg_mask = df['setting'].isna() | (df['setting'].astype(str) == '')
    agg = df[agg_mask].copy()
    detail = df[~agg_mask].copy()

    # Parse setting columns on detail rows
    for col in ('weight', 'density', 'size', 'seed'):
        detail[col] = _parse_setting_col(detail, col)
    # Convert numeric settings
    for col in ('weight', 'density', 'size'):
        if col in detail.columns:
            detail[col] = pd.to_numeric(detail[col], errors='coerce')

    # Ensure output directory
    fig_dir = Path(FIGURES_DIR)
    fig_dir.mkdir(parents=True, exist_ok=True)

    # Apply seaborn styling
    sns.set_theme(style='whitegrid')
    sns.set_palette(_PALETTE)

    # --- Helper to filter by method and metric ---
    def _filter(data: pd.DataFrame, method: str, metric: str) -> pd.DataFrame:
        return data[(data['method'] == method) & (data['metric'] == metric)]

    methods_present = sorted(df['method'].unique())

    # ====== FIGURE 1: expansion_count_by_weight.png ======
    exp_agg = _filter(agg, 'expansion_count', 'expansion_count') if 'expansion_count' in agg['metric'].values else pd.DataFrame()
    exp_detail = _filter(detail, 'expansion_count', 'expansion_count') if 'expansion_count' in detail['metric'].values else pd.DataFrame()

    if not exp_detail.empty and 'weight' in exp_detail.columns and not exp_detail['weight'].dropna().empty:
        densities = sorted(exp_detail['density'].dropna().unique())
        weights = sorted(exp_detail['weight'].dropna().unique())
        n_dens = len(densities)

        fig, axes = plt.subplots(1, max(n_dens, 1), figsize=(_FIG_WIDTH * max(n_dens, 1), _FIG_HEIGHT),
                                 sharey=True, squeeze=False)
        axes_flat = axes.flatten()

        for i, dens in enumerate(densities):
            ax = axes_flat[i]
            x = np.arange(len(weights))
            for j, meth in enumerate(methods_present):
                meth_data = exp_detail[(exp_detail['density'] == dens) & (exp_detail['method'] == meth)]
                means = []
                stds = []
                for w in weights:
                    sub = meth_data[meth_data['weight'] == w]
                    means.append(sub['value'].mean() if not sub.empty else 0)
                    stds.append(sub['std_dev'].mean() if not sub.empty and 'std_dev' in sub.columns else 0)
                offset = (j - len(methods_present) / 2 + 0.5) * _BAR_WIDTH
                bars = ax.bar(x + offset, means, _BAR_WIDTH, label=METHOD_LABELS.get(meth, meth),
                              yerr=stds, capsize=3)
            ax.set_xticks(x)
            ax.set_xticklabels([str(w) for w in weights])
            ax.set_xlabel('Weight')
            ax.set_ylabel(METRIC_LABELS.get('expansion_count', 'expansion_count'))
            ax.set_title(f'Density = {dens}')
            ax.legend(fontsize=8)

        fig.suptitle('Expansion Count by Weight')
        fig.tight_layout()
        fig.savefig(fig_dir / 'expansion_count_by_weight.png', bbox_inches='tight', dpi=_DPI)
        plt.close(fig)

    # ====== FIGURE 2: expansion_count_by_size_density.png ======
    if not exp_detail.empty and 'size' in exp_detail.columns and not exp_detail['size'].dropna().empty:
        densities = sorted(exp_detail['density'].dropna().unique())
        sizes = sorted(exp_detail['size'].dropna().unique())
        n_dens = len(densities)

        fig, axes = plt.subplots(1, max(n_dens, 1), figsize=(_FIG_WIDTH * max(n_dens, 1), _FIG_HEIGHT),
                                 sharey=True, squeeze=False)
        axes_flat = axes.flatten()

        for i, dens in enumerate(densities):
            ax = axes_flat[i]
            x = np.arange(len(sizes))
            for j, meth in enumerate(methods_present):
                meth_data = exp_detail[(exp_detail['density'] == dens) & (exp_detail['method'] == meth)]
                means = []
                stds = []
                for s in sizes:
                    sub = meth_data[meth_data['size'] == s]
                    means.append(sub['value'].mean() if not sub.empty else 0)
                    stds.append(sub['std_dev'].mean() if not sub.empty and 'std_dev' in sub.columns else 0)
                offset = (j - len(methods_present) / 2 + 0.5) * _BAR_WIDTH
                ax.bar(x + offset, means, _BAR_WIDTH, label=METHOD_LABELS.get(meth, meth),
                       yerr=stds, capsize=3)
            ax.set_xticks(x)
            ax.set_xticklabels([str(int(s)) for s in sizes])
            ax.set_xlabel('Grid Size')
            ax.set_ylabel(METRIC_LABELS.get('expansion_count', 'expansion_count'))
            ax.set_title(f'Density = {dens}')
            ax.legend(fontsize=8)

        fig.suptitle('Expansion Count by Grid Size')
        fig.tight_layout()
        fig.savefig(fig_dir / 'expansion_count_by_size_density.png', bbox_inches='tight', dpi=_DPI)
        plt.close(fig)

    # ====== FIGURE 3: cost_ratio_by_weight.png ======
    cost_detail = _filter(detail, 'weighted_astar', 'cost_ratio') if 'cost_ratio' in detail['metric'].values else pd.DataFrame()
    if not cost_detail.empty and 'weight' in cost_detail.columns:
        densities = sorted(cost_detail['density'].dropna().unique())
        weights = sorted(cost_detail['weight'].dropna().unique())

        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for dens in densities:
            dens_data = cost_detail[cost_detail['density'] == dens]
            means = []
            stds = []
            for w in weights:
                sub = dens_data[dens_data['weight'] == w]
                means.append(sub['value'].mean() if not sub.empty else np.nan)
                stds.append(sub['std_dev'].mean() if not sub.empty and 'std_dev' in sub.columns else 0)
            means_arr = np.array(means, dtype=float)
            stds_arr = np.array(stds, dtype=float)
            label = f'Density = {dens}'
            ax.plot(weights, means_arr, marker='o', label=label)
            ax.fill_between(weights, means_arr - stds_arr, means_arr + stds_arr, alpha=0.15)

        # Dijkstra reference line at 1.0
        dijkstra_cost = _filter(agg, 'dijkstra', 'cost_ratio')
        if dijkstra_cost.empty:
            dijkstra_cost = _filter(detail, 'dijkstra', 'cost_ratio')
        ref_val = 1.0
        if not dijkstra_cost.empty:
            ref_val = dijkstra_cost['value'].mean()
        ax.axhline(y=ref_val, color='gray', linestyle='--', label=f'Dijkstra (baseline) = {ref_val:.2f}')

        ax.set_xlabel('Weight')
        ax.set_ylabel(METRIC_LABELS.get('cost_ratio', 'cost_ratio'))
        ax.legend()
        fig.tight_layout()
        fig.savefig(fig_dir / 'cost_ratio_by_weight.png', bbox_inches='tight', dpi=_DPI)
        plt.close(fig)

    # ====== FIGURE 4: optimal_found_ratio.png ======
    opt_detail = _filter(detail, 'weighted_astar', 'optimal_found') if 'optimal_found' in detail['metric'].values else pd.DataFrame()
    if not opt_detail.empty and 'weight' in opt_detail.columns:
        densities = sorted(opt_detail['density'].dropna().unique())
        weights = sorted(opt_detail['weight'].dropna().unique())

        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        x = np.arange(len(weights))
        n_dens = len(densities)
        bar_w = 0.8 / max(n_dens, 1)

        for i, dens in enumerate(densities):
            dens_data = opt_detail[opt_detail['density'] == dens]
            ratios = []
            for w in weights:
                sub = dens_data[dens_data['weight'] == w]
                ratios.append(sub['value'].mean() if not sub.empty else 0)
            offset = (i - n_dens / 2 + 0.5) * bar_w
            ax.bar(x + offset, ratios, bar_w, label=f'Density = {dens}')

        ax.set_xticks(x)
        ax.set_xticklabels([str(w) for w in weights])
        ax.set_xlabel('Weight')
        ax.set_ylabel('Fraction Optimal Found')
        ax.set_ylim(0, 1.05)
        ax.legend()
        fig.tight_layout()
        fig.savefig(fig_dir / 'optimal_found_ratio.png', bbox_inches='tight', dpi=_DPI)
        plt.close(fig)

    # ====== FIGURE 5: path_length_by_weight.png ======
    pl_detail = _filter(detail, 'weighted_astar', 'path_length') if 'path_length' in detail['metric'].values else pd.DataFrame()
    if not pl_detail.empty and 'weight' in pl_detail.columns:
        densities = sorted(pl_detail['density'].dropna().unique())
        weights = sorted(pl_detail['weight'].dropna().unique())

        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for dens in densities:
            dens_data = pl_detail[pl_detail['density'] == dens]
            means = []
            stds = []
            for w in weights:
                sub = dens_data[dens_data['weight'] == w]
                means.append(sub['value'].mean() if not sub.empty else np.nan)
                stds.append(sub['std_dev'].mean() if not sub.empty and 'std_dev' in sub.columns else 0)
            means_arr = np.array(means, dtype=float)
            stds_arr = np.array(stds, dtype=float)
            label = f'Density = {dens}'
            ax.plot(weights, means_arr, marker='o', label=label)
            ax.fill_between(weights, means_arr - stds_arr, means_arr + stds_arr, alpha=0.15)

        # Dijkstra path_length reference
        dijkstra_pl = _filter(agg, 'dijkstra', 'path_length')
        if dijkstra_pl.empty:
            dijkstra_pl = _filter(detail, 'dijkstra', 'path_length')
        ref_pl = 1.0
        if not dijkstra_pl.empty:
            ref_pl = dijkstra_pl['value'].mean()
        ax.axhline(y=ref_pl, color='gray', linestyle='--', label=f'Dijkstra (baseline) = {ref_pl:.2f}')

        ax.set_xlabel('Weight')
        ax.set_ylabel(METRIC_LABELS.get('path_length', 'path_length'))
        ax.legend()
        fig.tight_layout()
        fig.savefig(fig_dir / 'path_length_by_weight.png', bbox_inches='tight', dpi=_DPI)
        plt.close(fig)
