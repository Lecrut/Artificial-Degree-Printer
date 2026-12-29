"""Generowanie wykresów badawczych na podstawie results.csv: krzywe uczenia, porównania parametrów, heatmapy i histogramy, zapisywanych do katalogu figures/."""
from parameters import LABELS, ALPHA_LEVELS, GAMMA_LEVELS, EPSILON_STRATEGIES, ROLLING_WINDOW, LEARNING_THRESHOLD
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import seaborn as sns
import numpy as np
_FIG_WIDTH: int = 10
_FIG_HEIGHT: int = 6
_DPI: int = 150
_FIGURES_DIR: str = 'figures'
_RESULTS_FILE: str = 'results.csv'

def _label(key: str) -> str:
    """Return a human-readable label from LABELS, falling back to key with underscores replaced."""
    return LABELS.get(key, key.replace('_', ' '))

def _parse_setting(setting_str: str) -> dict[str, str]:
    """Parse a setting string like 'key1=val1;key2=val2' into a dictionary."""
    if not isinstance(setting_str, str) or not setting_str.strip():
        return {}
    result: dict[str, str] = {}
    for pair in setting_str.split(';'):
        if '=' in pair:
            k, v = pair.split('=', 1)
            result[k.strip()] = v.strip()
    return result

def _load_results() -> pd.DataFrame | None:
    """Load results.csv and return a DataFrame, or None if file does not exist."""
    if not os.path.exists(_RESULTS_FILE):
        return None
    df = pd.read_csv(_RESULTS_FILE)
    if 'setting' not in df.columns:
        df['setting'] = ''
    return df

def _save_figure(fig: plt.Figure, path: str) -> None:
    """Save figure with consistent settings and close it."""
    fig.savefig(path, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def generate_figures() -> None:
    """Czyta results.csv z katalogu roboczego i generuje wykresy badawcze zapisywane do katalogu figures/ (tworzony jeśli nie istnieje). Metoda: 'q_learning', baseline: 'random_agent'.

    Generowane wykresy:
    1. learning_curves_{param}.png – krzywe uczenia (średnia win_rate w oknie uśredniającym ROLLING_WINDOW vs numer epizodu treningowego) dla każdego poziomu parametru (osobny wykres dla α, γ, ε-strategy). Dane: wiersze z metric='win_rate' z kolumną setting deszyfrowaną na klucz parametru; linia przerywana na progu LEARNING_THRESHOLD.
    2. comparison_{param}.png – wykresy słupkowe średniej win_rate i learning_speed z odchyleniem standardowym (std_dev) dla każdego poziomu danego parametru; wartości grupowane po LEVELS z parameters.py.
    3. heatmap_alpha_gamma.png – heatmapa średniej win_rate (α × γ) uśrednionej po epsilon_strategy i powtórzeniach.
    4. histogram_learning_speed.png – histogram learning_speed rozdzielony kolorami po parametrze (jeden panel na parametr), z pionową linią mediany.

    results.csv ma kolumny: method, metric, value, std_dev (opcjonalnie), n_runs (opcjonalnie), setting. Kolumna setting ma format klucz=wartość;klucz=wartość (pusta dla agregatu). Etykiety osi i tytuły wykresów pochodzą z LABELS (klucze: 'win_rate', 'learning_speed', 'alpha', 'gamma', 'epsilon_strategy', 'q_learning').

    Funkcja nie przyjmuje argumentów. Jeśli results.csv nie istnieje lub nie zawiera odpowiednich wierszy, generuje co najmniej pusty wykres z komunikatem. Wszystkie figury zapisywane jako PNG z rozdzielczością _DPI i rozmiarem (_FIG_WIDTH, _FIG_HEIGHT) cala. Funkcja jest deterministyczna – dwa uruchomienia z tym samym results.csv dają identyczne pliki."""
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    df = _load_results()
    if df is None or df.empty:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        ax.text(0.5, 0.5, _label('win_rate') + ' – brak danych', ha='center', va='center', fontsize=14)
        _save_figure(fig, os.path.join(_FIGURES_DIR, 'learning_curves_placeholder.png'))
        return
    settings_parsed = df['setting'].apply(_parse_setting)
    for key in ('alpha', 'gamma', 'epsilon_strategy'):
        df[key] = settings_parsed.apply(lambda d, k=key: d.get(k, ''))
    _generate_learning_curves(df)
    _generate_comparison_plots(df)
    _generate_heatmap(df)
    _generate_histograms(df)

def _generate_learning_curves(df: pd.DataFrame) -> None:
    """Generate learning curve plots for each parameter level."""
    _wr_label = _label('win_rate')
    _wr_filter = _wr_label if _wr_label in df['metric'].values else 'win_rate'
    wr_df = df[df['metric'] == _wr_filter]
    if wr_df.empty:
        return
    has_episode = wr_df['setting'].apply(lambda s: 'episode' in _parse_setting(s)).any()
    params_to_plot = [('alpha', ALPHA_LEVELS, _label('alpha')), ('gamma', GAMMA_LEVELS, _label('gamma')), ('epsilon_strategy', EPSILON_STRATEGIES, _label('epsilon_strategy'))]
    for param_key, levels, param_label in params_to_plot:
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        has_data = False
        if has_episode:
            ep_df = wr_df.copy()
            ep_df['episode'] = ep_df['setting'].apply(lambda s: int(_parse_setting(s).get('episode', 0)))
            for level in levels:
                level_str = str(level)
                subset = ep_df[ep_df[param_key] == level_str]
                if subset.empty:
                    continue
                grouped = subset.groupby('episode')['value'].mean().reset_index()
                if len(grouped) >= ROLLING_WINDOW:
                    grouped['rolling'] = grouped['value'].rolling(window=ROLLING_WINDOW, min_periods=1).mean()
                    ax.plot(grouped['episode'], grouped['rolling'], label=level_str)
                else:
                    ax.plot(grouped['episode'], grouped['value'], label=level_str)
                has_data = True
            if has_data:
                ax.axhline(y=LEARNING_THRESHOLD, color='red', linestyle='--', linewidth=1, label=_label('win_rate') + ' threshold')
                ax.set_xlabel('Episode')
                ax.set_ylabel(_label('win_rate'))
                ax.legend()
                _save_figure(fig, os.path.join(_FIGURES_DIR, f'learning_curves_{param_key}.png'))
                continue
        agg_df = wr_df[wr_df['setting'] == '']
        for level in levels:
            level_str = str(level)
            subset = wr_df[wr_df[param_key] == level_str]
            if subset.empty:
                continue
            mean_val = subset['value'].mean()
            std_val = subset['std_dev'].mean() if 'std_dev' in subset.columns else 0
            n_runs = int(subset['n_runs'].sum()) if 'n_runs' in subset.columns else len(subset)
            ax.bar(level_str, mean_val, yerr=std_val, label=level_str, capsize=3)
            has_data = True
        if has_data:
            ax.axhline(y=LEARNING_THRESHOLD, color='red', linestyle='--', linewidth=1)
            ax.set_xlabel(param_label)
            ax.set_ylabel(_label('win_rate'))
            _save_figure(fig, os.path.join(_FIGURES_DIR, f'learning_curves_{param_key}.png'))

def _generate_comparison_plots(df: pd.DataFrame) -> None:
    """Generate bar comparison plots for win_rate and learning_speed per parameter level."""
    metrics_to_plot = ['win_rate', 'learning_speed']
    params_to_plot = [('alpha', ALPHA_LEVELS, _label('alpha')), ('gamma', GAMMA_LEVELS, _label('gamma')), ('epsilon_strategy', EPSILON_STRATEGIES, _label('epsilon_strategy'))]
    for param_key, levels, param_label in params_to_plot:
        fig, axes = plt.subplots(1, len(metrics_to_plot), figsize=(_FIG_WIDTH * len(metrics_to_plot), _FIG_HEIGHT))
        if len(metrics_to_plot) == 1:
            axes = [axes]
        for ax, metric in zip(axes, metrics_to_plot):
            metric_df = df[df['metric'] == metric]
            if metric_df.empty:
                continue
            means: list[float] = []
            stds: list[float] = []
            tick_labels: list[str] = []
            for level in levels:
                level_str = str(level)
                subset = metric_df[metric_df[param_key] == level_str]
                if subset.empty:
                    means.append(0.0)
                    stds.append(0.0)
                else:
                    means.append(float(subset['value'].mean()))
                    if 'std_dev' in subset.columns:
                        stds.append(float(subset['std_dev'].mean()))
                    else:
                        stds.append(0.0)
                tick_labels.append(level_str)
            nonzero_indices = [i for i, m in enumerate(means) if m != 0.0]
            if nonzero_indices:
                means = [means[i] for i in nonzero_indices]
                stds = [stds[i] for i in nonzero_indices]
                tick_labels = [tick_labels[i] for i in nonzero_indices]
            if means:
                x_pos = np.arange(len(means))
                ax.bar(x_pos, means, yerr=stds, capsize=4)
                ax.set_xticks(x_pos)
                ax.set_xticklabels(tick_labels)
            ax.set_xlabel(param_label)
            ax.set_ylabel(_label(metric))
        plt.tight_layout()
        _save_figure(fig, os.path.join(_FIGURES_DIR, f'comparison_{param_key}.png'))

def _generate_heatmap(df: pd.DataFrame) -> None:
    """Generate heatmap of mean win_rate for alpha x gamma, averaged over epsilon_strategy."""
    wr_df = df[df['metric'] == 'win_rate']
    if wr_df.empty:
        return
    heatmap_rows = wr_df[(wr_df['alpha'] != '') & (wr_df['gamma'] != '')].copy()
    if heatmap_rows.empty:
        return
    heatmap_rows['alpha_val'] = pd.to_numeric(heatmap_rows['alpha'], errors='coerce')
    heatmap_rows['gamma_val'] = pd.to_numeric(heatmap_rows['gamma'], errors='coerce')
    heatmap_rows = heatmap_rows.dropna(subset=['alpha_val', 'gamma_val'])
    if heatmap_rows.empty:
        return
    pivot = heatmap_rows.pivot_table(values='value', index='alpha_val', columns='gamma_val', aggfunc='mean')
    if pivot.empty:
        return
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.heatmap(pivot, annot=True, fmt='.3f', cmap='YlOrRd', ax=ax)
    ax.set_xlabel(_label('gamma'))
    ax.set_ylabel(_label('alpha'))
    _save_figure(fig, os.path.join(_FIGURES_DIR, 'heatmap_alpha_gamma.png'))

def _generate_histograms(df: pd.DataFrame) -> None:
    """Generate histogram of learning_speed split by parameter (one panel per parameter)."""
    ls_df = df[df['metric'] == 'learning_speed']
    if ls_df.empty:
        return
    params_to_plot = [('alpha', ALPHA_LEVELS, _label('alpha')), ('gamma', GAMMA_LEVELS, _label('gamma')), ('epsilon_strategy', EPSILON_STRATEGIES, _label('epsilon_strategy'))]
    fig, axes = plt.subplots(1, len(params_to_plot), figsize=(_FIG_WIDTH * len(params_to_plot), _FIG_HEIGHT))
    for ax, (param_key, levels, param_label) in zip(axes, params_to_plot):
        has_data = False
        all_values: list[float] = []
        for level in levels:
            level_str = str(level)
            subset = ls_df[ls_df[param_key] == level_str]
            if subset.empty:
                continue
            values = subset['value'].tolist()
            nonzero = [v for v in values if v > 0]
            if not nonzero:
                continue
            ax.hist(nonzero, bins=10, alpha=0.6, label=level_str)
            all_values.extend(nonzero)
            has_data = True
        if has_data and all_values:
            median_val = float(np.median(all_values))
            ax.axvline(median_val, color='black', linestyle='--', linewidth=1.5, label=f'median={median_val:.1f}')
            ax.set_xlabel(_label('learning_speed'))
            ax.set_ylabel('Count')
            ax.legend()
    plt.tight_layout()
    _save_figure(fig, os.path.join(_FIGURES_DIR, 'histogram_learning_speed.png'))
