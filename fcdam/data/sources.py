"""
Source registry: mapping from construct to authoritative data source.

Used by the full implementation to replace illustrative inputs with real
observations. See Appendix A of the paper.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Mapping


@dataclass(frozen=True)
class SourceEntry:
    """A single source entry."""

    construct: str
    variable: str
    reference_year: int | None
    source: str
    access: str = "public"


SOURCE_REGISTRY: Mapping[str, SourceEntry] = {
    "health": SourceEntry(
        construct="health",
        variable="Healthy life expectancy at birth",
        reference_year=2021,
        source="WHO Global Health Observatory",
    ),
    "mental": SourceEntry(
        construct="mental",
        variable="Mental-health DALYs per 100,000",
        reference_year=2021,
        source="IHME Global Burden of Disease 2021",
    ),
    "meaning": SourceEntry(
        construct="meaning",
        variable="Meaningfulness index",
        reference_year=2024,
        source="Voluntas Global Meaningfulness Index 2024",
    ),
    "relationships": SourceEntry(
        construct="relationships",
        variable="Social support",
        reference_year=2025,
        source="World Happiness Report 2025",
    ),
    "material": SourceEntry(
        construct="material",
        variable="Composite: median disposable income, poverty, housing overburden",
        reference_year=None,
        source="OECD Income Distribution Database; World Bank WDI",
    ),
    "autonomy": SourceEntry(
        construct="autonomy",
        variable="Freedom to make life choices",
        reference_year=2025,
        source="World Happiness Report 2025",
    ),
    "gini": SourceEntry(
        construct="inequality",
        variable="Gini coefficient",
        reference_year=None,
        source="World Bank WDI; SWIID v9",
    ),
    "footprint": SourceEntry(
        construct="ecological_pressure",
        variable="Footprint / global fair-share biocapacity",
        reference_year=2024,
        source="Global Footprint Network National Footprint Accounts 2024",
    ),
    "institutional": SourceEntry(
        construct="institutional_capital",
        variable="WGI composite (6 dimensions)",
        reference_year=2023,
        source="World Bank Worldwide Governance Indicators",
    ),
    "gE": SourceEntry(
        construct="enabling_gdp",
        variable="Health + education + R&D + social protection",
        reference_year=None,
        source="OECD; UNESCO UIS; national accounts",
    ),
    "gD": SourceEntry(
        construct="defensive_gdp",
        variable="Environmental protection + preventable treatment",
        reference_year=None,
        source="COFOG; OECD; WHO GHED",
    ),
    "gH": SourceEntry(
        construct="harmful_gdp",
        variable="Obesity + tobacco + alcohol cost",
        reference_year=None,
        source="IHME GBD; WHO; OECD",
    ),
    "gN": SourceEntry(
        construct="neutral_gdp",
        variable="Rentier/financialization indicator",
        reference_year=None,
        source="Labor-share decline; PERI rentier estimates",
    ),
}
