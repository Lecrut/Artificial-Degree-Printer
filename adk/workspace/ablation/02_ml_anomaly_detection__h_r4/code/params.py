"""Declares all research parameters—factor levels, detector hyper-parameters, random seeds, repetition counts, hyper-parameter sweep grids, smoke overrides, and display labels—used across every other module."""

from typing import Final

# --- Data generation parameters ---

N_CHANNELS: Final[int] = 5
"""Number of physiological telemetry channels."""

N_SAMPLES_NORMAL: Final[int] = 500
"""Number of normal (non-anomalous) samples to generate."""

ANOMALY_RATE: Final[float] = 0.1
"""Proportion of samples containing injected anomalies."""

# --- Experiment repetition parameters ---

N_REPETITIONS: Final[int] = 10
"""Number of full experiment repetitions for statistical stability."""

RANDOM_SEEDS: Final[list[int]] = [42, 123, 256]
"""List of random seeds controlling reproducibility across repetitions."""

# --- Z-score baseline detector ---

Z_SCORE_THRESHOLD: Final[float] = 3.0
"""Absolute z-score threshold above which a sample is flagged as anomalous."""

# --- RSSL ensemble detector ---

RSSL_N_SUBSPACES: Final[int] = 30
"""Number of random subspaces in the RSSL ensemble."""

RSSL_SUBSPACE_DIM: Final[int] = 3
"""Dimensionality of each random subspace."""

RSSL_BOOTSTRAP_FRACTION: Final[float] = 0.8
"""Fraction of training samples used for bootstrap in each subspace."""

RSSL_CUTOFF_QUANTILE: Final[float] = 0.95
"""Quantile of the per-subspace anomaly-score distribution used as the detection cutoff."""

# --- Factor levels for anomaly characterization ---

ANOMALY_TYPE_LEVELS: Final[list[str]] = [
    "amplitude_spike",
    "drift",
    "correlation_break",
    "impulsive_noise",
]
"""Types of anomalies injected into the synthetic data."""

SEVERITY_LEVELS: Final[list[str]] = ["low", "medium", "high"]
"""Severity levels applied to each anomaly type."""

# --- Hyper-parameter sweep grids for RSSL ---

RSSL_N_SUBSPACES_GRID: Final[list[int]] = [10, 20, 30, 50]
"""Grid values for sweeping RSSL_N_SUBSPACES."""

RSSL_SUBSPACE_DIM_GRID: Final[list[int]] = [2, 3, 4]
"""Grid values for sweeping RSSL_SUBSPACE_DIM."""

RSSL_CUTOFF_QUANTILE_GRID: Final[list[float]] = [0.9, 0.95, 0.99]
"""Grid values for sweeping RSSL_CUTOFF_QUANTILE."""

# --- Smoke-test overrides (reduce workload for quick validation) ---

SMOKE_OVERRIDES: Final[dict[str, int | list[int]]] = {
    "N_SAMPLES_NORMAL": 100,
    "N_REPETITIONS": 2,
    "RANDOM_SEEDS": [42],
}
"""Overrides applied during smoke runs to reduce computation time."""

# --- Display labels (Polish, for thesis figures and tables) ---

LABELS: Final[dict[str, str]] = {
    "precision": "Precyzja",
    "recall": "Czułość",
    "f1": "F1",
    "rssl": "Komitet RSSL",
    "zscore": "Detektor Z-score",
    "amplitude_spike": "Skok amplitudy",
    "drift": "Dryf",
    "correlation_break": "Zmiana korelacji",
    "impulsive_noise": "Szum impulsowy",
    "low": "Niski",
    "medium": "Średni",
    "high": "Wysoki",
    "n_subspaces": "Liczba podprzestrzeni",
    "subspace_dim": "Wymiar podprzestrzeni",
    "cutoff_quantile": "Kwantyl odcięcia",
}
"""Polish display labels for metrics, methods, anomaly types, severities, and sweep axes."""
