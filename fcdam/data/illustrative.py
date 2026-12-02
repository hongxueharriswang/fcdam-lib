"""
Illustrative country inputs from Section 6 of the FCDAM paper.

These are HYPOTHETICAL values, not empirical observations. They are provided
so that researchers can reproduce the paper's calibration arithmetic and
substitute their own data for a real analysis.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping

from fcdam.core.flourishing import FlourishingDimension, FlourishingVector
from fcdam.core.gdp import GDPComposition


@dataclass(frozen=True)
class CountryInputs:
    """Illustrative inputs for one country case."""

    name: str
    flourishing: FlourishingVector
    gdp: GDPComposition
    gini: float
    ecological_footprint: float
    natural_capital: float = 0.55  # placeholder; not used in paper example


def _make_flourishing(
    health: float,
    autonomy: float,
    mental: float,
    meaning: float,
    relationships: float,
    material: float,
) -> FlourishingVector:
    return FlourishingVector(values={
        FlourishingDimension.HEALTH: health,
        FlourishingDimension.AUTONOMY: autonomy,
        FlourishingDimension.MENTAL: mental,
        FlourishingDimension.MEANING: meaning,
        FlourishingDimension.RELATIONSHIPS: relationships,
        FlourishingDimension.MATERIAL: material,
    })


#: Table 5 of the paper (hypothetical inputs).
ILLUSTRATIVE_COUNTRIES: Mapping[str, CountryInputs] = {
    "Denmark": CountryInputs(
        name="Denmark",
        flourishing=_make_flourishing(
            health=0.85, autonomy=0.88, mental=0.82,
            meaning=0.76, relationships=0.90, material=0.78,
        ),
        gdp=GDPComposition(
            enabling=0.35, defensive=0.10, harmful=0.02,
            neutral=0.53, residual=0.00,
        ),
        gini=28.0,
        ecological_footprint=4.0,
    ),
    "Germany": CountryInputs(
        name="Germany",
        flourishing=_make_flourishing(
            health=0.82, autonomy=0.80, mental=0.75,
            meaning=0.68, relationships=0.82, material=0.75,
        ),
        gdp=GDPComposition(
            enabling=0.32, defensive=0.12, harmful=0.03,
            neutral=0.53, residual=0.00,
        ),
        gini=32.0,
        ecological_footprint=2.8,
    ),
    "United States": CountryInputs(
        name="United States",
        flourishing=_make_flourishing(
            health=0.70, autonomy=0.72, mental=0.65,
            meaning=0.62, relationships=0.60, material=0.85,
        ),
        gdp=GDPComposition(
            enabling=0.22, defensive=0.18, harmful=0.05,
            neutral=0.55, residual=0.00,
        ),
        gini=42.0,
        ecological_footprint=4.8,
    ),
    "India": CountryInputs(
        name="India",
        flourishing=_make_flourishing(
            health=0.55, autonomy=0.65, mental=0.60,
            meaning=0.78, relationships=0.70, material=0.35,
        ),
        gdp=GDPComposition(
            enabling=0.18, defensive=0.08, harmful=0.02,
            neutral=0.72, residual=0.00,
        ),
        gini=35.0,
        ecological_footprint=1.2,
    ),
    "Brazil": CountryInputs(
        name="Brazil",
        flourishing=_make_flourishing(
            health=0.65, autonomy=0.65, mental=0.62,
            meaning=0.70, relationships=0.60, material=0.50,
        ),
        gdp=GDPComposition(
            enabling=0.22, defensive=0.10, harmful=0.04,
            neutral=0.64, residual=0.00,
        ),
        gini=50.0,
        ecological_footprint=1.7,
    ),
    "China": CountryInputs(
        name="China",
        flourishing=_make_flourishing(
            health=0.70, autonomy=0.45, mental=0.60,
            meaning=0.65, relationships=0.55, material=0.60,
        ),
        gdp=GDPComposition(
            enabling=0.30, defensive=0.12, harmful=0.05,
            neutral=0.53, residual=0.00,
        ),
        gini=38.0,
        ecological_footprint=2.4,
    ),
}


def load_illustrative_countries() -> Mapping[str, CountryInputs]:
    """
    Return the illustrative country inputs from Table 5 of the paper.

    The values are hypothetical. They are intended to demonstrate model
    mechanics, not to characterize the actual countries.
    """
    return ILLUSTRATIVE_COUNTRIES
