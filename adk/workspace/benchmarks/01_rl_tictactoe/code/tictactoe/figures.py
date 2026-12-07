"""Generates performance figures from the experiment results file."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
from pathlib import Path

_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_DPI: int = 150
_COLOR_WIN: str = "#2196F3"
_COLOR_REWARD: str = "#FF9800"
_ERRORBAR_ALPHA: float = 0.5
_GRID_ALPHA: float = 0.3
_MARGIN: float = 0.1


def generate_figures() -> None:
    """Reads results.csv from the current directory, aggregates the data, and generates performance plots for win_rate and avg_reward. Saves the resulting figures as PNG files in the figures directory. Returns None."""
    results_path = Path("results.csv")
    if not results_path.exists():
        return

    df = pd.read_csv(results_path)

    # Filter for aggregate rows where setting is empty
    aggregate_df = df[df["setting"].isna() | (df["setting"] == "")]
    
    if aggregate_df.empty:
        return

    # Separate metrics
    win_rate_df = aggregate_df[aggregate_df["metric"] == "win_rate"]
    reward_df = aggregate_df[aggregate_df["metric"] == "avg_reward"]

    if win_rate_df.empty and reward_df.empty:
        return

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    
    x_labels = []
    x_positions = []
    bar_width = _MARGIN * 2

    # Plot win_rate if available
    if not win_rate_df.empty:
        win_rate_df = win_rate_df.reset_index(drop=True)
        for i, row in win_rate_df.iterrows():
            method = row["method"]
            value = row["value"]
            std = row["std_dev"] if pd.notna(row["std_dev"]) else 0.0
            
            x_pos = len(x_labels)
            x_labels.append(method)
            x_positions.append(x_pos)
            
            ax.bar(
                x_pos - bar_width / 2, 
                value, 
                bar_width, 
                yerr=std if std > 0 else None, 
                label="Win Rate" if i == 0 else None,
                color=_COLOR_WIN, 
                alpha=_ERRORBAR_ALPHA,
                edgecolor="black",
                linewidth=0.5
            )
            
            if std > 0:
                ax.errorbar(
                    x_pos - bar_width / 2, 
                    value,
                    yerr=std,
                    fmt='none',
                    ecolor='black',
                    elinewidth=1,
                    capsize=3
                )

    # Plot avg_reward if available
    if not reward_df.empty:
        reward_df = reward_df.reset_index(drop=True)
        for i, row in reward_df.iterrows():
            method = row["method"]
            value = row["value"]
            std = row["std_dev"] if pd.notna(row["std_dev"]) else 0.0
            
            x_pos = len(x_labels) if not win_rate_df.empty else 0
            # We need to align positions if we are plotting side-by-side
            # If only reward is present, use position 0
            # If both, use the same index as win_rate for that method
            if not win_rate_df.empty:
                # Find the index of this method in win_rate_df
                matching_idx = win_rate_df[win_rate_df["method"] == method].index
                if not matching_idx.empty:
                    x_pos = matching_idx[0]
                else:
                    x_pos = len(x_labels) - 1 # Fallback
            else:
                x_pos = 0
                if method not in x_labels:
                    x_labels.append(method)
            
            ax.bar(
                x_pos + bar_width / 2, 
                value, 
                bar_width, 
                yerr=std if std > 0 else None, 
                label="Avg Reward" if i == 0 else None,
                color=_COLOR_REWARD,
                alpha=_ERRORBAR_ALPHA,
                edgecolor="black",
                linewidth=0.5
            )
            
            if std > 0:
                ax.errorbar(
                    x_pos + bar_width / 2,
                    value,
                    yerr=std,
                    fmt='none',
                    ecolor='black',
                    elinewidth=1,
                    capsize=3
                )

    ax.set_xticks(x_positions if x_positions else range(len(x_labels)))
    ax.set_xticklabels(x_labels, rotation=45, ha='right')
    ax.set_ylabel("Value")
    ax.set_title("Q-Learning Agent Performance in Tic-Tac-Toe")
    ax.legend()
    ax.grid(True, alpha=_GRID_ALPHA, linestyle='--')

    plt.tight_layout()
    
    output_dir = Path("figures")
    output_dir.mkdir(exist_ok=True)
    output_path = output_dir / "performance.png"
    plt.savefig(output_path, dpi=_DPI)
    plt.close(fig)
