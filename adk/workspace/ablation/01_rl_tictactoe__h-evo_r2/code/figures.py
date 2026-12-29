"""Reads results.csv from the workspace root and produces all thesis figures into the figures/ directory."""
import os

import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

from parameters import LABELS

_FIGURES_DIR = "figures"
FIGURE_DPI = 150


def _parse_setting(setting: str) -> dict:
    """Parse a 'key=value;key=value' setting string into a dict."""
    if not isinstance(setting, str) or not setting.strip():
        return {}
    result = {}
    for pair in setting.split(";"):
        pair = pair.strip()
        if "=" in pair:
            k, v = pair.split("=", 1)
            result[k.strip()] = v.strip()
    return result


def _save_fig(fig, name: str) -> None:
    """Save a matplotlib figure as PNG and close it."""
    path = os.path.join(_FIGURES_DIR, name)
    fig.savefig(path, dpi=FIGURE_DPI, bbox_inches="tight")
    plt.close(fig)
    print(f"Saved figure: {path}")


def make_figures() -> None:
    """Read results.csv and produce all thesis figures into figures/."""
    sns.set_theme()

    if not os.path.isfile("results.csv"):
        raise FileNotFoundError("results.csv not found in the current working directory.")

    df = pd.read_csv("results.csv")
    if df.empty:
        raise ValueError("results.csv is empty.")

    os.makedirs(_FIGURES_DIR, exist_ok=True)

    # --- Figure 1: win_rate_comparison.png ---
    df_wr = df[(df["metric"] == "win_rate") & (df["setting"].isna())]
    if df_wr.empty:
        print("Warning: no aggregate win_rate data found; skipping win_rate_comparison.png")
    else:
        fig, ax = plt.subplots()
        methods = df_wr["method"].unique()
        x = np.arange(len(methods))
        vals = [df_wr.loc[df_wr["method"] == m, "value"].mean() for m in methods]
        errs = [df_wr.loc[df_wr["method"] == m, "std_dev"].mean() if "std_dev" in df_wr.columns else 0 for m in methods]
        ax.bar(x, vals, yerr=errs, capsize=5)
        ax.set_xticks(x)
        ax.set_xticklabels([LABELS.get(m, m.replace("_", " ")) for m in methods])
        ax.set_ylabel(LABELS.get("win_rate", "Win Rate"))
        ax.set_xlabel(LABELS.get("method", "Method"))
        fig.tight_layout()
        _save_fig(fig, "win_rate_comparison.png")

    # --- Figure 2: per-hyperparameter win_rate bar charts (grouped by method) ---
    df_ps = df[(df["metric"] == "win_rate") & (df["setting"].notna())]
    if df_ps.empty:
        print("Warning: no per-setting win_rate data; skipping hyperparameter bar charts.")
    else:
        df_ps = df_ps.copy()
        df_ps["_alpha"] = df_ps["setting"].apply(lambda s: _parse_setting(s).get("alpha", np.nan))
        df_ps["_gamma"] = df_ps["setting"].apply(lambda s: _parse_setting(s).get("gamma", np.nan))
        df_ps["_epsilon"] = df_ps["setting"].apply(lambda s: _parse_setting(s).get("epsilon", np.nan))

        for param, fname, label_key in [
            ("_alpha", "win_rate_by_alpha.png", "alpha"),
            ("_gamma", "win_rate_by_gamma.png", "gamma"),
            ("_epsilon", "win_rate_by_epsilon.png", "epsilon"),
        ]:
            sub = df_ps.dropna(subset=[param])
            if sub.empty:
                print(f"Warning: no data for {param}; skipping {fname}")
                continue
            levels = sorted(sub[param].unique())
            methods = sorted(sub["method"].unique())
            x = np.arange(len(levels))
            width = 0.8 / max(len(methods), 1)
            fig, ax = plt.subplots()
            for i, method in enumerate(methods):
                m_sub = sub[sub["method"] == method]
                grouped = m_sub.groupby(param)["value"]
                means = [grouped.get_group(l).mean() if l in grouped.groups else 0.0 for l in levels]
                stds = [grouped.get_group(l).std() if l in grouped.groups and len(grouped.get_group(l)) > 1 else 0.0 for l in levels]
                offset = (i - len(methods) / 2 + 0.5) * width
                ax.bar(x + offset, means, width, label=LABELS.get(method, method.replace("_", " ")), yerr=stds, capsize=3)
            ax.set_xticks(x)
            ax.set_xticklabels([str(l) for l in levels])
            ax.set_xlabel(LABELS.get(label_key, label_key.replace("_", " ").capitalize()))
            ax.set_ylabel(LABELS.get("win_rate", "Win Rate"))
            if len(methods) > 1:
                ax.legend()
            fig.tight_layout()
            _save_fig(fig, fname)

    # --- Figure 5: convergence_heatmap.png ---
    df_conv = df[(df["metric"] == "convergence_episode") & (df["method"] == "q_learning") & (df["setting"].notna())]
    if df_conv.empty:
        print("Warning: no convergence_episode data for q_learning; skipping convergence_heatmap.png")
    else:
        df_conv = df_conv.copy()
        df_conv["_gamma"] = df_conv["setting"].apply(lambda s: _parse_setting(s).get("gamma", np.nan))
        df_conv["_epsilon"] = df_conv["setting"].apply(lambda s: _parse_setting(s).get("epsilon", np.nan))
        df_conv = df_conv.dropna(subset=["_gamma", "_epsilon"])
        if df_conv.empty:
            print("Warning: no gamma/epsilon convergence data; skipping convergence_heatmap.png")
        else:
            pivot = df_conv.pivot_table(values="value", index="_gamma", columns="_epsilon", aggfunc="mean")
            fig, ax = plt.subplots()
            sns.heatmap(pivot, annot=True, fmt=".1f", cmap="YlGnBu", ax=ax)
            ax.set_xlabel(LABELS.get("epsilon", "Epsilon"))
            ax.set_ylabel(LABELS.get("gamma", "Gamma"))
            fig.tight_layout()
            _save_fig(fig, "convergence_heatmap.png")

    # --- Figure 6: avg_reward_comparison.png ---
    df_ar = df[(df["metric"] == "avg_reward") & (df["setting"].isna())]
    if df_ar.empty:
        print("Warning: no aggregate avg_reward data found; skipping avg_reward_comparison.png")
    else:
        fig, ax = plt.subplots()
        methods = df_ar["method"].unique()
        x = np.arange(len(methods))
        vals = [df_ar.loc[df_ar["method"] == m, "value"].mean() for m in methods]
        errs = [df_ar.loc[df_ar["method"] == m, "std_dev"].mean() if "std_dev" in df_ar.columns else 0 for m in methods]
        ax.bar(x, vals, yerr=errs, capsize=5)
        ax.set_xticks(x)
        ax.set_xticklabels([LABELS.get(m, m.replace("_", " ")) for m in methods])
        ax.set_ylabel(LABELS.get("avg_reward", "Avg Reward"))
        ax.set_xlabel(LABELS.get("method", "Method"))
        fig.tight_layout()
        _save_fig(fig, "avg_reward_comparison.png")
