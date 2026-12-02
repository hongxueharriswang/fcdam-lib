"""
Calibration engine.

Runs the static EHI calibration across a set of countries using the
illustrative or user-supplied inputs, and returns a tidy DataFrame.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

import pandas as pd

from fcdam.core.ehi import (
    EHIConfig,
    EHIResult,
    compute_static_ehi,
)
from fcdam.data.illustrative import CountryInputs


@dataclass(frozen=True)
class CalibrationResult:
    """
    Result of calibrating all countries.

    Attributes
    ----------
    df : pandas.DataFrame
        Tidy results table with one row per country.
    config : EHIConfig
        The configuration used.
    results : mapping from country name to EHIResult
        Detailed intermediate values.
    """

    df: pd.DataFrame
    config: EHIConfig
    results: Mapping[str, EHIResult]

    def ranking(self) -> pd.Series:
        """Return the EHI ranking (highest first)."""
        return self.df.sort_values("ehi", ascending=False)["ehi"]

    def descriptor(self, country: str) -> str:
        """
        Return the algorithmic descriptor for a country
        (High > 0.60, Moderate 0.40-0.60, Low < 0.40).
        """
        ehi = float(self.df.loc[country, "ehi"])
        if ehi > 0.60:
            return "High"
        if ehi >= 0.40:
            return "Moderate"
        return "Low"


class Calibrator:
    """
    Calibration engine.

    Parameters
    ----------
    config : EHIConfig
        EHI configuration (defaults to the paper's baseline).
    """

    def __init__(self, config: EHIConfig | None = None) -> None:
        self.config = config or EHIConfig()

    def calibrate(
        self,
        countries: Mapping[str, CountryInputs],
    ) -> CalibrationResult:
        """
        Run the static EHI calibration for every country.

        Parameters
        ----------
        countries : mapping from country name to CountryInputs

        Returns
        -------
        CalibrationResult
        """
        results: dict[str, EHIResult] = {}
        rows = []
        for name, inputs in countries.items():
            r = compute_static_ehi(
                flourishing=inputs.flourishing,
                gdp=inputs.gdp,
                gini=inputs.gini,
                ecological_footprint=inputs.ecological_footprint,
                natural_capital=inputs.natural_capital,
                config=self.config,
            )
            results[name] = r
            rows.append({
                "country": name,
                "u": r.u,
                "u0": r.u0,
                "u_plus": r.u_plus,
                "p0": r.p0,
                "harmful_penalty": r.harmful_penalty,
                "defensive_penalty": r.defensive_penalty,
                "inequality_penalty": r.inequality_penalty,
                "ehi": r.ehi,
            })
        df = pd.DataFrame(rows).set_index("country")
        return CalibrationResult(df=df, config=self.config, results=results)
