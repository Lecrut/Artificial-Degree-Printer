"""Reads results.csv produced by the experiment and generates comparison figures (F1 bar chart, variance comparison, F1 vs anomaly fraction line plot) into the figures/ directory."""
import os
import numpy as np
import pandas as pd
import matplotlib
import matplotlib.pyplot as plt
RESULTS_PATH: str = 'results.csv'
FIGURES_DIR: str = 'figures'
METHOD_RSE: str = 'rse'
METHOD_AAG: str = 'aag'

def generate_figures() -> None:
    """Reads results.csv from the current working directory and produces at least three figures saved as PNG files inside the figures/ directory: (1) a grouped bar chart comparing mean F1-score between RSE and AAG with standard-deviation error bars (file: figures/f1_comparison.png), (2) a bar chart comparing F1-score standard deviation between methods (file: figures/f1_variance.png), (3) a line plot of F1-score versus anomaly_fraction for both methods (file: figures/f1_vs_anomaly_fraction.png). Creates the figures/ directory if it does not exist. Uses consistent styling, axis labels, and legends. Reads the 'method', 'metric', 'value', 'std_dev', and 'setting' columns from results.csv. If results.csv is missing or empty, raises FileNotFoundError with a descriptive message."""
    from parameters import FIGURE_DPI, FIGURE_FORMAT, LABELS
    if not os.path.isfile(RESULTS_PATH):
        raise FileNotFoundError(f"Results file '{RESULTS_PATH}' not found. Run the experiment first (run_experiment).")
    df = pd.read_csv(RESULTS_PATH)
    if df.empty:
        raise FileNotFoundError(f"Results file '{RESULTS_PATH}' is empty. Run the experiment first (run_experiment).")
    os.makedirs(FIGURES_DIR, exist_ok=True)
    methods = [METHOD_RSE, METHOD_AAG]
    method_labels = {m: LABELS.get(m, m.replace('_', ' ')) for m in methods}
    saved_any = False
    df_f1 = df[(df['metric'] == 'f1_score') & (df['setting'].isna() | (df['setting'] == ''))]
    if not df_f1.empty:
        bar_values = []
        bar_errors = []
        bar_labels = []
        for m in methods:
            row = df_f1[df_f1['method'] == m]
            if row.empty:
                continue
            bar_values.append(float(row['value'].iloc[0]))
            std = row['std_dev'].iloc[0]
            bar_errors.append(float(std) if pd.notna(std) else 0.0)
            bar_labels.append(method_labels[m])
        if bar_values and any((v > 0 for v in bar_values)):
            fig, ax = plt.subplots()
            x = np.arange(len(bar_values))
            ax.bar(x, bar_values, yerr=bar_errors, capsize=5)
            ax.set_xticks(x)
            ax.set_xticklabels(bar_labels)
            ax.set_ylabel(LABELS.get('f1_score', 'F1-score'))
            fig.savefig(os.path.join(FIGURES_DIR, f'f1_comparison.{FIGURE_FORMAT}'), dpi=FIGURE_DPI, bbox_inches='tight')
            plt.close(fig)
            saved_any = True
    df_f1_std = df[(df['metric'] == 'f1_std') & (df['setting'].isna() | (df['setting'] == ''))]
    if not df_f1_std.empty:
        std_values = []
        std_labels = []
        for m in methods:
            row = df_f1_std[df_f1_std['method'] == m]
            if row.empty:
                continue
            std_values.append(float(row['value'].iloc[0]))
            std_labels.append(method_labels[m])
        if std_values:
            fig, ax = plt.subplots()
            x = np.arange(len(std_values))
            ax.bar(x, std_values)
            ax.set_xticks(x)
            ax.set_xticklabels(std_labels)
            ax.set_ylabel(LABELS.get('f1_std', 'Standard deviation of F1'))
            fig.savefig(os.path.join(FIGURES_DIR, f'f1_variance.{FIGURE_FORMAT}'), dpi=FIGURE_DPI, bbox_inches='tight')
            plt.close(fig)
            saved_any = True
    df_f1_setting = df[(df['metric'] == 'f1_score') & df['setting'].notna() & (df['setting'] != '')]
    if not df_f1_setting.empty:
        fig, ax = plt.subplots()
        for m in methods:
            m_rows = df_f1_setting[df_f1_setting['method'] == m].copy()
            if m_rows.empty:
                continue
            m_rows['anomaly_fraction'] = m_rows['setting'].str.extract('anomaly_fraction=([^;]+)')[0].astype(float)
            m_rows = m_rows.sort_values('anomaly_fraction')
            if m_rows.empty or (m_rows['value'] == 0).all():
                continue
            ax.plot(m_rows['anomaly_fraction'], m_rows['value'], marker='o', label=method_labels[m])
        if len(ax.get_lines()) == 0:
            plt.close(fig)
        else:
            ax.set_xlabel(LABELS.get('anomaly_fraction', 'Anomaly fraction'))
            ax.set_ylabel(LABELS.get('f1_score', 'F1-score'))
            ax.legend()
            fig.savefig(os.path.join(FIGURES_DIR, f'f1_vs_anomaly_fraction.{FIGURE_FORMAT}'), dpi=FIGURE_DPI, bbox_inches='tight')
            plt.close(fig)
            saved_any = True
    if not saved_any:
        raise FileNotFoundError('results.csv does not contain non-zero metrics to plot. Ensure the experiment completed successfully.')
