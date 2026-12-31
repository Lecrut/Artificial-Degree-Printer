"""Generowanie wykresów z results.csv: rozkład F1 wg metody, wpływ rozmiaru komitetu, wpływ rozkładu anomalii, stabilność między powtórzeniami."""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import os
from parameters import LABELS, ZSCORE_THRESHOLD

_FIG_WIDTH: float = 8.0
_FIG_HEIGHT: float = 5.0
_DPI: int = 150
_FIGURES_DIR: str = "figures"
_RESULTS_FILE: str = "results.csv"
_F1_METRIC: str = "f1_score"


def _label(name: str) -> str:
    """Return the thesis-language label for *name*, falling back to a human-readable form."""
    return LABELS.get(name, name.replace("_", " "))


def _method_label(method: str) -> str:
    """Return the display label for a method identifier."""
    return _label(method)


def create_figures() -> None:
    """Czyta results.csv z katalogu roboczego, filtruje wiersze agregatowe (puste setting), generuje cztery wykresy PNG zapisywane do katalogu figures/ (tworzonego jeśli nie istnieje): f1_by_method.png, subspace_size_effect.png, anomaly_type_effect.png, stability_comparison.png. Zwraca None. Przy braku results.csv lub braku wymaganych danych dla danego wykresu ten wykres jest pomijany (komunikat na stdout), pozostałe są generowane."""
    if not os.path.exists(_RESULTS_FILE):
        print(f"Pominięto wszystkie wykresy: {_RESULTS_FILE} nie istnieje.")
        return

    try:
        df = pd.read_csv(_RESULTS_FILE)
    except Exception as exc:
        print(f"Pominięto wszystkie wykresy: błąd odczytu {_RESULTS_FILE}: {exc}")
        return

    required_cols = {"method", "metric", "value", "setting"}
    if not required_cols.issubset(df.columns):
        print(f"Pominięto wszystkie wykresy: brak kolumn {required_cols - set(df.columns)}.")
        return

    df["setting"] = df["setting"].fillna("")
    os.makedirs(_FIGURES_DIR, exist_ok=True)

    _plot_f1_by_method(df)
    _plot_subspace_size_effect(df)
    _plot_anomaly_type_effect(df)
    _plot_stability_comparison(df)


def _parse_setting(setting_str: str) -> dict[str, str]:
    """Parse a semicolon-joined key=value setting string into a dict."""
    result: dict[str, str] = {}
    if not setting_str or pd.isna(setting_str):
        return result
    for part in str(setting_str).split(";"):
        part = part.strip()
        if "=" in part:
            k, v = part.split("=", 1)
            result[k.strip()] = v.strip()
    return result


def _plot_f1_by_method(df: pd.DataFrame) -> None:
    """Generate f1_by_method.png — barplot of F1 across methods with std_dev error bars."""
    f1_df = df[df["metric"] == _F1_METRIC].copy()
    if f1_df.empty:
        print("Pominięto f1_by_method.png: brak danych f1_score.")
        return

    methods = f1_df["method"].unique()
    if len(methods) < 1:
        print("Pominięto f1_by_method.png: brak metod.")
        return

    if f1_df["value"].sum() == 0:
        print("Pominięto f1_by_method.png: wszystkie wartości F1 wynoszą zero.")
        return

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))

    if "std_dev" in f1_df.columns:
        sns.barplot(
            data=f1_df,
            x=f1_df["method"].map(_method_label),
            y="value",
            errorbar=("sd", 1),
            ax=ax,
        )
    else:
        sns.barplot(
            data=f1_df,
            x=f1_df["method"].map(_method_label),
            y="value",
            ax=ax,
        )

    ax.set_ylabel(_label(_F1_METRIC))
    ax.set_xlabel("")
    ax.set_ylim(0, max(1.0, f1_df["value"].max() * 1.1))

    fig.tight_layout()
    path = os.path.join(_FIGURES_DIR, "f1_by_method.png")
    fig.savefig(path, dpi=_DPI, bbox_inches="tight")
    plt.close(fig)


def _plot_subspace_size_effect(df: pd.DataFrame) -> None:
    """Generate subspace_size_effect.png — F1 vs n_subspaces for each method."""
    f1_df = df[df["metric"] == _F1_METRIC].copy()
    if f1_df.empty:
        print("Pominięto subspace_size_effect.png: brak danych f1_score.")
        return

    parsed = f1_df["setting"].apply(_parse_setting)
    f1_df["n_subspaces"] = parsed.apply(lambda d: d.get("n_subspaces", None))
    has_ns = f1_df.dropna(subset=["n_subspaces"])
    if has_ns.empty:
        print("Pominięto subspace_size_effect.png: brak danych n_subspaces w setting.")
        return

    has_ns = has_ns.copy()
    has_ns["n_subspaces"] = has_ns["n_subspaces"].astype(int)

    if has_ns["value"].sum() == 0:
        print("Pominięto subspace_size_effect.png: wszystkie wartości F1 wynoszą zero.")
        return

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))

    for method in has_ns["method"].unique():
        subset = has_ns[has_ns["method"] == method]
        grouped = subset.groupby("n_subspaces")["value"].mean().reset_index()
        if grouped.empty or grouped["value"].sum() == 0:
            continue
        ax.plot(
            grouped["n_subspaces"],
            grouped["value"],
            marker="o",
            label=_method_label(method),
        )

    if not ax.get_legend_handles_labels()[0]:
        plt.close(fig)
        print("Pominięto subspace_size_effect.png: brak niezerowych danych do narysowania.")
        return

    ax.set_xlabel(_label("n_subspaces"))
    ax.set_ylabel(_label(_F1_METRIC))
    ax.legend()
    ax.set_ylim(0, max(1.0, has_ns["value"].max() * 1.1))

    fig.tight_layout()
    path = os.path.join(_FIGURES_DIR, "subspace_size_effect.png")
    fig.savefig(path, dpi=_DPI, bbox_inches="tight")
    plt.close(fig)


def _plot_anomaly_type_effect(df: pd.DataFrame) -> None:
    """Generate anomaly_type_effect.png — F1 by anomaly type or anomaly ratio setting."""
    f1_df = df[df["metric"] == _F1_METRIC].copy()
    if f1_df.empty:
        print("Pominięto anomaly_type_effect.png: brak danych f1_score.")
        return

    parsed = f1_df["setting"].apply(_parse_setting)
    f1_df["anomaly_type"] = parsed.apply(lambda d: d.get("anomaly_type", None))
    has_at = f1_df.dropna(subset=["anomaly_type"])

    if has_at.empty:
        f1_df["anomaly_ratio"] = parsed.apply(lambda d: d.get("anomaly_ratio", None))
        has_ar = f1_df.dropna(subset=["anomaly_ratio"])
        if has_ar.empty:
            print("Pominięto anomaly_type_effect.png: brak danych anomaly_type lub anomaly_ratio w setting.")
            return
        has_ar = has_ar.copy()
        has_ar["anomaly_ratio"] = has_ar["anomaly_ratio"].astype(float)
        if has_ar["value"].sum() == 0:
            print("Pominięto anomaly_type_effect.png: wszystkie wartości F1 wynoszą zero.")
            return
        fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
        for method in has_ar["method"].unique():
            subset = has_ar[has_ar["method"] == method]
            grouped = subset.groupby("anomaly_ratio")["value"].mean().reset_index()
            if grouped.empty or grouped["value"].sum() == 0:
                continue
            ax.plot(
                grouped["anomaly_ratio"],
                grouped["value"],
                marker="o",
                label=_method_label(method),
            )
        if not ax.get_legend_handles_labels()[0]:
            plt.close(fig)
            print("Pominięto anomaly_type_effect.png: brak niezerowych danych do narysowania.")
            return
        ax.set_xlabel(_label("anomaly_ratio"))
        ax.set_ylabel(_label(_F1_METRIC))
        ax.legend()
        ax.set_ylim(0, max(1.0, has_ar["value"].max() * 1.1))
        fig.tight_layout()
        path = os.path.join(_FIGURES_DIR, "anomaly_type_effect.png")
        fig.savefig(path, dpi=_DPI, bbox_inches="tight")
        plt.close(fig)
        return

    has_at = has_at.copy()
    has_at["anomaly_type"] = has_at["anomaly_type"].astype(int)
    if has_at["value"].sum() == 0:
        print("Pominięto anomaly_type_effect.png: wszystkie wartości F1 wynoszą zero.")
        return

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    for method in has_at["method"].unique():
        subset = has_at[has_at["method"] == method]
        grouped = subset.groupby("anomaly_type")["value"].mean().reset_index()
        if grouped.empty or grouped["value"].sum() == 0:
            continue
        ax.bar(
            grouped["anomaly_type"].astype(str),
            grouped["value"],
            label=_method_label(method),
        )
    if not ax.get_legend_handles_labels()[0]:
        plt.close(fig)
        print("Pominięto anomaly_type_effect.png: brak niezerowych danych do narysowania.")
        return
    ax.set_xlabel(_label("anomaly_type"))
    ax.set_ylabel(_label(_F1_METRIC))
    ax.legend()
    ax.set_ylim(0, max(1.0, has_at["value"].max() * 1.1))
    fig.tight_layout()
    path = os.path.join(_FIGURES_DIR, "anomaly_type_effect.png")
    fig.savefig(path, dpi=_DPI, bbox_inches="tight")
    plt.close(fig)


def _plot_stability_comparison(df: pd.DataFrame) -> None:
    """Generate stability_comparison.png — std_dev of F1 across methods."""
    f1_std_df = df[df["metric"] == "f1_std"].copy()
    if not f1_std_df.empty:
        data = f1_std_df.copy()
        data["std_value"] = data["value"]
        ylabel = _label("f1_std")
    else:
        f1_df = df[df["metric"] == _F1_METRIC].copy()
        if f1_df.empty or "std_dev" not in f1_df.columns:
            print("Pominięto stability_comparison.png: brak danych o stabilności (f1_std lub std_dev).")
            return
        data = f1_df.copy()
        data["std_value"] = data["std_dev"].astype(float)
        ylabel = _label(_F1_METRIC) + " \u2014 " + _label("std_dev")

    if data.empty or data["std_value"].sum() == 0:
        print("Pominięto stability_comparison.png: wszystkie wartości stabilności wynoszą zero.")
        return

    fig, ax = plt.subplots(figsize=(_FIG_WIDTH, _FIG_HEIGHT))
    sns.barplot(
        data=data,
        x=data["method"].map(_method_label),
        y="std_value",
        ax=ax,
    )
    ax.set_ylabel(ylabel)
    ax.set_xlabel("")
    ax.set_ylim(0, max(0.1, data["std_value"].max() * 1.1))

    fig.tight_layout()
    path = os.path.join(_FIGURES_DIR, "stability_comparison.png")
    fig.savefig(path, dpi=_DPI, bbox_inches="tight")
    plt.close(fig)
