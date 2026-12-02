"""
Plots for FCDAM results: EHI bar charts, uncertainty intervals,
sensitivity heatmaps, and radar charts of flourishing profiles.
"""

from __future__ import annotations

from typing import Mapping

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from fcdam.calibration.calibrate import CalibrationResult
from fcdam.core.flourishing import (
    OPERATIONAL_DIMENSIONS,
    FlourishingVector,
)
from fcdam.uncertainty.monte_carlo import UncertaintyResult


def plot_ehi_ranking(
    calibration: CalibrationResult,
    *,
    ax: plt.Axes | None = None,
    title: str = "Economic Health Index (FCDAM)",
    sort_descending: bool = True,
) -> plt.Axes:
    """Bar chart of EHI values by country."""
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 5))
    df = calibration.df.sort_values("ehi", ascending=not sort_descending)
    colors = [
        "tab:green" if v > 0.60 else "tab:orange" if v >= 0.40 else "tab:red"
        for v in df["ehi"]
    ]
    ax.barh(df.index, df["ehi"], color=colors)
    ax.axvline(0.60, color="gray", linestyle="--", linewidth=0.8)
    ax.axvline(0.40, color="gray", linestyle="--", linewidth=0.8)
    ax.set_xlabel("EHI")
    ax.set_xlim(0, 1)
    ax.set_title(title)
    ax.invert_yaxis()
    for i, v in enumerate(df["ehi"]):
        ax.text(v + 0.01, i, f"{v:.3f}", va="center", fontsize=9)
    return ax


def plot_uncertainty_intervals(
    uncertainty: UncertaintyResult,
    *,
    ax: plt.Axes | None = None,
    title: str = "EHI with 90% Uncertainty Interval",
) -> plt.Axes:
    """Error-bar plot of EHI median with intervals."""
    if ax is None:
        _, ax = plt.subplots(figsize=(8, 5))
    df = uncertainty.df.sort_values("ehi_median")
    y = np.arange(len(df))
    ax.errorbar(
        df["ehi_median"], y,
        xerr=[df["ehi_median"] - df["ehi_lower"], df["ehi_upper"] - df["ehi_median"]],
        fmt="o", capsize=4,
    )
    ax.set_yticks(y)
    ax.set_yticklabels(df.index)
    ax.set_xlabel("EHI")
    ax.set_title(title)
    return ax


def plot_sensitivity_heatmap(
    sensitivity: pd.DataFrame,
    *,
    ax: plt.Axes | None = None,
    title: str = "Sensitivity of EHI to Parameter Specifications",
) -> plt.Axes:
    """
    Heatmap of EHI values across parameter scenarios.

    Parameters
    ----------
    sensitivity : pandas.DataFrame
        Rows are countries; columns are scenario names.
    """
    if ax is None:
        _, ax = plt.subplots(figsize=(10, 5))
    im = ax.imshow(sensitivity.values, aspect="auto", cmap="viridis")
    ax.set_xticks(np.arange(len(sensitivity.columns)))
    ax.set_xticklabels(sensitivity.columns, rotation=30, ha="right")
    ax.set_yticks(np.arange(len(sensitivity.index)))
    ax.set_yticklabels(sensitivity.index)
    plt.colorbar(im, ax=ax, label="EHI")
    ax.set_title(title)
    for i in range(sensitivity.shape[0]):
        for j in range(sensitivity.shape[1]):
            v = sensitivity.values[i, j]
            ax.text(j, i, f"{v:.2f}", ha="center", va="center",
                    color="white" if v < 0.5 else "black", fontsize=8)
    return ax


def plot_flourishing_radar(
    profiles: Mapping[str, FlourishingVector],
    *,
    ax: plt.Axes | None = None,
    title: str = "Flourishing Profiles",
) -> plt.Axes:
    """Radar chart of flourishing profiles for several countries."""
    dims = [d.value for d in OPERATIONAL_DIMENSIONS]
    n = len(dims)
    angles = np.linspace(0, 2 * np.pi, n, endpoint=False).tolist()
    angles += angles[:1]

    if ax is None:
        _, ax = plt.subplots(figsize=(7, 7), subplot_kw={"polar": True})

    for name, vec in profiles.items():
        vals = [vec.get(d) for d in OPERATIONAL_DIMENSIONS]
        vals += vals[:1]
        ax.plot(angles, vals, label=name, linewidth=1.5)
        ax.fill(angles, vals, alpha=0.1)

    ax.set_xticks(angles[:-1])
    ax.set_xticklabels(dims)
    ax.set_ylim(0, 1)
    ax.set_title(title)
    ax.legend(loc="upper right", bbox_to_anchor=(1.3, 1.1), fontsize=8)
    return ax


def plot_ranking_comparison(
    ehi_ranks: pd.Series,
    gdp_ranks: pd.Series,
    *,
    ax: plt.Axes | None = None,
    title: str = "EHI vs. GDP per capita (within selected cases)",
) -> plt.Axes:
    """Dumbbell plot comparing EHI and GDP ranks within the selected cases."""
    if ax is None:
        _, ax = plt.subplots(figsize=(7, 5))
    countries = ehi_ranks.index.tolist()
    for c in countries:
        y_ehi = ehi_ranks[c]
        y_gdp = gdp_ranks[c]
        ax.plot([y_ehi, y_gdp], [c, c], color="gray", linewidth=1)
        ax.plot(y_ehi, c, "o", color="tab:green", label="EHI" if c == countries[0] else "")
        ax.plot(y_gdp, c, "o", color="tab:blue", label="GDP" if c == countries[0] else "")
    ax.set_xlabel("Rank (1 = best)")
    ax.set_title(title)
    ax.legend()
    ax.invert_xaxis()
    return ax
