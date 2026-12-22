"""Central repository of research parameters, dataset and classifier configurations, experiment sweep factors, experiment constants, and smoke-run overrides for the active learning label-budget experiment."""
from sklearn.datasets import load_digits, load_breast_cancer, load_wine

DATASET_NAMES: list[str] = ['digits', 'breast_cancer', 'wine']

DATASET_LOADERS: dict[str, object] = {
    'digits': load_digits,
    'breast_cancer': load_breast_cancer,
    'wine': load_wine,
}

CLASSIFIER_PARAMS: dict[str, object] = {'max_iter': 1000, 'solver': 'lbfgs'}

STRATEGY_LEVELS: list[str] = ['random_sampling', 'uncertainty_sampling', 'query_by_committee']

INITIAL_LABELED_COUNT: int = 20

QUERY_BATCH_SIZE: int = 20

MAX_BUDGET_FRACTION: float = 1.0

TARGET_ACCURACY_THRESHOLD: float = 0.95

FULL_LABEL_FRACTION: float = 1.0

N_SEEDS: int = 5

SEEDS: list[int] = [42, 43, 44, 45, 46]

N_COMMITTEE: int = 5

SMOKE_OVERRIDES: dict[str, object] = {
    'DATASET_NAMES': ['digits'],
    'INITIAL_LABELED_COUNT': 3,
    'QUERY_BATCH_SIZE': 2,
    'N_SEEDS': 1,
    'SEEDS': [42],
    'N_COMMITTEE': 2,
    'MAX_BUDGET_FRACTION': 0.05,
    'FULL_LABEL_FRACTION': 0.05,
    'CLASSIFIER_PARAMS': {'max_iter': 10, 'solver': 'lbfgs'},
}
