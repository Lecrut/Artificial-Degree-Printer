"""Przeprowadza porównawczy eksperyment detektorów anomalii na danych syntetycznych i zapisuje wyniki w pliku CSV."""
import numpy as np
import pandas as pd
from sklearn.metrics import precision_score, f1_score, recall_score, roc_auc_score, confusion_matrix
from parameters import NUM_CHANNELS, NUM_SAMPLES, ANOMALY_RATES, ANOMALY_MAGNITUDES, NUM_REPEATS, SEEDS, NOISE_STD
from data_generator import generate_data
from baseline_detector import fit as baseline_fit, predict as baseline_predict, get_scores as baseline_scores
from proposed_detector import fit as proposed_fit, predict as proposed_predict, get_scores as proposed_scores

ANOMALY_RATE_INDEX: int = 0
MAGNITUDE_INDEX: int = 0
RESULT_FILE: str = "results.csv"
METRIC_KEYS: list[str] = ["precision", "f1_score", "sensitivity", "specificity", "auc_roc"]
AUC_DEFAULT: float = 0.5

def run_experiment() -> None:
    """Przeprowadza pełny eksperyment porównujący detektor bazowy (Z-score) z detektorem proponowanym (Random Subspace Ensemble). Dla każdego ziarna z SEEDS generuje dane syntetyczne dla pierwszej wartości z ANOMALY_RATES (z użyciem pierwszej wartości z ANOMALY_MAGNITUDES), uczy oba detektory i oblicza metryki: precision, f1_score, sensitivity, specificity, auc_roc. Specyficzność (specificity) jest obliczana ręcznie na podstawie macierzy pomyłek jako TN / (TN + FP). Wyniki są agregowane (średnia i odchylenie standardowe) dla powtórzeń (ziaren) i zapisywane w pliku 'results.csv' w katalogu głównym roboczym. Format pliku to tidy data z kolumnami: method, metric, value, std_dev, n_runs. Metoda jest kodowana jako 'baseline' lub 'proposed'. Funkcja zwraca None."""
    results: list[dict] = []
    anomaly_rate: float = ANOMALY_RATES[ANOMALY_RATE_INDEX]
    anomaly_magnitude: float = ANOMALY_MAGNITUDES[MAGNITUDE_INDEX]
    
    for seed in SEEDS:
        X, y, _ = generate_data(
            num_channels=NUM_CHANNELS,
            num_samples=NUM_SAMPLES,
            anomaly_rate=anomaly_rate,
            seed=seed
        )
        
        for method_name, fit_func, predict_func, score_func in [
            ("baseline", baseline_fit, baseline_predict, baseline_scores),
            ("proposed", proposed_fit, proposed_predict, proposed_scores)
        ]:
            fit_func(X, y)
            y_pred: list[int] = predict_func(X)
            y_scores: list[float] = score_func(X)
            
            precision: float = float(precision_score(y, y_pred, zero_division=0))
            f1: float = float(f1_score(y, y_pred, zero_division=0))
            sensitivity: float = float(recall_score(y, y_pred, zero_division=0))
            
            cm = confusion_matrix(y, y_pred)
            tn, fp, fn, tp = cm.ravel()
            specificity: float = float(tn / (tn + fp)) if (tn + fp) > 0 else 1.0
            
            try:
                auc: float = float(roc_auc_score(y, y_scores))
            except ValueError:
                auc = AUC_DEFAULT

            results.append({"method": method_name, "seed": seed, "precision": precision, "f1_score": f1, "sensitivity": sensitivity, "specificity": specificity, "auc_roc": auc})

    df: pd.DataFrame = pd.DataFrame(results)
    
    final_rows: list[dict] = []
    for method in ["baseline", "proposed"]:
        subset: pd.DataFrame = df[df["method"] == method]
        for metric in METRIC_KEYS:
            mean_val: float = float(subset[metric].mean())
            std_val: float = float(subset[metric].std(ddof=1))
            n_runs: int = int(subset.shape[0])
            final_rows.append({
                "method": method,
                "metric": metric,
                "value": mean_val,
                "std_dev": std_val,
                "n_runs": n_runs
            })
    
    out_df: pd.DataFrame = pd.DataFrame(final_rows)
    out_df.to_csv(RESULT_FILE, index=False)
