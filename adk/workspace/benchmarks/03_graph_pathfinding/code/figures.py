"""Generates comparative visualizations of node expansions and sub-optimality from the experimental results for the IEEE paper."""

from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

RESULTS_FILE: str = 'results.csv'
FIGURES_DIR: str = 'figures'

# Styling constants (private, for figures module)
_FIG_WIDTH_INCHES: int = 8
_FIG_HEIGHT_INCHES: int = 5
_FIG_DPI: int = 150
_FONT_SIZE_LABELS: int = 12
_FONT_SIZE_TITLE: int = 14
_FONT_SIZE_TICKS: int = 10
_COLOR_ALGOS: dict[str, str] = {
    "dijkstra": "#1f77b4",
    "a_star_w1": "#ff7f0e",
    "a_star_w1.5": "#d62728",
    "a_star_w2": "#2ca02c",
}
_HATCH_PATTERN: str = "//"
_BAR_CAP_SIZE: int = 5
_BAR_ALPHA: float = 0.7
_BAR_LINE_WIDTH: float = 1.5
_TICK_ROTATION: int = 45
_GRID_ALPHA: float = 0.7
_GROUPED_BAR_ALPHA: float = 0.8
_GROUPED_BAR_LINE_WIDTH: float = 0.8
_BAR_WIDTH_RATIO: float = 0.8
_HALF_DIVISOR: float = 2.0


def _parse_settings(setting: str) -> tuple[str, float]:
    """Parses a settings string like 'size=32;density=0.2' into ('size', 32.0)."""
    if not setting or setting == '':
        return ("", 0.0)
    first_part = setting.split(";")[0]
    if "=" not in first_part:
        return ("", 0.0)
    key, value_str = first_part.split("=", 1)
    try:
        return (key.strip(), float(value_str))
    except ValueError:
        return (key.strip(), 0.0)


def _group_data_by_method_and_setting(df: pd.DataFrame) -> pd.DataFrame:
    """Groups results by method and setting, computing mean and count."""
    if df.empty:
        return pd.DataFrame(columns=["method", "setting", "value_mean", "n_runs"])
    
    # Filter for aggregate rows (empty setting) vs specific setting rows
    # We need specific setting rows for the bar chart
    # The 'setting' column might be NaN or ''
    df = df.copy()
    df["setting"] = df["setting"].fillna("")
    
    # Select rows that have a specific setting (not empty)
    specific_df = df[df["setting"] != ""]
    
    if specific_df.empty:
        # If no specific settings, just group by method for aggregate
        grouped = df.groupby("method").agg(
            value_mean=("value", "mean"),
            n_runs=("value", "count")
        ).reset_index()
        grouped["setting"] = ""
        return grouped
    
    # Parse the first setting key for x-axis labeling
    setting_info = specific_df["setting"].apply(_parse_settings)
    specific_df["setting_key"] = setting_info.apply(lambda x: x[0])
    specific_df["setting_val"] = setting_info.apply(lambda x: x[1])
    
    # Determine the primary setting key to use (most common or first)
    primary_key = specific_df["setting_key"].mode()[0] if not specific_df["setting_key"].empty else "size"
    
    # Filter to rows with this primary key if multiple keys exist, otherwise use all
    # For simplicity in the plot, we assume one primary varying condition or group by the first one
    primary_df = specific_df[specific_df["setting_key"] == primary_key]
    
    if primary_df.empty:
         primary_df = specific_df
         primary_key = "setting"

    grouped = primary_df.groupby(["method", "setting_val"]).agg(
        value_mean=("value", "mean"),
        n_runs=("value", "count")
    ).reset_index()
    
    grouped["setting"] = primary_key
    return grouped


def _make_expanded_nodes_plot(df: pd.DataFrame) -> None:
    """Creates a bar chart comparing expanded_nodes per method across settings."""
    metric_df = df[df["metric"] == "expanded_nodes"].copy()
    if metric_df.empty:
        return

    grouped = _group_data_by_method_and_setting(metric_df)
    if grouped.empty:
        return

    # Determine unique methods and setting values
    methods = sorted(grouped["method"].unique())
    setting_vals = sorted(grouped["setting_val"].unique())
    
    if not setting_vals or len(setting_vals) == 1 and setting_vals[0] == 0.0:
        # If only aggregate or no setting variation, do simple bar chart
        agg_df = metric_df[metric_df["setting"] == ""].groupby("method").agg(
            value_mean=("value", "mean"),
            std=("value", "std"),
            n_runs=("value", "count")
        ).reset_index()
        
        if agg_df.empty:
            # Fallback: no empty setting rows, use all
            agg_df = metric_df.groupby("method").agg(
                value_mean=("value", "mean"),
                std=("value", "std"),
                n_runs=("value", "count")
            ).reset_index()
            
        if agg_df.empty:
            return

        methods = agg_df["method"].tolist()
        means = agg_df["value_mean"].tolist()
        stds = agg_df["std"].tolist()
        
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH_INCHES, _FIG_HEIGHT_INCHES))
        x_pos = range(len(methods))
        colors = [_COLOR_ALGOS.get(m, "#7f7f7f") for m in methods]
        
        bars = ax.bar(x_pos, means, yerr=stds, capsize=_BAR_CAP_SIZE, color=colors, alpha=_BAR_ALPHA, edgecolor="black", linewidth=_BAR_LINE_WIDTH)
        
        ax.set_xticks(x_pos)
        ax.set_xticklabels(methods, rotation=_TICK_ROTATION, ha="right", fontsize=_FONT_SIZE_TICKS)
        ax.set_ylabel("Mean Expanded Nodes", fontsize=_FONT_SIZE_LABELS)
        ax.set_title("Comparison of Expanded Nodes (Aggregate)", fontsize=_FONT_SIZE_TITLE)
        ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)
        
        plt.tight_layout()
        fig.savefig(Path(FIGURES_DIR) / "expanded_nodes_compare.png", dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)
        return

    # Grouped Bar Chart by Setting
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH_INCHES, _FIG_HEIGHT_INCHES))
    
    n_methods = len(methods)
    width = _BAR_WIDTH_RATIO / n_methods
    x_pos = range(len(setting_vals))
    
    for i, method in enumerate(methods):
        method_data = grouped[grouped["method"] == method]
        # Ensure order matches setting_vals
        values = [0.0] * len(setting_vals)
        for sv in setting_vals:
            row = method_data[method_data["setting_val"] == sv]
            if not row.empty:
                values[setting_vals.index(sv)] = row["value_mean"].values[0]
        
        offset = (i - (n_methods - 1) / _HALF_DIVISOR) * width
        color = _COLOR_ALGOS.get(method, "#7f7f7f")
        ax.bar([x + offset for x in x_pos], values, width, label=method, color=color, alpha=_GROUPED_BAR_ALPHA, edgecolor="black", linewidth=_GROUPED_BAR_LINE_WIDTH)

    ax.set_xticks(x_pos)
    ax.set_xticklabels([f"{sv:g}" for sv in setting_vals], fontsize=_FONT_SIZE_TICKS)
    ax.set_xlabel("Grid Size / Setting Value", fontsize=_FONT_SIZE_LABELS)
    ax.set_ylabel("Mean Expanded Nodes", fontsize=_FONT_SIZE_LABELS)
    ax.set_title("Expanded Nodes by Method and Grid Setting", fontsize=_FONT_SIZE_TITLE)
    ax.legend(fontsize=_FONT_SIZE_TICKS, loc='upper left')
    ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)

    plt.tight_layout()
    fig.savefig(Path(FIGURES_DIR) / "expanded_nodes_compare.png", dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)


def _make_suboptimality_plot(df: pd.DataFrame) -> None:
    """Creates a bar chart comparing suboptimality per method across settings."""
    metric_df = df[df["metric"] == "suboptimality"].copy()
    if metric_df.empty:
        return

    grouped = _group_data_by_method_and_setting(metric_df)
    if grouped.empty:
        return

    methods = sorted(grouped["method"].unique())
    setting_vals = sorted(grouped["setting_val"].unique())
    
    if not setting_vals or len(setting_vals) == 1 and setting_vals[0] == 0.0:
        # Aggregate view
        agg_df = metric_df[metric_df["setting"] == ""].groupby("method").agg(
            value_mean=("value", "mean"),
            std=("value", "std"),
            n_runs=("value", "count")
        ).reset_index()
        
        if agg_df.empty:
            agg_df = metric_df.groupby("method").agg(
                value_mean=("value", "mean"),
                std=("value", "std"),
                n_runs=("value", "count")
            ).reset_index()

        if agg_df.empty:
            return

        methods = agg_df["method"].tolist()
        means = agg_df["value_mean"].tolist()
        stds = agg_df["std"].tolist()
        
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH_INCHES, _FIG_HEIGHT_INCHES))
        x_pos = range(len(methods))
        colors = [_COLOR_ALGOS.get(m, "#7f7f7f") for m in methods]
        
        # Error bars for zero std can look odd, use min positive or 0
        yerr = [s if s > 0 else 0.0 for s in stds]
        
        ax.bar(x_pos, means, yerr=yerr, capsize=_BAR_CAP_SIZE, color=colors, alpha=_BAR_ALPHA, edgecolor="black", linewidth=_BAR_LINE_WIDTH)
        
        ax.set_xticks(x_pos)
        ax.set_xticklabels(methods, rotation=_TICK_ROTATION, ha="right", fontsize=_FONT_SIZE_TICKS)
        ax.set_ylabel("Mean Suboptimality", fontsize=_FONT_SIZE_LABELS)
        ax.set_title("Comparison of Sub-optimality (Aggregate)", fontsize=_FONT_SIZE_TITLE)
        ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)
        
        plt.tight_layout()
        fig.savefig(Path(FIGURES_DIR) / "suboptimality_compare.png", dpi=_FIG_DPI, bbox_inches='tight')
        plt.close(fig)
        return

    # Grouped Bar Chart by Setting
    fig, ax = plt.subplots(figsize=(_FIG_WIDTH_INCHES, _FIG_HEIGHT_INCHES))
    
    n_methods = len(methods)
    width = _BAR_WIDTH_RATIO / n_methods
    x_pos = range(len(setting_vals))
    
    for i, method in enumerate(methods):
        method_data = grouped[grouped["method"] == method]
        values = [0.0] * len(setting_vals)
        for sv in setting_vals:
            row = method_data[method_data["setting_val"] == sv]
            if not row.empty:
                values[setting_vals.index(sv)] = row["value_mean"].values[0]
        
        offset = (i - (n_methods - 1) / _HALF_DIVISOR) * width
        color = _COLOR_ALGOS.get(method, "#7f7f7f")
        ax.bar([x + offset for x in x_pos], values, width, label=method, color=color, alpha=_GROUPED_BAR_ALPHA, edgecolor="black", linewidth=_GROUPED_BAR_LINE_WIDTH)

    ax.set_xticks(x_pos)
    ax.set_xticklabels([f"{sv:g}" for sv in setting_vals], fontsize=_FONT_SIZE_TICKS)
    ax.set_xlabel("Grid Size / Setting Value", fontsize=_FONT_SIZE_LABELS)
    ax.set_ylabel("Mean Suboptimality", fontsize=_FONT_SIZE_LABELS)
    ax.set_title("Sub-optimality by Method and Grid Setting", fontsize=_FONT_SIZE_TITLE)
    ax.legend(fontsize=_FONT_SIZE_TICKS, loc='upper left')
    ax.grid(axis='y', linestyle='--', alpha=_GRID_ALPHA)

    plt.tight_layout()
    fig.savefig(Path(FIGURES_DIR) / "suboptimality_compare.png", dpi=_FIG_DPI, bbox_inches='tight')
    plt.close(fig)


def make_figures() -> None:
    """Reads the experiment results from 'results.csv' and generates two visualizations into the 'figures' directory: one comparing expanded_nodes across methods and settings, and one comparing suboptimality across methods and settings. Returns None."""
    Path(FIGURES_DIR).mkdir(parents=True, exist_ok=True)
    
    if not Path(RESULTS_FILE).exists():
        print(f"Warning: {RESULTS_FILE} not found. No figures generated.")
        return

    try:
        df = pd.read_csv(RESULTS_FILE)
    except Exception as e:
        print(f"Error reading {RESULTS_FILE}: {e}")
        return

    if df.empty:
        print(f"Warning: {RESULTS_FILE} is empty.")
        return

    _make_expanded_nodes_plot(df)
    _make_suboptimality_plot(df)
    print("Figures generated successfully in", FIGURES_DIR)
