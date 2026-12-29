"""Reads results.csv and generates publication-quality figures into figures/: expansions ratio heatmap, cost ratio vs weight curve, and trade-off scatter plots."""
import os
import pandas as pd
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import seaborn as sns
from parameters import LABELS, FIGURE_DPI, FIGURE_FORMAT

_RESULTS_CSV: str = 'results.csv'
_FIGURES_DIR: str = 'figures'
_HEATMAP_FIG_SIZE: tuple[int, int] = (10, 6)
_CURVE_FIG_SIZE: tuple[int, int] = (8, 5)
_SCATTER_FIG_SIZE: tuple[int, int] = (8, 5)
_COLORMAP: str = 'YlOrRd'
_REQUIRED_COLS: set[str] = {'method', 'metric', 'value'}


def _setting_to_dict(setting_str: object) -> dict[str, str]:
    """Parse 'key=value;key=value' into a dict."""
    if pd.isna(setting_str) or not setting_str:
        return {}
    result: dict[str, str] = {}
    for pair in str(setting_str).split(";"):
        if "=" in pair:
            k, v = pair.split("=", 1)
            result[k.strip()] = v.strip()
    return result


def _plot_expansions_heatmap(merged: pd.DataFrame, has_setting: bool, ext: str) -> None:
    """Heatmap of expansions ratio (WA* / Dijkstra)."""
    exp_df = merged[merged["metric"] == "expansions"].copy()
    if exp_df.empty:
        return

    exp_df["ratio"] = pd.to_numeric(exp_df["ratio"], errors="coerce")
    exp_df = exp_df.dropna(subset=["ratio"])
    exp_df = exp_df[exp_df["ratio"] != 0]
    if exp_df.empty:
        return

    if has_setting:
        settings_data = exp_df["setting"].apply(_setting_to_dict)
        exp_df["weight"] = settings_data.apply(lambda d: float(d.get("weight", 0)))
        exp_df["grid_size"] = settings_data.apply(lambda d: int(float(d.get("grid_size", 0))))
        exp_df["density"] = settings_data.apply(lambda d: float(d.get("density", 0)))

        weight_levels = sorted(exp_df["weight"].unique())
        density_levels = sorted(exp_df["density"].unique())
        grid_sizes = sorted(exp_df["grid_size"].unique())

        for gs in grid_sizes:
            fig, ax = plt.subplots(figsize=_HEATMAP_FIG_SIZE)
            subset = exp_df[exp_df["grid_size"] == gs]
            pivot_data = subset.pivot_table(
                values="ratio", index="weight", columns="density", aggfunc="mean"
            )
            pivot_data = pivot_data.reindex(index=weight_levels, columns=density_levels)
            pivot_data = pivot_data.where(pivot_data != 0).dropna(how="all").dropna(axis=1, how="all")

            if pivot_data.empty:
                plt.close(fig)
                continue

            sns.heatmap(
                pivot_data,
                annot=True,
                fmt=".2f",
                cmap=_COLORMAP,
                ax=ax,
                linewidths=0.5,
            )
            ax.set_xlabel(LABELS.get("density", "density"))
            ax.set_ylabel(LABELS.get("weight", "weight"))
            fig.tight_layout()
            path = os.path.join(_FIGURES_DIR, f"expansions_heatmap_gs{gs}.{ext}")
            fig.savefig(path, dpi=FIGURE_DPI, bbox_inches="tight")
            plt.close(fig)
    else:
        exp_df["weight"] = 1.0
        pivot_data = exp_df.pivot_table(values="ratio", index="weight", aggfunc="mean")
        pivot_data = pivot_data.where(pivot_data != 0).dropna(how="all")
        if pivot_data.empty:
            return

        fig, ax = plt.subplots(figsize=_HEATMAP_FIG_SIZE)
        sns.heatmap(
            pivot_data,
            annot=True,
            fmt=".2f",
            cmap=_COLORMAP,
            ax=ax,
            linewidths=0.5,
        )
        ax.set_ylabel(LABELS.get("weight", "weight"))
        fig.tight_layout()
        fig.savefig(
            os.path.join(_FIGURES_DIR, f"expansions_heatmap.{ext}"),
            dpi=FIGURE_DPI,
            bbox_inches="tight",
        )
        plt.close(fig)


def _plot_cost_ratio_curve(merged: pd.DataFrame, has_setting: bool, ext: str) -> None:
    """Line plot of path_cost ratio vs weight."""
    cost_df = merged[merged["metric"] == "path_cost"].copy()
    if cost_df.empty:
        return

    cost_df["ratio"] = pd.to_numeric(cost_df["ratio"], errors="coerce")
    cost_df = cost_df.dropna(subset=["ratio"])
    cost_df = cost_df[cost_df["ratio"] > 0]
    if cost_df.empty:
        return

    fig, ax = plt.subplots(figsize=_CURVE_FIG_SIZE)

    if has_setting:
        settings_data = cost_df["setting"].apply(_setting_to_dict)
        cost_df["weight"] = settings_data.apply(lambda d: float(d.get("weight", 0)))
        cost_df["setting_label"] = cost_df["setting"].apply(
            lambda s: ", ".join(f"{k}={v}" for k, v in _setting_to_dict(s).items() if k != "weight")
        )

        for setting_val, group in cost_df.groupby("setting_label"):
            group_sorted = group.sort_values("weight")
            ax.plot(
                group_sorted["weight"],
                group_sorted["ratio"],
                marker="o",
                label=setting_val,
            )

        handles, labels = ax.get_legend_handles_labels()
        if handles:
            ax.legend(title=LABELS.get("grid_size", "") + "/" + LABELS.get("density", ""), fontsize="small")
    else:
        agg = cost_df.groupby("setting")["ratio"].mean().reset_index()
        ax.plot(agg["setting"], agg["ratio"], marker="o", color="C0")

    ax.axhline(y=1.0, color="grey", linestyle="--", linewidth=0.8, alpha=0.7)
    ax.set_xlabel(LABELS.get("weight", "weight"))
    ax.set_ylabel(LABELS.get("cost_ratio", "cost_ratio"))
    fig.tight_layout()
    fig.savefig(
        os.path.join(_FIGURES_DIR, f"cost_ratio_curve.{ext}"),
        dpi=FIGURE_DPI,
        bbox_inches="tight",
    )
    plt.close(fig)


def _plot_tradeoff_scatter(merged: pd.DataFrame, has_setting: bool, ext: str) -> None:
    """Scatter: expansions ratio (x) vs cost ratio (y)."""
    exp_df = merged[merged["metric"] == "expansions"].copy()
    cost_df = merged[merged["metric"] == "path_cost"].copy()

    if exp_df.empty or cost_df.empty:
        return

    exp_df["expansions_ratio"] = pd.to_numeric(exp_df["ratio"], errors="coerce")
    cost_df["cost_ratio"] = pd.to_numeric(cost_df["ratio"], errors="coerce")

    join_keys = ["setting"] if has_setting else ["metric"]
    trade = pd.merge(exp_df, cost_df, on=join_keys, suffixes=("_exp", "_cost"))
    trade = trade.dropna(subset=["expansions_ratio", "cost_ratio"])
    trade = trade[(trade["expansions_ratio"] > 0) & (trade["cost_ratio"] > 0)]
    if trade.empty:
        return

    fig, ax = plt.subplots(figsize=_SCATTER_FIG_SIZE)

    if has_setting:
        settings_data = trade["setting"].apply(_setting_to_dict)
        trade["density"] = settings_data.apply(lambda d: float(d.get("density", 0)))

        density_levels = sorted(trade["density"].unique())
        if len(density_levels) > 1:
            for dens in density_levels:
                subset = trade[trade["density"] == dens]
                ax.scatter(
                    subset["expansions_ratio"],
                    subset["cost_ratio"],
                    label=LABELS.get("density", "density") + f"={dens}",
                    alpha=0.8,
                    edgecolors="black",
                    linewidths=0.3,
                )
            ax.legend(title=LABELS.get("density", "density"))
        else:
            ax.scatter(
                trade["expansions_ratio"],
                trade["cost_ratio"],
                alpha=0.8,
                edgecolors="black",
                linewidths=0.3,
            )
    else:
        ax.scatter(
            trade["expansions_ratio"],
            trade["cost_ratio"],
            alpha=0.8,
            edgecolors="black",
            linewidths=0.3,
        )

    # Reference lines
    ax.axhline(y=1.0, color="grey", linestyle="--", linewidth=0.8)
    ax.axvline(x=1.0, color="grey", linestyle="--", linewidth=0.8)

    # Shade the Pareto-improvement quadrant (fewer expansions, lower cost)
    xlim = ax.get_xlim()
    ylim = ax.get_ylim()
    ax.fill_between(
        [xlim[0], 1.0], [ylim[0], ylim[0]], [1.0, 1.0],
        alpha=0.08, color="green",
    )

    ax.set_xlabel(LABELS.get("expansions_ratio", "expansions_ratio"))
    ax.set_ylabel(LABELS.get("cost_ratio", "cost_ratio"))
    fig.tight_layout()
    fig.savefig(
        os.path.join(_FIGURES_DIR, f"tradeoff_scatter.{ext}"),
        dpi=FIGURE_DPI,
        bbox_inches="tight",
    )
    plt.close(fig)


def plot() -> None:
    """Read results.csv and write three publication-quality figures into figures/."""
    if not os.path.isfile(_RESULTS_CSV):
        raise FileNotFoundError(f"Results file not found: {_RESULTS_CSV}")

    df = pd.read_csv(_RESULTS_CSV)

    if df.empty or not _REQUIRED_COLS.issubset(df.columns):
        missing = _REQUIRED_COLS - set(df.columns)
        raise ValueError(f"results.csv is empty or missing required columns: {missing}")

    os.makedirs(_FIGURES_DIR, exist_ok=True)

    df_wa = df[df["method"] == "weighted_astar"].copy()
    df_dij = df[df["method"] == "dijkstra"].copy()

    if df_wa.empty or df_dij.empty:
        raise ValueError("results.csv does not contain both weighted_astar and dijkstra methods")

    has_setting = "setting" in df.columns and df["setting"].notna().any()

    # Compute ratios with dijkstra as denominator
    if has_setting:
        merged = pd.merge(
            df_wa, df_dij,
            on=["metric", "setting"],
            suffixes=("_wa", "_dij"),
        )
    else:
        merged = pd.merge(
            df_wa, df_dij,
            on=["metric"],
            suffixes=("_wa", "_dij"),
        )

    merged["ratio"] = merged["value_wa"] / merged["value_dij"]

    ext = FIGURE_FORMAT

    # ---- Figure 1: expansions_heatmap ----
    _plot_expansions_heatmap(merged, has_setting, ext)

    # ---- Figure 2: cost_ratio_curve ----
    _plot_cost_ratio_curve(merged, has_setting, ext)

    # ---- Figure 3: tradeoff_scatter ----
    _plot_tradeoff_scatter(merged, has_setting, ext)
