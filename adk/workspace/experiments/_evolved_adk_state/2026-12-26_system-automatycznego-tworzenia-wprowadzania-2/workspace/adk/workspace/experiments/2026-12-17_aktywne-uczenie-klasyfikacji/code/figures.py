"""Generate learning curve plots for accuracy metric across datasets and strategies from results.csv, saved to the figures directory."""
import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

_FIG_DIR: str = 'figures'
_RESULTS_CSV: str = 'results.csv'
_METRIC: str = 'accuracy'
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_DPI: int = 150
_LINE_WIDTH: float = 1.5


def plot() -> None:
    """Read results.csv, filter accuracy rows with budget in setting, and produce learning curve plots."""
    if not os.path.exists(_RESULTS_CSV):
        print(f"Results file '{_RESULTS_CSV}' not found; skipping plot generation.")
        return

    df = pd.read_csv(_RESULTS_CSV)

    if 'metric' not in df.columns:
        print("No 'metric' column in results.csv; skipping plot generation.")
        return

    acc_df = df[df['metric'] == _METRIC].copy()

    if acc_df.empty:
        print("No accuracy rows found in results.csv; skipping plot generation.")
        return

    if 'setting' not in acc_df.columns:
        print("No 'setting' column in results.csv; skipping plot generation.")
        return

    settings_df = acc_df[acc_df['setting'].notna() & (acc_df['setting'] != '')].copy()

    if settings_df.empty:
        print("No non-aggregate accuracy rows found; skipping plot generation.")
        return

    settings_df['budget'] = settings_df['setting'].apply(
        lambda s: _extract_key(s, 'budget')
    )
    settings_df['dataset'] = settings_df['setting'].apply(
        lambda s: _extract_key(s, 'dataset')
    )

    settings_df = settings_df.dropna(subset=['budget', 'dataset'])

    if settings_df.empty:
        print("No rows with 'budget' and 'dataset' keys in setting; skipping plot generation.")
        return

    settings_df['budget'] = settings_df['budget'].astype(int)

    os.makedirs(_FIG_DIR, exist_ok=True)

    datasets = settings_df['dataset'].unique()

    for dataset in datasets:
        ds_df = settings_df[settings_df['dataset'] == dataset]
        methods = ds_df['method'].unique()

        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))

        for method in methods:
            method_df = ds_df[ds_df['method'] == method]
            method_df = method_df.sort_values('budget')

            budgets = method_df['budget'].values
            values = method_df['value'].values

            ax.plot(budgets, values, marker='o', linewidth=_LINE_WIDTH, label=str(method))

            if 'std_dev' in method_df.columns:
                std_devs = method_df['std_dev'].fillna(0.0).values
                if np.any(std_devs > 0):
                    ax.fill_between(
                        budgets,
                        values - std_devs,
                        values + std_devs,
                        alpha=0.2,
                    )

        ax.set_xlabel('Number of Labeled Samples')
        ax.set_ylabel('Accuracy')
        ax.set_title(f'Learning Curve \u2013 {dataset}')
        ax.legend(title='Strategy')
        ax.grid(True, linestyle='--', alpha=0.6)

        fig.tight_layout()
        filepath = os.path.join(_FIG_DIR, f'{dataset}_accuracy_learning_curve.png')
        fig.savefig(filepath, dpi=_DPI)
        plt.close(fig)


def _extract_key(setting_str: str, key: str) -> str | None:
    """Extract a value for the given key from a semicolon-delimited key=value setting string."""
    if not isinstance(setting_str, str):
        return None
    for pair in setting_str.split(';'):
        if '=' in pair:
            k, _, v = pair.partition('=')
            if k.strip() == key:
                return v.strip()
    return None
