"""Read results.csv from the workspace root and produce four matplotlib bar charts (median latency per phase, call counts per phase, total wall-clock time per phase, tier comparison) into the figures/ directory."""
import os
os.environ.setdefault('MPLBACKEND', 'Agg')
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from typing import Optional
RESULTS_CSV: str = 'results.csv'
FIGURES_DIR: str = 'figures'
LABELS: dict = {'median_latency_ms': 'Mediana opóźnienia [ms]', 'p90_latency_ms': 'Percentyl 90. opóźnienia [ms]', 'call_count': 'Liczba wywołań LLM', 'total_wall_time_s': 'Łączny czas ściany [s]', 'verification_repair_phase': 'Weryfikacja i naprawa', 'planning_building_phase': 'Planowanie i budowanie', 'planning': 'Planowanie', 'building': 'Budowanie', 'verification': 'Weryfikacja', 'repair': 'Naprawa', 'evolution': 'Ewolucja', 'LRM': 'Tier LRM (duży model)', 'SML': 'Tier SML (mały model)'}
_FIG_WIDTH: float = 10.0
_FIG_HEIGHT: float = 6.0
_DPI: int = 150
_PHASE_ORDER: list = ['planning', 'building', 'verification', 'repair', 'evolution']
_TIER_ORDER: list = ['LRM', 'SML']
_HYPOTHESIS_METHOD: str = 'verification_repair_phase'
_BASELINE_METHOD: str = 'planning_building_phase'

def _label(name: str) -> str:
    """Resolve a display label from LABELS, falling back to human-readable form."""
    return LABELS.get(name, name.replace('_', ' '))

def _save(fig: plt.Figure, filename: str, fig_dir: Path) -> None:
    """Save a figure as PNG with tight bounding box and close it."""
    fig.savefig(fig_dir / filename, dpi=_DPI, bbox_inches='tight')
    plt.close(fig)

def draw_figures() -> None:
    """Read results.csv and produce four PNG figures saved into the figures/ directory."""
    csv_path = Path(RESULTS_CSV)
    if not csv_path.exists():
        raise FileNotFoundError(f'Results file not found: {RESULTS_CSV}')
    df = pd.read_csv(csv_path)
    if df.empty:
        raise ValueError('results.csv is empty — no data to plot.')
    _EXPECTED_METRICS: frozenset = frozenset(['median_latency_ms', 'p90_latency_ms', 'call_count', 'total_wall_time_s'])
    if not _EXPECTED_METRICS.intersection(df['metric'].unique()):
        raise ValueError('results.csv contains none of the expected metric values.')
    fig_dir = Path(FIGURES_DIR)
    fig_dir.mkdir(parents=True, exist_ok=True)
    _draw_metric_bar_chart(df, 'median_latency_ms', 'median_latency_per_phase.png', fig_dir, True)
    _draw_metric_bar_chart(df, 'call_count', 'call_counts_per_phase.png', fig_dir, False)
    _draw_metric_bar_chart(df, 'total_wall_time_s', 'total_wall_time_per_phase.png', fig_dir, False)
    _draw_tier_comparison(df, fig_dir)

def _draw_metric_bar_chart(df: pd.DataFrame, metric: str, filename: str, fig_dir: Path, highlight_hypothesis: bool=False) -> None:
    """Draw a vertical bar chart of a single metric grouped by phase."""
    sub = df[df['metric'] == metric]
    if sub.empty:
        return
    present_phases = [p for p in _PHASE_ORDER if p in sub['method'].values]
    if not present_phases:
        return
    values = [sub.loc[sub['method'] == p, 'value'].median() for p in present_phases]
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    colors = ['#4C72B0' if p not in (_HYPOTHESIS_METHOD, _BASELINE_METHOD) else '#DD8452' for p in present_phases]
    if highlight_hypothesis:
        has_hyp = any((m in sub['method'].values for m in (_HYPOTHESIS_METHOD, _BASELINE_METHOD)))
        if not has_hyp:
            colors = ['#4C72B0'] * len(present_phases)
    ax.bar([_label(p) for p in present_phases], values, color=colors)
    ax.set_ylabel(_label(metric))
    ax.set_xlabel('Faza')
    ax.set_title(_label(metric))
    _save(fig, filename, fig_dir)

def _draw_tier_comparison(df: pd.DataFrame, fig_dir: Path) -> None:
    """Draw a bar chart comparing median latency between LRM and SML tiers."""
    sub = df[df['metric'] == 'median_latency_ms'].copy()
    if sub.empty or 'setting' not in sub.columns:
        return
    sub['setting'] = sub['setting'].fillna('')
    tier_map: dict = {}
    for tier in _TIER_ORDER:
        mask = sub['setting'].str.contains(tier, case=True, na=False)
        tier_map[tier] = mask
    present_tiers = [t for t in _TIER_ORDER if tier_map[t].any()]
    if not present_tiers:
        return
    tier_values = [sub.loc[tier_map[t], 'value'].median() for t in present_tiers]
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    ax.bar([_label(t) for t in present_tiers], tier_values, color=['#DD8452', '#55A868'][:len(present_tiers)])
    ax.set_ylabel(_label('median_latency_ms'))
    ax.set_xlabel('Tier')
    ax.set_title(_label('median_latency_ms'))
    _save(fig, 'tier_comparison.png', fig_dir)
