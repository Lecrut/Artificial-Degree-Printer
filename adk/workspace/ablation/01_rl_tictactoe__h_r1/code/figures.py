"""Reads results.csv and produces all thesis figures: learning curves per configuration, win-rate comparison bar charts, and initialization vs exploration heatmaps."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
RESULTS_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'
DPI: int = 150
_TOLERANCE = 1e-09

def _load_results() -> pd.DataFrame:
    """Reads results.csv or raises FileNotFoundError."""
    if not os.path.isfile(RESULTS_PATH):
        raise FileNotFoundError(f'Results file not found: {RESULTS_PATH}')
    df = pd.read_csv(RESULTS_PATH)
    if df.empty:
        raise FileNotFoundError(f'Results file is empty: {RESULTS_PATH}')
    return df

def _parse_setting(setting_str: str) -> dict[str, str]:
    """Parses a semicolon-delimited key=value string into a dictionary."""
    if pd.isna(setting_str) or str(setting_str).strip() == '':
        return {}
    parts: dict[str, str] = {}
    for pair in str(setting_str).split(';'):
        pair = pair.strip()
        if '=' in pair:
            key, val = pair.split('=', 1)
            parts[key.strip()] = val.strip()
    return parts

def _label(name: str) -> str:
    """Returns a human-readable label, importing LABELS from parameters if available."""
    try:
        from parameters import LABELS
    except ImportError:
        return name.replace('_', ' ')
    return LABELS.get(name, name.replace('_', ' '))

def _save_figure(fig: plt.Figure, filename: str) -> None:
    """Saves figure to FIGURES_DIR if it contains visible content, then closes it."""
    try:
        from parameters import DPI as _DPI
    except (ImportError, AttributeError):
        _DPI = DPI
    if not fig.get_axes():
        plt.close(fig)
        return
    has_content = any((ax.has_data() for ax in fig.get_axes()))
    if has_content:
        fig.savefig(os.path.join(FIGURES_DIR, filename), bbox_inches='tight', dpi=_DPI)
    plt.close(fig)

def _generate_learning_curves(df: pd.DataFrame) -> None:
    """Generates learning curve figures showing cumulative reward over training episodes."""
    lc = df[(df['metric'] == 'cumulative_reward') & df['setting'].notna() & (df['setting'] != '')].copy()
    if lc.empty:
        return
    lc['setting_parsed'] = lc['setting'].apply(_parse_setting)
    has_init = any(('init' in s for s in lc['setting_parsed']))
    has_sched = any(('schedule' in s for s in lc['setting_parsed']))
    has_episode = 'episode' in lc.columns and lc['episode'].notna().any()
    if has_episode:
        agg_cols = ['method', 'episode']
    elif has_init and has_sched:
        agg_cols = ['method', 'init', 'schedule']
    else:
        return
    lc['episode'] = lc['episode'].fillna(-1).astype(int)
    grouped = lc.groupby(agg_cols)['value']
    mean_vals = grouped.mean().reset_index()
    std_vals = grouped.std().reset_index()
    std_vals['std_dev'] = std_vals['std_dev'].fillna(0.0)
    merged = mean_vals.merge(std_vals, on=agg_cols)
    if has_episode:
        fig, ax = plt.subplots()
        for method_val in merged['method'].unique():
            mdata = merged[merged['method'] == method_val].sort_values('episode')
            if mdata.empty:
                continue
            ax.plot(mdata['episode'], mdata['value'], label=_label(str(method_val)))
            ax.fill_between(mdata['episode'], mdata['value'] - mdata['std_dev'], mdata['value'] + mdata['std_dev'], alpha=0.2)
        ax.set_xlabel(_label('episode'))
        ax.set_ylabel(_label('cumulative_reward'))
        ax.legend()
        _save_figure(fig, 'learning_curve.png')
    elif has_init and has_sched:
        lc['_rank'] = lc.groupby(['method', 'init', 'schedule'])['episode'].rank(method='first')
        grouped_ranked = lc.groupby(['init', 'schedule', 'method', '_rank'])['value'].mean().reset_index()
        for init_val in merged['init'].unique():
            idata = merged[merged['init'] == init_val]
            if idata.empty:
                continue
            fig, ax = plt.subplots()
            for sched_val in idata['schedule'].unique():
                gdata = grouped_ranked[(grouped_ranked['init'] == init_val) & (grouped_ranked['schedule'] == sched_val)]
                if gdata.empty:
                    continue
                for method_val in gdata['method'].unique():
                    mdata = gdata[gdata['method'] == method_val].sort_values('_rank')
                    if mdata.empty:
                        continue
                    ax.plot(mdata['_rank'], mdata['value'], label=_label(f'{sched_val}_{method_val}'), marker='o')
            ax.set_xlabel(_label('episode'))
            ax.set_ylabel(_label('cumulative_reward'))
            ax.set_title(_label(f'init={init_val}'))
            ax.legend()
            _save_figure(fig, f'learning_curve_{init_val}.png')

def _generate_win_rate_comparison(df: pd.DataFrame) -> None:
    """Generates win-rate comparison bar charts with error bars comparing methods across settings."""
    wr = df[df['metric'] == 'win_rate'].copy()
    if wr.empty:
        return
    if wr['value'].abs().max() < _TOLERANCE:
        return
    if wr['setting'].notna().any() and (wr['setting'] != '').any():
        has_settings = True
    else:
        has_settings = False
    if has_settings:
        wr['setting_clean'] = wr['setting'].fillna('').replace('', 'aggregate')
        settings = sorted(wr['setting_clean'].unique())
        n_settings = len(settings)
        methods = wr['method'].unique()
        n_methods = len(methods)
        fig, axes = plt.subplots(1, n_settings, figsize=(6 * n_settings, 5), sharey=True)
        if n_settings == 1:
            axes = [axes]
        for i, setting_val in enumerate(settings):
            ax = axes[i]
            setting_data = wr[wr['setting_clean'] == setting_val]
            ax_methods = setting_data['method'].unique()
            values = []
            std_devs = []
            tick_labels = []
            for m in ax_methods:
                mdata = setting_data[setting_data['method'] == m]
                values.append(mdata['value'].mean())
                std_devs.append(mdata['std_dev'].fillna(0.0).mean())
                tick_labels.append(_label(str(m)))
            x = np.arange(len(values))
            ax.bar(x, values, yerr=std_devs, capsize=5, tick_label=tick_labels)
            ax.set_title(_label(setting_val))
            ax.set_xlabel(_label('method'))
        axes[0].set_ylabel(_label('win_rate'))
        fig.tight_layout()
        _save_figure(fig, 'win_rate_comparison.png')
    else:
        grouped = wr.groupby('method')
        means = grouped['value'].mean()
        stds = grouped['std_dev'].fillna(0.0).mean()
        methods = means.index.tolist()
        values = means.values.astype(float)
        std_devs = stds.values.astype(float)
        fig, ax = plt.subplots()
        x = np.arange(len(methods))
        ax.bar(x, values, yerr=std_devs, capsize=5, tick_label=[_label(str(m)) for m in methods])
        ax.set_ylabel(_label('win_rate'))
        ax.set_xlabel(_label('method'))
        _save_figure(fig, 'win_rate_comparison.png')

def _generate_heatmap(df: pd.DataFrame) -> None:
    """Generates a heatmap of win_rate as a function of initialization and exploration schedule."""
    hr = df[(df['metric'] == 'win_rate') & df['setting'].notna() & (df['setting'] != '')].copy()
    if hr.empty:
        return
    hr['setting_parsed'] = hr['setting'].apply(_parse_setting)
    has_init = any(('init' in s for s in hr['setting_parsed']))
    has_sched = any(('schedule' in s for s in hr['setting_parsed']))
    if not (has_init and has_sched):
        return
    hr['init'] = hr['setting_parsed'].apply(lambda s: s.get('init', 'unknown'))
    hr['schedule'] = hr['setting_parsed'].apply(lambda s: s.get('schedule', 'unknown'))
    pivot = hr.groupby(['init', 'schedule'])['value'].mean().reset_index()
    pivot_table = pivot.pivot(index='init', columns='schedule', values='value')
    if pivot_table.empty:
        return
    if pivot_table.isna().all().all():
        return
    named_table = pivot_table.rename(index=lambda x: _label(str(x)), columns=lambda x: _label(str(x)))
    fig, ax = plt.subplots()
    sns.heatmap(named_table, annot=True, fmt='.3f', cmap='YlOrRd', ax=ax)
    ax.set_xlabel(_label('schedule'))
    ax.set_ylabel(_label('init'))
    _save_figure(fig, 'heatmap_init_exploration.png')

def generate_figures() -> None:
    """Reads results.csv, creates figures/ directory, and writes all thesis figures into it."""
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = _load_results()
    if 'setting' not in df.columns:
        df['setting'] = ''
    if 'std_dev' not in df.columns:
        df['std_dev'] = np.nan
    if 'n_runs' not in df.columns:
        df['n_runs'] = np.nan
    if 'episode' not in df.columns:
        df['episode'] = np.nan
    _generate_learning_curves(df)
    _generate_win_rate_comparison(df)
    _generate_heatmap(df)
