"""
GDP decomposition: welfare-effect categories and imputation flags.

Implements the two-layer representation from Section 4.4 of the FCDAM paper:

Layer 1 (welfare-effect categories, exhaustive partition of market output):
    g^E, g^D, g^H, g^N, g^R

Layer 2 (imputation flags, overlay describing how output is measured):
    g^Ih, g^If, g^NM
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping


class GDPCategory(Enum):
    """Welfare-effect categories (Layer 1)."""

    ENABLING = "E"          # g^E
    DEFENSIVE = "D"         # g^D
    HARMFUL = "H"           # g^H
    NEUTRAL = "N"           # g^N
    RESIDUAL = "R"          # g^R


class ImputationFlag(Enum):
    """Imputation status (Layer 2 overlay)."""

    HOUSING = "Ih"          # g^Ih: owner-occupied rent
    INFORMAL = "If"         # g^If: informal-market estimates
    NON_MARKET = "NM"       # g^NM: non-market household/care production


@dataclass(frozen=True)
class GDPComposition:
    """
    Country-level GDP composition (shares of total output).

    Layer 1 shares must sum to 1. Layer 2 flags are non-negative and may
    overlap with any Layer 1 category; they describe how output is measured.
    """

    # Layer 1 (must sum to 1)
    enabling: float
    defensive: float
    harmful: float
    neutral: float
    residual: float = 0.0
    # Layer 2 flags (default to 0; not used in static EHI directly)
    imputed_housing: float = 0.0
    imputed_informal: float = 0.0
    imputed_non_market: float = 0.0

    def __post_init__(self) -> None:
        total = (
            self.enabling
            + self.defensive
            + self.harmful
            + self.neutral
            + self.residual
        )
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                f"Layer 1 shares must sum to 1; got {total:.6f}"
            )
        for name in (
            "enabling", "defensive", "harmful", "neutral", "residual",
            "imputed_housing", "imputed_informal", "imputed_non_market",
        ):
            v = getattr(self, name)
            if v < 0.0:
                raise ValueError(f"{name} must be non-negative; got {v}")

    def as_dict(self) -> dict[str, float]:
        return {
            "enabling": self.enabling,
            "defensive": self.defensive,
            "harmful": self.harmful,
            "neutral": self.neutral,
            "residual": self.residual,
            "imputed_housing": self.imputed_housing,
            "imputed_informal": self.imputed_informal,
            "imputed_non_market": self.imputed_non_market,
        }


@dataclass(frozen=True)
class GDPDecomposition:
    """
    Country-level absolute GDP decomposition (levels, same units).

    Useful for computing harmful-output and defensive-output penalties as
    fractions of total output.
    """

    total: float
    enabling: float
    defensive: float
    harmful: float
    neutral: float
    residual: float = 0.0

    def __post_init__(self) -> None:
        if self.total <= 0.0:
            raise ValueError("total must be positive")

    def as_composition(self) -> GDPComposition:
        t = self.total
        return GDPComposition(
            enabling=self.enabling / t,
            defensive=self.defensive / t,
            harmful=self.harmful / t,
            neutral=self.neutral / t,
            residual=self.residual / t,
        )
