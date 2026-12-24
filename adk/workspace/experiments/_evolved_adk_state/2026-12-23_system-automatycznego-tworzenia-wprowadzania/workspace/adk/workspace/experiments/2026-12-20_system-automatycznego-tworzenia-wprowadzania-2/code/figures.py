"""Reads results.csv and generates comparison figures showing harness performance across experimental conditions."""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

from parameters import FIGURE_WIDTH, FIGURE_HEIGHT, FIGURE_DPI


def create_figures() -> None:
    """Reads results.csv from the current working directory, groups rows by method and setting, and writes PNG figures into the figures/ directory."""
    if not os.path.isfile("results.csv"):
        return

    df = pd.read_csv("results.csv")
    if df.empty:
        return

    os.makedirs("figures", exist_ok=True)

    if "setting" in df.columns:
        df["setting"] = df["setting"].fillna("").astype(str).replace("", "overall")

    metrics_to_plot = ["success_rate", "quality_score", "recovery_rate"]
    available_metrics = [m for m in metrics_to_plot if m in df.columns]
    if not available_metrics:
        return

    has_setting = "setting" in df.columns

    for metric in available_metrics:
        _plot_metric(df, metric, has_setting)


def _plot_metric(df: pd.DataFrame, metric: str, has_setting: bool) -> None:
    """Creates a single grouped bar chart for one metric."""
    fig, ax = plt.subplots(figsize=(FIGURE_WIDTH, FIGURE_HEIGHT))

    if has_setting:
        pivot = df.pivot_table(
            index="setting", columns="method", values=metric, aggfunc="mean"
        ).fillna(0.0)

        x = range(len(pivot.index))
        width = 0.8 / max(len(pivot.columns), 1)

        for i, method in enumerate(pivot.columns):
            offset = (i - len(pivot.columns) / 2 + 0.5) * width
            ax.bar(
                [xi + offset for xi in x],
                pivot[method].values,
                width=width,
                label=method,
            )

        ax.set_xticks(list(x))
        ax.set_xticklabels(list(pivot.index), rotation=45, ha="right")
        ax.set_xlabel("Setting")
    else:
        methods = df["method"].unique()
        values = df[metric]
        ax.bar(methods, values, label=metric)
        ax.set_xlabel("Method")

    ax.set_ylabel(metric)
    ax.set_title(f"{metric} comparison")
    ax.legend()

    fig.tight_layout()
    safe_name = metric.replace(" ", "_")
    fig.savefig(os.path.join("figures", f"{safe_name}.png"), dpi=FIGURE_DPI)
    plt.close(fig)
