"""Compute research metrics (median latency, p90 latency, call count, total wall time) per pipeline phase and per model tier from loaded LLM interaction data."""
import numpy as np
import pandas as pd
from parameters import PERCENTILE_LEVELS, MIN_CALLS_PER_PHASE, TIER_NAMES
from load_logs import load_all_interactions

def compute_all_metrics(interactions: dict) -> list[dict[str, object]]:
    """Compute every research metric from the dict returned by load_all_interactions().

    Returns a list of dicts with keys method, metric, value, std_dev, n_runs, setting.
    Order: phases (alpha), tiers (TIER_NAMES order), then hypothesis phase-groups.
    """
    df = interactions['data']
    if df.empty:
        return []
    p90_candidates = [v for v in PERCENTILE_LEVELS if v == 90.0]
    if not p90_candidates:
        raise ValueError(f'p90 percentile level not found in PERCENTILE_LEVELS: {PERCENTILE_LEVELS}')
    p90_level = p90_candidates[0]
    rows: list[dict[str, object]] = []

    def _emit(group_df: pd.DataFrame, method: str, setting: str, force_zero_std: bool) -> None:
        elapsed = group_df['elapsed_ms'].values
        n = len(elapsed)
        med = float(np.median(elapsed))
        p90 = float(np.percentile(elapsed, p90_level))
        total_s = float(elapsed.sum()) / 1000.0
        std = float(np.std(elapsed, ddof=1)) if n >= 2 else 0.0
        if force_zero_std:
            std = 0.0
        for metric, value in [('median_latency_ms', med), ('p90_latency_ms', p90), ('call_count', float(n)), ('total_wall_time_s', total_s)]:
            rows.append({'method': method, 'metric': metric, 'value': value, 'std_dev': std, 'n_runs': n, 'setting': setting})
    known = df[df['phase'] != 'unknown']
    for phase in sorted(known['phase'].unique()):
        subset = known[known['phase'] == phase]
        if len(subset) >= MIN_CALLS_PER_PHASE:
            _emit(subset, phase, phase, False)
    for tier in TIER_NAMES:
        subset = df[df['model_tier'] == tier]
        if len(subset) >= MIN_CALLS_PER_PHASE:
            _emit(subset, tier, tier, False)
    vr_sub = known[known['phase'].isin(['verification', 'repair'])]
    if len(vr_sub) >= MIN_CALLS_PER_PHASE:
        _emit(vr_sub, 'verification_repair_phase', '', True)
    pb_sub = known[known['phase'].isin(['planning', 'building'])]
    if len(pb_sub) >= MIN_CALLS_PER_PHASE:
        _emit(pb_sub, 'planning_building_phase', '', True)
    return rows
