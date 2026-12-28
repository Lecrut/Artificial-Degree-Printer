"""Implements local training on a single client: performs multiple local epochs of mini-batch SGD on multinomial logistic regression with an optional proximal regularization term mu/2 * ||w - w_global||^2."""
import numpy as np

def train_local(data: np.ndarray, labels: np.ndarray, w_global: np.ndarray, local_epochs: int, lr: float, mu: float, batch_size: int, seed: int) -> dict:
    """Performs local_epochs passes of mini-batch SGD over (data, labels) to train multinomial logistic regression weights.

    The objective is the standard cross-entropy loss augmented by a proximal
    term (mu/2)*||w - w_global||^2.  When mu==0.0 the problem reduces to FedAvg.

    Returns a dict with keys 'weights', 'n_samples', and 'loss'.
    """
    rng = np.random.default_rng(seed)
    if data.shape[0] == 0:
        return {'weights': np.zeros_like(w_global), 'n_samples': 0, 'loss': 0.0}
    w = w_global.copy()
    n_samples, n_features = data.shape
    n_classes = w.shape[1]
    data_bias = np.column_stack([data, np.ones(n_samples)])
    w_ext = np.vstack([w, np.zeros((1, n_classes))])
    for _ in range(local_epochs):
        perm = rng.permutation(n_samples)
        for start in range(0, n_samples, batch_size):
            idx = perm[start:start + batch_size]
            X_b = data_bias[idx]
            y_b = labels[idx]
            logits = X_b @ w_ext
            logits -= logits.max(axis=1, keepdims=True)
            exp_logits = np.exp(logits)
            probs = exp_logits / exp_logits.sum(axis=1, keepdims=True)
            one_hot = np.zeros((len(idx), n_classes))
            one_hot[np.arange(len(idx)), y_b] = 1.0
            grad_ext = X_b.T @ (probs - one_hot) / len(idx)
            if mu > 0.0:
                grad_ext[:-1] = grad_ext[:-1] + mu * (w - w_global)
            grad = grad_ext[:-1]
            grad_bias = grad_ext[-1:]
            w = w - lr * grad
            w_ext[-1] = w_ext[-1] - lr * grad_bias
    w_ext[:-1] = w
    logits_full = data_bias @ w_ext
    logits_full -= logits_full.max(axis=1, keepdims=True)
    exp_logits = np.exp(logits_full)
    probs = exp_logits / exp_logits.sum(axis=1, keepdims=True)
    eps = 1e-15
    loss = float(-np.mean(np.log(probs[np.arange(n_samples), labels] + eps)))
    return {'weights': w, 'n_samples': int(n_samples), 'loss': loss}
