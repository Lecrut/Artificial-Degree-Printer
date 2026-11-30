"""Evaluates trained federated learning models on test sets to compute accuracy and loss metrics."""
import numpy as np
from model import LogisticRegression

# Epsilon used to avoid log(0) when computing cross-entropy loss.
LOG_EPSILON: float = 1e-15


def compute_metrics(model: LogisticRegression, test_data: tuple) -> dict:
    """Computes and returns a dictionary containing the 'accuracy' (float) and 'loss' (float) for the model on the provided test set. test_data is a tuple (X, y) where X is a (n_samples, dim_features) feature matrix and y is an (n_samples,) array of integer class labels. Accuracy is the fraction of correct predictions, and loss is the mean cross-entropy loss over the test set."""
    X, y = test_data

    logits = X @ model.weights + model.bias

    max_logits = np.max(logits, axis=1, keepdims=True)
    shifted_logits = logits - max_logits
    exp_logits = np.exp(shifted_logits)
    sum_exp_logits = np.sum(exp_logits, axis=1, keepdims=True)
    probs = exp_logits / sum_exp_logits

    predicted_classes = np.argmax(logits, axis=1)
    true_classes = y.astype(int)

    accuracy = float(np.mean(predicted_classes == true_classes))

    log_probs = np.log(probs + LOG_EPSILON)
    n_samples = len(y)
    loss_values = log_probs[np.arange(n_samples), true_classes]
    mean_loss = float(np.mean(loss_values))

    return {
        "accuracy": accuracy,
        "loss": mean_loss,
    }
