"""Reads results.csv and produces grouped bar charts comparing Q-Learning and random agent evaluation metrics into the figures/ directory."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0


def create_figures() -> None:
    """Reads results.csv from the workspace root and creates the figures/ directory.

    Produces a single PNG figure saved as figures/metrics_comparison.png:
    a grouped bar chart displaying the three evaluation metrics (mean win_rate,
    draw_rate, loss_rate) for method 'q_learning' and method 'random' (the baseline),
    with error bars representing standard deviation across repetitions. Each metric
    group contains two bars (one per method) side by side. The function takes no
    arguments and returns None. It writes no other files. If results.csv is missing
    or empty the function raises FileNotFoundError.
    """
    csv_path = Path("results.csv")
    if not csv_path.exists():
        raise FileNotFoundError(f"results.csv not found at {csv_path.resolve()}")

    df = pd.read_csv(csv_path)
    if df.empty:
        raise FileNotFoundError("results.csv is empty")

    metrics = list(df["metric"].unique())
    methods = list(df["method"].unique())

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))

    bar_width: float = 0.35
    num_methods = len(methods)
    num_metrics = len(metrics)
    x_positions = list(range(num_metrics))

    for idx, method in enumerate(methods):
        offset = (idx - num_methods / 2 + 0.5) * bar_width
        values: list[float] = []
        errors: list[float] = []
        for metric in metrics:
            mask = (df["method"] == method) & (df["metric"] == metric)
            row = df[mask]
            if row.empty:
                values.append(0.0)
                errors.append(0.0)
            else:
                values.append(float(row["value"].iloc[0]))
                std = row["std_dev"].iloc[0] if "std_dev" in row.columns else 0.0
                errors.append(0.0 if pd.isna(std) else float(std))
        ax.bar(
            [x + offset for x in x_positions],
            values,
            width=bar_width,
            label=method,
            yerr=errors,
            capsize=3,
        )

    ax.set_xticks(x_positions)
    ax.set_xticklabels(metrics)
    ax.set_ylabel("Value")
    ax.set_title("Evaluation Metrics: Q-Learning vs Random Agent")
    ax.legend(title="Method")
    ax.set_ylim(bottom=0)

    plt.tight_layout()

    fig_dir = Path("figures")
    fig_dir.mkdir(parents=True, exist_ok=True)
    fig.savefig(fig_dir / "metrics_comparison.png", dpi=150)
    plt.close(fig)
