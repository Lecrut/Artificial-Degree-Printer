"""Generates publication-ready summary plots from the aggregated experiment results CSV."""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'
_DPI: int = 300
_FIG_WIDTH: float = 6.0
_FIG_HEIGHT: float = 4.0
_BAR_COLORS: tuple[str, str] = ('#1f77b4', '#d62728')
_ERROR_BAR_ALPHA: float = 0.6
_BAR_WIDTH: float = 0.6
_CAP_SIZE: int = 4
_TICK_ROTATION: int = 45
_GRID_ALPHA: float = 0.7

def _aggregate_metrics(df: pd.DataFrame) -> tuple[list[str], list[float], list[float]]:
    """Groups rows by method and metric to compute mean final_test_loss and convergence_variance.

    Args:
        df: DataFrame containing the experiment results.

    Returns:
        Tuple of (method names, mean final_test_loss values, mean convergence_variance values).
    """
    method_names = [str(name) for name in df['method'].unique().tolist()]
    if 'metric' in df.columns and 'value' in df.columns:
        loss_mask = df['metric'] == 'final_test_loss'
        loss_df = df[loss_mask]
        loss_grouped = loss_df.groupby('method')['value'].mean()
        var_mask = df['metric'] == 'convergence_variance'
        var_df = df[var_mask]
        var_grouped = var_df.groupby('method')['value'].mean()
    else:
        loss_grouped = pd.Series(dtype=float)
        var_grouped = pd.Series(dtype=float)
    losses = [float(loss_grouped.get(m, 0.0)) for m in method_names]
    variances = [float(var_grouped.get(m, 0.0)) for m in method_names]
    return (method_names, losses, variances)

def _get_error_bars(df: pd.DataFrame, metric: str) -> tuple[list[str], list[float]]:
    """Computes standard deviation-based error bounds for each method.

    Args:
        df: DataFrame containing the experiment results.
        metric: The name of the metric to compute bounds for.

    Returns:
        Tuple of (method names, standard deviation values).
    """
    if 'std_dev' not in df.columns:
        return ([], [0.0] * len(df['method'].unique()))
    mask = df['metric'] == metric
    filtered = df[mask]
    if filtered.empty:
        return ([], [0.0] * len(df['method'].unique()))
    std_dev = filtered.groupby('method')['std_dev'].mean()
    methods = [str(name) for name in std_dev.index.tolist()]
    values = [float(val) if not np.isnan(val) else 0.0 for val in std_dev.values]
    return (methods, values)

def _create_single_metric_plot(methods: list[str], values: list[float], errors: list[float], metric_label: str, filename: str) -> None:
    """Creates a bar chart for a single metric with error bars.

    Args:
        methods: List of method names for the x-axis.
        values: Mean metric values for each method.
        errors: Standard deviation values for the error bars.
        metric_label: Label for the y-axis.
        filename: The name of the output image file.
    """
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    x_positions = np.arange(len(methods))
    ax.bar(x_positions, values, xerr=errors, width=_BAR_WIDTH, color=_BAR_COLORS[0], alpha=_ERROR_BAR_ALPHA, edgecolor='black', capsize=_CAP_SIZE)
    ax.set_xticks(x_positions)
    ax.set_xticklabels(methods, rotation=_TICK_ROTATION, ha='right')
    ax.set_ylabel(metric_label)
    ax.set_title('Mean Performance Metrics by Method')
    ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)
    fig.tight_layout()
    fig.savefig(os.path.join(FIGURES_DIR, filename), dpi=_DPI)
    plt.close(fig)

def generate_figures() -> None:
    """Reads the results CSV from the workspace root and writes publication-ready summary plots into the figures directory.

    Creates the figures directory if it does not exist. If the CSV file is missing, the function returns without error. Generates a bar chart showing the mean final_test_loss and convergence_variance for each method, with error bars representing the standard deviation.
    """
    import os
    import pandas as pd
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import numpy as np
    if not os.path.exists(RESULTS_FILE):
        return
    os.makedirs(FIGURES_DIR, exist_ok=True)
    df = pd.read_csv(RESULTS_FILE)
    if df.empty:
        return
    methods, mean_losses, mean_variances = _aggregate_metrics(df)
    _, loss_errors = _get_error_bars(df, 'final_test_loss')
    _, variance_errors = _get_error_bars(df, 'convergence_variance')
    _create_single_metric_plot(methods, mean_losses, loss_errors, 'Mean Final Test Loss', 'final_test_loss_plot.png')
    _create_single_metric_plot(methods, mean_variances, variance_errors, 'Mean Convergence Variance', 'convergence_variance_plot.png')
