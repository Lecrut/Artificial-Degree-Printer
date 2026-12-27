"""Compute correlation between proxy-complexity measures and task-completion quality metrics across benchmarks, compare composite complexity scores against a threshold, and produce category-level breakdowns for the central empirical analysis."""
from typing import Any
import numpy as np
import pandas as pd
from scipy.stats import pearsonr, spearmanr
from adk_params import CORRELATION_ALPHA
from complexity_analyzer import compute_complexity_metrics, aggregate_by_category
from quality_analyzer import compute_quality_metrics
CORRELATION_METRIC: str = 'composite_complexity_score'
QUALITY_METRIC_NAME: str = 'task_completion_rate'
NO_CORRELATION: float = 0.0
MIN_PAIRED_FOR_CORRELATION: int = 3

def compute_correlation(complexity_data: list[dict[str, Any]], quality_data: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Compute the Pearson and Spearman correlation between composite_complexity_score and task_completion_rate across benchmarks that have both complexity and quality data. complexity_data is the list of dicts returned by compute_complexity_metrics for each benchmark; quality_data is the dict returned by compute_quality_metrics keyed by task_id. A benchmark contributes one data point only when its quality entry has has_results=True and a non-None completion rate is available. The completion rate is resolved in priority order: (1) the value of key 'task_completion_rate' directly on the quality entry dict (if present and not None), (2) the value of key QUALITY_METRIC_NAME inside the entry's 'quality_metrics' sub-dict, (3) the maximum non-None value among all metrics in the 'quality_metrics' sub-dict. If none yields a non-None float the benchmark is excluded. Returns a dict with keys: 'pearson_r' (float or None when fewer than MIN_PAIRED_FOR_CORRELATION paired observations), 'pearson_p' (float or None), 'spearman_r' (float or None when fewer than MIN_PAIRED_FOR_CORRELATION paired observations), 'spearman_p' (float or None), 'n_paired' (int, number of benchmarks with both metrics available), 'is_significant' (bool, True when either p-value is below CORRELATION_ALPHA and n_paired >= MIN_PAIRED_FOR_CORRELATION), 'sign' (str, one of 'negative', 'positive', 'none' — based on the Pearson r direction or 'none' when r is None). Returns the 'none'/zero defaults when insufficient data. Two calls with the same inputs return identical results."""
    complexity_scores: list[float] = []
    quality_values: list[float] = []
    for entry in complexity_data:
        task_id: str = entry['task_id']
        q_entry = quality_data.get(task_id)
        if q_entry is None or not q_entry.get('has_results', False):
            continue
        rate = q_entry.get(QUALITY_METRIC_NAME)
        if rate is None:
            q_metrics = q_entry.get('quality_metrics', {})
            rate = q_metrics.get(QUALITY_METRIC_NAME)
        if rate is None:
            q_metrics = q_entry.get('quality_metrics', {})
            available = [v for v in q_metrics.values() if v is not None]
            rate = max(available) if available else None
        if rate is None:
            continue
        score = entry.get(CORRELATION_METRIC)
        if score is None:
            continue
        complexity_scores.append(float(score))
        quality_values.append(float(rate))
    n_paired: int = len(complexity_scores)
    if n_paired < MIN_PAIRED_FOR_CORRELATION:
        return {'pearson_r': None, 'pearson_p': None, 'spearman_r': None, 'spearman_p': None, 'n_paired': n_paired, 'is_significant': False, 'sign': 'none'}
    x_arr = np.array(complexity_scores)
    y_arr = np.array(quality_values)
    pearson_r, pearson_p = pearsonr(x_arr, y_arr)
    spearman_r, spearman_p = spearmanr(x_arr, y_arr)
    pearson_r_val: float = float(pearson_r)
    is_significant: bool = float(pearson_p) < CORRELATION_ALPHA or float(spearman_p) < CORRELATION_ALPHA
    if pearson_r_val > 0.0:
        sign: str = 'positive'
    elif pearson_r_val < 0.0:
        sign = 'negative'
    else:
        sign = 'none'
    return {'pearson_r': pearson_r_val, 'pearson_p': float(pearson_p), 'spearman_r': float(spearman_r), 'spearman_p': float(spearman_p), 'n_paired': n_paired, 'is_significant': is_significant, 'sign': sign}

def compare_by_category(complexity_data: list[dict[str, Any]], quality_data: dict[str, dict[str, Any]]) -> dict[str, Any]:
    """Group benchmarks by category (derived from task_id prefix via the same convention as aggregate_by_category) and compute, per category, the mean composite_complexity_score, mean task_completion_rate (or None when no benchmark in the category has quality data), and the count of benchmarks. complexity_data is the list of dicts returned by compute_complexity_metrics; quality_data is the dict returned by compute_quality_metrics. Returns a dict keyed by category string; each value is a dict with keys: 'benchmark_count' (int), 'mean_complexity_score' (float), 'mean_completion_rate' (float or None), 'task_ids' (list[str]). An empty complexity_data returns an empty dict. Two calls with the same inputs return identical results."""
    categories: dict[str, dict[str, Any]] = {}
    for entry in complexity_data:
        task_id: str = entry['task_id']
        category: str = task_id.split('_', 1)[0] if '_' in task_id else task_id
        if category not in categories:
            categories[category] = {'scores': [], 'rates': [], 'task_ids': []}
        categories[category]['task_ids'].append(task_id)
        score = entry.get(CORRELATION_METRIC)
        if score is not None:
            categories[category]['scores'].append(float(score))
        q_entry = quality_data.get(task_id)
        if q_entry is not None and q_entry.get('has_results', False):
            rate = q_entry.get(QUALITY_METRIC_NAME)
            if rate is None:
                q_metrics = q_entry.get('quality_metrics', {})
                rate = q_metrics.get(QUALITY_METRIC_NAME)
            if rate is None:
                q_metrics = q_entry.get('quality_metrics', {})
                available = [v for v in q_metrics.values() if v is not None]
                rate = max(available) if available else None
            if rate is not None:
                categories[category]['rates'].append(float(rate))
    result: dict[str, Any] = {}
    for cat, data in categories.items():
        scores = data['scores']
        rates = data['rates']
        mean_score: float | None = float(np.mean(scores)) if scores else None
        mean_rate: float | None = float(np.mean(rates)) if rates else None
        result[cat] = {'benchmark_count': len(data['task_ids']), 'mean_complexity_score': mean_score, 'mean_completion_rate': mean_rate, 'task_ids': data['task_ids']}
    return result

def compare_to_threshold(complexity_data: list[dict[str, Any]], quality_data: dict[str, dict[str, Any]], threshold: float) -> dict[str, Any]:
    """Compare each benchmark's composite_complexity_score against the given threshold and summarise the hypothesis outcome (hypothesis method: adk_harness vs baseline: complexity_threshold, metric: composite_complexity_score, better: lower). complexity_data is the list of dicts returned by compute_complexity_metrics; quality_data is the dict returned by compute_quality_metrics. Returns a dict with keys: 'per_benchmark' (list of dicts, each with 'task_id' (str), 'score' (float), 'threshold' (float), 'below_threshold' (bool), 'has_quality_data' (bool)), 'n_below' (int, count of benchmarks with score below threshold), 'n_total' (int, total benchmarks in complexity_data), 'fraction_below' (float in [0,1] or 0.0 when n_total is 0), 'hypothesis_status' (str, one of 'confirmed' when all benchmarks are below threshold, 'partial' when at least one is below, 'rejected' when none are below, 'inconclusive' when complexity_data is empty). Two calls with the same inputs return identical results."""
    per_benchmark: list[dict[str, Any]] = []
    n_below: int = 0
    for entry in complexity_data:
        task_id: str = entry['task_id']
        score = entry.get(CORRELATION_METRIC)
        score_val: float = float(score) if score is not None else 0.0
        below: bool = score_val < threshold
        if below:
            n_below += 1
        q_entry = quality_data.get(task_id)
        has_quality: bool = q_entry is not None and q_entry.get('has_results', False)
        per_benchmark.append({'task_id': task_id, 'score': score_val, 'threshold': threshold, 'below_threshold': below, 'has_quality_data': has_quality})
    n_total: int = len(per_benchmark)
    fraction_below: float = n_below / n_total if n_total > 0 else 0.0
    if n_total == 0:
        hypothesis_status: str = 'inconclusive'
    elif n_below == n_total:
        hypothesis_status = 'confirmed'
    elif n_below > 0:
        hypothesis_status = 'partial'
    else:
        hypothesis_status = 'rejected'
    return {'per_benchmark': per_benchmark, 'n_below': n_below, 'n_total': n_total, 'fraction_below': fraction_below, 'hypothesis_status': hypothesis_status}
