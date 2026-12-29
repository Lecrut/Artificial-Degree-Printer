"""Read results.csv produced by the experiment and generate all thesis figures: expansion ratio vs weight W and path cost ratio vs weight W, grouped by grid size and obstacle density."""
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from pathlib import Path
from academic_blueprint import LABELS, RESULTS_PATH, FIGURE_DPI, SUBOPTIMALITY_THRESHOLD

_FIG_DIR: str = "figures"


def _parse_setting(s: str) -> dict[str, str]:
    """Parse a semicolon-delimited setting string into a dict."""
    if not s or (isinstance(s, float) and np.isnan(s)):
        return {}
    return dict(item.split("=", 1) for item in str(s).split(";") if "=" in item)


def _prepare_df(df: pd.DataFrame) -> pd.DataFrame:
    """Expand the setting column into grid_size, density, weight columns."""
    df = df.copy()
    if "setting" in df.columns:
        settings = df["setting"].apply(_parse_setting)
        for key in ["grid_size", "density", "weight"]:
            df[key] = settings.apply(lambda d, k=key: d.get(k, ""))
    else:
        for key in ["grid_size", "density", "weight"]:
            df[key] = ""
    return df


def _plot_expansion_vs_weight(df: pd.DataFrame, fig_dir: Path) -> None:
    """Create expansion ratio vs weight subplot figure."""
    sub = df[(df["metric"] == "expansion_ratio") & (df["setting"].astype(str) != "")].copy()
    if sub.empty:
        return

    sub["grid_size"] = pd.to_numeric(sub["grid_size"], errors="coerce")
    sub["density"] = pd.to_numeric(sub["density"], errors="coerce")
    sub["weight"] = pd.to_numeric(sub["weight"], errors="coerce")
    sub = sub.dropna(subset=["grid_size", "density", "weight"])
    if sub.empty:
        return

    has_std = "std_dev" in sub.columns and sub["std_dev"].notna().any()

    groups = sub.groupby(["grid_size", "density"])
    n_groups = groups.ngroups
    if n_groups == 0:
        return

    ncols = min(3, n_groups)
    nrows = int(np.ceil(n_groups / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(5 * ncols, 4 * nrows), squeeze=False)
    axes_flat = axes.flatten()

    w_label = LABELS.get("weight", "weight")
    y_label = LABELS.get("expansion_ratio", "expansion_ratio")
    gs_lbl = LABELS.get("grid_size", "grid_size")
    dens_lbl = LABELS.get("density", "density")

    for idx, ((gs, dens), group) in enumerate(groups):
        ax = axes_flat[idx]
        agg = group.groupby("weight")["value"].agg(["mean", "std"])
        weights = agg.index.values
        means = agg["mean"].values

        nonzero = means[np.abs(means) > 0]
        if nonzero.size == 0:
            continue

        ax.plot(weights, means, marker="o")

        if has_std:
            group_std = group.groupby("weight")["std_dev"].mean()
            group_std = group_std.reindex(weights)
            std_vals = group_std.values.astype(float)
            valid = ~np.isnan(std_vals)
            if valid.any():
                ax.errorbar(
                    weights[valid], means[valid],
                    yerr=std_vals[valid], capsize=3
                )

        ax.set_xlabel(w_label)
        ax.set_ylabel(y_label)
        ax.set_title(f"{gs_lbl}={int(gs)}, {dens_lbl}={dens}")

    for idx in range(n_groups, len(axes_flat)):
        axes_flat[idx].set_visible(False)

    plt.tight_layout()
    fig.savefig(fig_dir / "expansion_ratio_vs_weight.png", dpi=FIGURE_DPI, bbox_inches="tight")
    plt.close(fig)


def _plot_cost_ratio_vs_weight(df: pd.DataFrame, fig_dir: Path) -> None:
    """Create path cost ratio vs weight subplot figure with suboptimality threshold line."""
    sub = df[(df["metric"] == "path_cost_ratio") & (df["setting"].astype(str) != "")].copy()
    if sub.empty:
        return

    sub["grid_size"] = pd.to_numeric(sub["grid_size"], errors="coerce")
    sub["density"] = pd.to_numeric(sub["density"], errors="coerce")
    sub["weight"] = pd.to_numeric(sub["weight"], errors="coerce")
    sub = sub.dropna(subset=["grid_size", "density", "weight"])
    if sub.empty:
        return

    has_std = "std_dev" in sub.columns and sub["std_dev"].notna().any()

    groups = sub.groupby(["grid_size", "density"])
    n_groups = groups.ngroups
    if n_groups == 0:
        return

    ncols = min(3, n_groups)
    nrows = int(np.ceil(n_groups / ncols))
    fig, axes = plt.subplots(nrows, ncols, figsize=(5 * ncols, 4 * nrows), squeeze=False)
    axes_flat = axes.flatten()

    w_label = LABELS.get("weight", "weight")
    y_label = LABELS.get("path_cost_ratio", "path_cost_ratio")
    gs_lbl = LABELS.get("grid_size", "grid_size")
    dens_lbl = LABELS.get("density", "density")

    for idx, ((gs, dens), group) in enumerate(groups):
        ax = axes_flat[idx]
        agg = group.groupby("weight")["value"].agg(["mean", "std"])
        weights = agg.index.values
        means = agg["mean"].values

        nonzero = means[np.abs(means) > 0]
        if nonzero.size == 0:
            continue

        ax.plot(weights, means, marker="o")

        if has_std:
            group_std = group.groupby("weight")["std_dev"].mean()
            group_std = group_std.reindex(weights)
            std_vals = group_std.values.astype(float)
            valid = ~np.isnan(std_vals)
            if valid.any():
                ax.errorbar(
                    weights[valid], means[valid],
                    yerr=std_vals[valid], capsize=3
                )

        ax.axhline(y=SUBOPTIMALITY_THRESHOLD, color="red", linestyle="--", linewidth=1.0)

        ax.set_xlabel(w_label)
        ax.set_ylabel(y_label)
        ax.set_title(f"{gs_lbl}={int(gs)}, {dens_lbl}={dens}")

    for idx in range(n_groups, len(axes_flat)):
        axes_flat[idx].set_visible(False)

    plt.tight_layout()
    fig.savefig(fig_dir / "path_cost_ratio_vs_weight.png", dpi=FIGURE_DPI, bbox_inches="tight")
    plt.close(fig)


def _plot_expansion_summary(df: pd.DataFrame, fig_dir: Path) -> None:
    """Create a box-plot summary of expansion_ratio across weight levels."""
    sub = df[(df["metric"] == "expansion_ratio") & (df["setting"].astype(str) != "")].copy()
    if sub.empty:
        return

    sub["weight"] = pd.to_numeric(sub["weight"], errors="coerce")
    sub = sub.dropna(subset=["weight"])
    if sub.empty:
        return

    methods = sorted(sub["method"].unique())
    weights = sorted(sub["weight"].unique())

    data: list[np.ndarray] = []
    tick_labels: list[str] = []
    method_indices: list[int] = []

    for method in methods:
        for w in weights:
            vals = sub[(sub["method"] == method) & (sub["weight"] == w)]["value"].dropna()
            vals = vals[vals != 0]
            if len(vals) == 0:
                continue
            data.append(vals.values)
            w_lbl = LABELS.get("weight", "weight")
            tick_labels.append(f"{LABELS.get(method, method)}\n{w_lbl}={w}")
            method_indices.append(methods.index(method))

    if not data:
        return

    positions = list(range(1, len(data) + 1))
    fig, ax = plt.subplots(figsize=(max(6, len(data) * 1.5), 4))
    bp = ax.boxplot(data, positions=positions, patch_artist=True)

    colors = plt.cm.Set2(np.linspace(0, 1, max(len(methods), 2)))
    for i, method_idx in enumerate(method_indices):
        bp["boxes"][i].set_facecolor(colors[method_idx])

    ax.set_xticks(positions)
    ax.set_xticklabels(tick_labels, rotation=45, ha="right", fontsize=8)

    y_label = LABELS.get("expansion_ratio", "expansion_ratio")
    ax.set_ylabel(y_label)

    handles = [plt.Rectangle((0, 0), 1, 1, fc=colors[methods.index(m)]) for m in methods]
    handle_labels = [LABELS.get(m, m) for m in methods]
    ax.legend(handles, handle_labels, loc="best")

    plt.tight_layout()
    fig.savefig(fig_dir / "expansion_ratio_summary.png", dpi=FIGURE_DPI, bbox_inches="tight")
    plt.close(fig)


def create_figures() -> None:
    """Read results.csv and produce all thesis figures into the figures/ directory."""
    csv_path = Path(RESULTS_PATH)
    if not csv_path.exists():
        raise FileNotFoundError(f"Results file not found: {csv_path}")

    df = pd.read_csv(csv_path)
    df = _prepare_df(df)

    fig_dir = Path(_FIG_DIR)
    fig_dir.mkdir(parents=True, exist_ok=True)

    _plot_expansion_vs_weight(df, fig_dir)
    _plot_cost_ratio_vs_weight(df, fig_dir)
    _plot_expansion_summary(df, fig_dir)
