"""Generates and saves convergence plots comparing FedAvg and FedProx from the per-round experimental results."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import os

_RESULTS_FILE: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 6.0
_DPI: int = 150

_COL_METRIC: int = 1
_ERROR_BAND_ALPHA: float = 0.2
_GRID_ALPHA: float = 0.5

_METRIC_ACCURACY: str = 'accuracy'
_METRIC_LOSS: str = 'loss'


def generate_plots() -> None:
    """Reads per-round metric data from 'results.csv' and generates convergence plots comparing FedAvg and FedProx. Creates the 'figures/' directory if it does not exist. Saves two PNG files: 'accuracy_convergence.png' and 'loss_convergence.png'. Each plot displays the mean metric value over training rounds for each method, with shaded error bands representing standard deviations. The x-axis represents the round index, and the y-axis represents the metric value. The function handles the case where the file is missing or contains no data by creating the directory and returning without generating plots."""
    if not os.path.exists(_RESULTS_FILE):
        os.makedirs(_FIGURES_DIR, exist_ok=True)
        return
    try:
        df = pd.read_csv(_RESULTS_FILE)
        if df.empty:
            os.makedirs(_FIGURES_DIR, exist_ok=True)
            return
    except Exception:
        os.makedirs(_FIGURES_DIR, exist_ok=True)
        return
    
    os.makedirs(_FIGURES_DIR, exist_ok=True)
    metrics_to_plot = [_METRIC_ACCURACY, _METRIC_LOSS]
    
    for metric in metrics_to_plot:
        if 'metric' in df.columns:
            metric_data = df[df['metric'] == metric]
        elif df.shape[1] >= _COL_METRIC + 1:
            metric_data = df[df.iloc[:, _COL_METRIC] == metric]
        else:
            metric_data = pd.DataFrame()
            
        if metric_data.empty:
            continue
            
        round_col = None
        for col_name in ['round', 'step', 'x']:
            if col_name in df.columns:
                round_col = col_name
                break
        
        value_col = None
        if 'value' in df.columns:
            value_col = 'value'
        
        std_col = None
        if 'std_dev' in df.columns:
            std_col = 'std_dev'
        
        if value_col is None:
            continue
        
        if round_col is None:
            metric_data = metric_data.copy()
            metric_data['round'] = range(len(metric_data))
            round_col = 'round'
        
        plt.figure(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        
        methods = []
        if 'method' in metric_data.columns:
            methods = metric_data['method'].unique().tolist()
        
        if not methods:
            plt.close()
            continue
        
        for method in methods:
            m_data = metric_data[metric_data['method'] == method]
            m_data = m_data.sort_values(by=round_col)
            x = m_data[round_col].values
            y = m_data[value_col].values
            
            if std_col is not None and not m_data[std_col].isna().any():
                std = m_data[std_col].values
                plt.fill_between(x, y - std, y + std, alpha=_ERROR_BAND_ALPHA, label=method)
            else:
                std = None
            
            plt.plot(x, y, marker='o', linestyle='-', label=method)
        
        plt.title(f'Convergence of {metric}')
        plt.xlabel('Round')
        plt.ylabel(metric)
        plt.legend()
        plt.grid(True, linestyle='--', alpha=_GRID_ALPHA)
        
        filename = f'{metric}_convergence.png'
        plt.savefig(os.path.join(_FIGURES_DIR, filename), dpi=_DPI)
        plt.close()
