"""Orchestrate the full active learning experiment loop across datasets, strategies, and seeds, collecting raw per-round accuracy and F1 macro results at each budget level; accepts an overrides dict for smoke testing that is resolved locally without mutating any module-level state."""
from __future__ import annotations

import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, f1_score
from academic_blueprint.parameters import (
    DATASET_NAMES,
    SEEDS,
    INITIAL_LABELED_COUNT,
    QUERY_BATCH_SIZE,
    MAX_BUDGET_FRACTION,
    CLASSIFIER_PARAMS,
    STRATEGY_LEVELS,
    N_COMMITTEE,
)
from data_utils import load_dataset, split_initial_pool, get_budget_indices
from strategies.random_sampling import query_samples as random_query_samples
from strategies.uncertainty_sampling import query_samples as uncertainty_query_samples
from strategies.query_by_committee import create_committee, query_samples as qbc_query_samples


def _resolve_params(overrides: dict) -> dict:
    """Resolve experiment parameters from the overrides dict, falling back to module constants."""
    return {
        'initial_labeled_count': overrides.get('INITIAL_LABELED_COUNT', INITIAL_LABELED_COUNT),
        'query_batch_size': overrides.get('QUERY_BATCH_SIZE', QUERY_BATCH_SIZE),
        'max_budget_fraction': overrides.get('MAX_BUDGET_FRACTION', MAX_BUDGET_FRACTION),
        'classifier_params': dict(overrides.get('CLASSIFIER_PARAMS', CLASSIFIER_PARAMS)),
        'n_committee': overrides.get('N_COMMITTEE', N_COMMITTEE),
    }


def run_single_experiment(dataset_name: str, strategy_name: str, seed: int, overrides: dict) -> dict:
    """Run a single active learning experiment for one combination of dataset, strategy, and seed.

    Returns a dict with dataset_name, strategy_name, seed, full_model_accuracy,
    and results (list of per-round dicts with labels_used, accuracy, f1_macro).
    """
    if strategy_name not in STRATEGY_LEVELS:
        raise ValueError(f'Invalid strategy: {strategy_name}. Must be one of {STRATEGY_LEVELS}.')

    params = _resolve_params(overrides)
    X, y = load_dataset(dataset_name)
    rng = np.random.default_rng(seed)
    X_labeled, y_labeled, _, _, unlabeled_indices = split_initial_pool(
        X, y, params['initial_labeled_count'], rng
    )
    n_samples = len(y)
    max_budget = get_budget_indices(n_samples, params['max_budget_fraction'])
    clf_params = params['classifier_params']

    # Reference model trained on all labels
    full_model = LogisticRegression(**clf_params)
    full_model.fit(X, y)
    full_model_accuracy = float(accuracy_score(y, full_model.predict(X)))

    # Create committee for query_by_committee strategy
    committee = None
    if strategy_name == 'query_by_committee':
        committee = create_committee(params['n_committee'], seed)
        committee.update_committee(X_labeled, y_labeled)

    X_cur = X_labeled.copy()
    y_cur = y_labeled.copy()
    remaining_indices = np.array(unlabeled_indices, dtype=int).copy()
    results: list[dict] = []

    # Active learning loop
    while len(y_cur) < max_budget and len(remaining_indices) > 0:
        # (1) Fit model on current labeled data
        model = LogisticRegression(**clf_params)
        model.fit(X_cur, y_cur)

        # (2) Evaluate on full original dataset
        preds = model.predict(X)
        acc = float(accuracy_score(y, preds))
        f1 = float(f1_score(y, preds, average='macro', zero_division=0))

        # (3) Record result
        results.append({
            'labels_used': int(len(y_cur)),
            'accuracy': acc,
            'f1_macro': f1,
        })

        # (4) Query next batch from unlabeled pool
        X_unlabeled = X[remaining_indices]
        if strategy_name == 'random_sampling':
            selected_orig = random_query_samples(
                model, X_unlabeled, remaining_indices.tolist(),
                params['query_batch_size'], rng
            )
        elif strategy_name == 'uncertainty_sampling':
            selected_orig = uncertainty_query_samples(
                model, X_unlabeled, remaining_indices,
                params['query_batch_size'], rng
            )
        elif strategy_name == 'query_by_committee':
            assert committee is not None
            selected_orig = qbc_query_samples(
                committee, model, X_unlabeled, remaining_indices.tolist(),
                params['query_batch_size'], rng
            )
        else:
            break

        if not selected_orig:
            break

        # (5) Move selected samples from unlabeled to labeled pool
        selected_orig = np.asarray(selected_orig)
        unique_selected = np.unique(selected_orig)
        if len(unique_selected) == 0:
            break

        X_new = X[unique_selected]
        y_new = y[unique_selected]
        X_cur = np.vstack([X_cur, X_new])
        y_cur = np.concatenate([y_cur, y_new])

        # Remove selected from remaining
        mask = ~np.isin(remaining_indices, unique_selected)
        remaining_indices = remaining_indices[mask]

        # Update committee with new training data
        if committee is not None:
            committee.update_committee(X_cur, y_cur)

        if len(y_cur) >= max_budget:
            break

    return {
        'dataset_name': dataset_name,
        'strategy_name': strategy_name,
        'seed': seed,
        'full_model_accuracy': full_model_accuracy,
        'results': results,
    }


def run_all_experiments(overrides: dict) -> list[dict]:
    """Run all active learning experiments across every (dataset, strategy, seed) combination.

    Returns a flat list of result dicts.
    """
    dataset_names = overrides.get('DATASET_NAMES', DATASET_NAMES)
    strategy_levels = overrides.get('STRATEGY_LEVELS', STRATEGY_LEVELS)
    seeds = overrides.get('SEEDS', SEEDS)

    all_results: list[dict] = []
    for dataset_name in dataset_names:
        for strategy_name in strategy_levels:
            for seed in seeds:
                result = run_single_experiment(dataset_name, strategy_name, seed, overrides)
                all_results.append(result)
    return all_results
