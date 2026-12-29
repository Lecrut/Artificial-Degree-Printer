"""Read results.csv from the workspace root and produce publication-quality figures into figures/ showing the trade-off between expansion ratio and cost ratio across weight levels and obstacle densities."""
import matplotlib
import matplotlib.pyplot as plt
import seaborn as sns
import pandas as pd
import os
from parameters import LABELS, DENSITY_LEVELS, WEIGHT_LEVELS
RESULTS_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'

def create_figures() -> None:
    """Read results.csv from RESULTS_PATH, create the FIGURES_DIR directory if it does not exist, and produce publication-quality PNG figures inside FIGURES_DIR. Expects results.csv to contain at least columns: method (str, e.g. 'weighted_astar' or 'dijkstra'), metric (str, one of 'expansion_ratio' or 'cost_ratio'), value (float), setting (str, semicolon-delimited key=value pairs with keys density and weight, empty string for aggregate rows), n_runs (int), and std_dev (float). Aggregated rows are identified by an empty setting string. For each non-empty setting row the function parses density (float) and weight (float) from the setting string. The function produces: (1) figures/expansion_ratio_by_weight_and_density.png — a grouped bar chart with weight levels on the x-axis, bar groups coloured by density level, and y-axis showing median expansion_ratio, using LABELS['expansion_ratio'] as the y-axis label; (2) figures/cost_ratio_by_weight_and_density.png — the same layout but for cost_ratio, using LABELS['cost_ratio'] as the y-axis label. All axis labels, legends, and titles use human-readable strings from the LABELS dictionary. The function returns None. If results.csv does not exist or contains no relevant rows the function raises FileNotFoundError or ValueError respectively."""
    import pandas as pd
    import os
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    if not os.path.exists(RESULTS_PATH):
        raise FileNotFoundError(f'Results file not found: {RESULTS_PATH}')
    df = pd.read_csv(RESULTS_PATH)
    df = df[df['method'] == 'weighted_astar'].copy()
    df = df[df['setting'].notna() & (df['setting'] != '')].copy()
    if df.empty:
        raise ValueError('No relevant rows found in results.csv')

    def parse_setting(setting: str, key: str) -> float:
        """Extract a key=value pair from semicolon-delimited setting string."""
        for pair in setting.split(';'):
            if '=' in pair:
                k, v = pair.split('=', 1)
                if k.strip() == key:
                    return float(v.strip())
        return float('nan')
    df['density'] = df['setting'].apply(lambda x: parse_setting(x, 'density'))
    df['weight'] = df['setting'].apply(lambda x: parse_setting(x, 'weight'))
    df = df.dropna(subset=['density', 'weight'])
    if df.empty:
        raise ValueError('No valid rows with density and weight settings found')
    os.makedirs(FIGURES_DIR, exist_ok=True)
    metrics = ['expansion_ratio', 'cost_ratio']
    for metric in metrics:
        metric_df = df[df['metric'] == metric].copy()
        if metric_df.empty:
            continue
        fig, ax = plt.subplots(figsize=(10, 6))
        weights = sorted(metric_df['weight'].unique())
        densities = sorted(metric_df['density'].unique())
        bar_width = 0.8 / len(densities)
        x_positions = range(len(weights))
        colors = plt.cm.viridis([i / len(densities) for i in range(len(densities))])
        for idx, density in enumerate(densities):
            density_data = metric_df[metric_df['density'] == density]
            means = []
            stds = []
            for weight in weights:
                weight_data = density_data[density_data['weight'] == weight]
                if not weight_data.empty:
                    means.append(weight_data['value'].median())
                    stds.append(weight_data['std_dev'].iloc[0])
                else:
                    means.append(0)
                    stds.append(0)
            x_pos = [x + idx * bar_width for x in x_positions]
            ax.bar(x_pos, means, bar_width, label=LABELS.get('density', 'Density') + f'={density}', color=colors[idx], yerr=stds, capsize=2, alpha=0.8)
        metric_label = LABELS.get(metric, metric.replace('_', ' ').title())
        ax.set_xlabel(LABELS.get('weight', 'Weight'), fontsize=12)
        ax.set_ylabel(metric_label, fontsize=12)
        ax.set_xticks(x_positions)
        ax.set_xticklabels([f"{LABELS.get('weight', 'W')}: {w}" for w in weights])
        ax.legend(title=LABELS.get('density', 'Density'), fontsize=10)
        ax.grid(axis='y', alpha=0.3, linestyle='--')
        ax.set_axisbelow(True)
        output_path = os.path.join(FIGURES_DIR, f'{metric}_by_weight_and_density.png')
        plt.tight_layout()
        plt.savefig(output_path, dpi=300, bbox_inches='tight')
        plt.close(fig)
