"""Implement query-by-committee active learning strategy using a committee of logistic regression classifiers trained on bootstrap samples, selecting the unlabeled sample with the highest mean Kullback-Leibler divergence across committee member predictions."""
from sklearn.exceptions import ConvergenceWarning
from academic_blueprint.parameters import N_COMMITTEE, CLASSIFIER_PARAMS
import numpy as np
from sklearn.linear_model import LogisticRegression
from sklearn.utils import resample
N_COMMITTEE_MEMBERS: int = N_COMMITTEE
COMMITTEE_MAX_ITER: int = 200

class QueryByCommittee:
    """Maintains a committee of logistic regression classifiers and selects samples for labeling based on disagreement among committee members measured as mean Kullback-Leibler divergence from the committee-average prediction."""
    n_committee: int
    seed: int
    committee_members: list[LogisticRegression]

    def __init__(self, n_committee: int, seed: int) -> None:
        """Initialize the committee with n_committee members and a random seed for reproducibility. Sets committee_members to an empty list. Two instances created with the same n_committee and seed produce identical committee members after update_committee is called with the same training data."""
        self.n_committee = n_committee
        self.seed = seed
        self.committee_members: list[LogisticRegression] = []
        self.skipped_count: int = 0
        self.skip_reasons: dict[int, str] = {}
        self.common_classes: np.ndarray = np.array([], dtype=object)

    def update_committee(self, X_train: np.ndarray, y_train: np.ndarray) -> None:
        """Refit the entire committee on the given training data using bootstrap resampling with bounded convergence settings."""
        import logging
        import warnings
        _logger = logging.getLogger(__name__)
        members: list[LogisticRegression] = []
        self.skipped_count = 0
        self.skip_reasons = {}
        n_samples = X_train.shape[0]
        c_value: float = CLASSIFIER_PARAMS.get('C', 1.0)
        all_classes: set = set()
        unique_classes = set(y_train.tolist())
        with warnings.catch_warnings():
            warnings.filterwarnings('ignore', category=ConvergenceWarning)
            for i in range(self.n_committee):
                rs = np.random.RandomState(self.seed + i)
                indices = rs.choice(n_samples, size=n_samples, replace=True)
                X_boot = X_train[indices]
                y_boot = y_train[indices]
                try:
                    lr = LogisticRegression(max_iter=COMMITTEE_MAX_ITER, solver='lbfgs', C=c_value, random_state=0)
                    lr.fit(X_boot, y_boot)
                    members.append(lr)
                    all_classes.update(lr.classes_)
                except ValueError as exc:
                    self.skipped_count += 1
                    reason = f'member {i}: single-class bootstrap (ValueError: {exc})'
                    self.skip_reasons[i] = reason
                    if len(unique_classes) < 2:
                        _logger.debug('Skipped committee member %d: training data has fewer than 2 classes.', i)
                    else:
                        _logger.warning('Skipped committee member %d: fit failed unexpectedly: %s', i, exc)
                except Exception as exc:
                    self.skipped_count += 1
                    reason = f'member {i}: unexpected error ({type(exc).__name__}: {exc})'
                    self.skip_reasons[i] = reason
                    _logger.warning('Skipped committee member %d due to unexpected error: %s', i, exc)
        self.committee_members = members
        self.common_classes = np.array(sorted(all_classes))

def create_committee(n_committee: int, seed: int) -> QueryByCommittee:
    """Create and return a QueryByCommittee instance with the specified number of committee members and random seed. Returns a new QueryByCommittee whose committee_members attribute is an empty list."""
    return QueryByCommittee(n_committee, seed)

def query_samples(committee: QueryByCommittee, model: LogisticRegression, X_unlabeled: np.ndarray, y_unlabeled_indices: list[int], n_query: int, rng: np.random.Generator) -> list[int]:
    """Select the n_query most informative samples from the unlabeled pool by computing each committee member's predicted class probabilities for every unlabeled sample, calculating the mean Kullback-Leibler divergence of each member's prediction from the committee-average prediction as the disagreement score, and returning a list of original-dataset indices (values drawn from y_unlabeled_indices) of the n_query selected samples."""
    if n_query < 1:
        raise ValueError('n_query must be at least 1')
    if len(y_unlabeled_indices) == 0:
        return []
    indices_arr = np.asarray(y_unlabeled_indices)
    actual_n = min(n_query, len(indices_arr))
    if not committee.committee_members:
        chosen = rng.choice(indices_arr, size=actual_n, replace=False)
        return chosen.tolist()
    _EPS = 1e-12
    common_classes = committee.common_classes
    n_classes_common = len(common_classes)
    class_to_col = {c: idx for idx, c in enumerate(common_classes)}
    n_unlabeled = X_unlabeled.shape[0]
    probs_list: list[np.ndarray] = []
    for member in committee.committee_members:
        raw_proba = member.predict_proba(X_unlabeled)
        member_classes = member.classes_
        aligned = np.zeros((n_unlabeled, n_classes_common), dtype=np.float64)
        for j, c in enumerate(member_classes):
            col_idx = class_to_col.get(c)
            if col_idx is not None:
                aligned[:, col_idx] = raw_proba[:, j]
        aligned = np.clip(aligned, _EPS, 1.0)
        aligned = aligned / aligned.sum(axis=1, keepdims=True)
        probs_list.append(aligned)
    all_probs = np.array(probs_list)
    mean_probs = np.clip(all_probs.mean(axis=0), _EPS, 1.0)
    mean_probs = mean_probs / mean_probs.sum(axis=1, keepdims=True)
    n_members = len(all_probs)
    scores = np.zeros(n_unlabeled, dtype=np.float64)
    for i in range(n_members):
        log_member = np.log(all_probs[i])
        log_mean = np.log(mean_probs)
        scores += np.sum(all_probs[i] * (log_member - log_mean), axis=1)
    scores /= n_members
    if actual_n < len(scores):
        thresholds = np.sort(scores)[::-1][actual_n - 1]
        candidates = np.where(scores >= thresholds)[0]
        selected = rng.choice(candidates, size=actual_n, replace=False)
    else:
        selected = rng.permutation(len(scores))[:actual_n]
    return indices_arr[selected].tolist()
