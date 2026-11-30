"""Runs the complete federated learning experiment comparing FedAvg and FedProx, aggregates results across seeds, and exports them to a CSV file."""
import pandas as pd
import numpy as np
from params import NUM_CLIENTS, NUM_SAMPLES, DIM_FEATURES, NUM_CLASSES, DIRICHLET_ALPHA, STRAGGLER_RATE, NUM_ROUNDS, SEEDS, LOCAL_EPOCHS, LEARNING_RATE, MU_FEDPROX, TEST_SIZE
from data_synthesis import generate_synthetic_data, split_train_test
from fl_simulation import run_federated_rounds
from evaluation import compute_metrics
from model import LogisticRegression
RESULTS_FILE: str = 'results.csv'
METHODS: list[str] = ['FedAvg', 'FedProx']

def main() -> None:
    """Executes the full experiment for both 'FedAvg' and 'FedProx' methods. For each random seed in SEEDS, it generates a synthetic non-IID dataset, splits it into train/test sets, runs the federated simulation for NUM_ROUNDS rounds, and evaluates the final model on the aggregated test set. It aggregates the accuracy and loss metrics over all seeds to compute the mean and standard deviation for each method. Writes the results to a CSV file named by the RESULTS_FILE constant. The CSV contains tidy rows with columns 'method', 'metric', 'value', and 'std_dev'. The 'metric' values are exactly 'accuracy' and 'loss'."""
    all_results: list[dict[str, float]] = []
    for method in METHODS:
        method_accuracies: list[float] = []
        method_losses: list[float] = []
        for seed in SEEDS:
            features, labels = generate_synthetic_data(NUM_CLIENTS, NUM_SAMPLES, DIM_FEATURES, NUM_CLASSES, DIRICHLET_ALPHA, seed)
            data_splits = split_train_test((features, labels), TEST_SIZE)
            mu = MU_FEDPROX if method == 'FedProx' else 0.0
            result = run_federated_rounds(data_splits, method, NUM_ROUNDS, LOCAL_EPOCHS, LEARNING_RATE, mu, STRAGGLER_RATE, seed)
            model: LogisticRegression = result['model']
            test_data = data_splits['test']
            X_test_list, y_test_list = test_data
            X_test = np.concatenate(X_test_list, axis=0)
            y_test = np.concatenate(y_test_list, axis=0)
            metrics = compute_metrics(model, (X_test, y_test))
            method_accuracies.append(metrics['accuracy'])
            method_losses.append(metrics['loss'])
        all_results.append({'method': method, 'metric': 'accuracy', 'value': float(np.mean(method_accuracies)), 'std_dev': float(np.std(method_accuracies))})
        all_results.append({'method': method, 'metric': 'loss', 'value': float(np.mean(method_losses)), 'std_dev': float(np.std(method_losses))})
    df = pd.DataFrame(all_results, columns=['method', 'metric', 'value', 'std_dev'])
    df.to_csv(RESULTS_FILE, index=False)
