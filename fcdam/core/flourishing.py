"""
Flourishing ontology.

Implements the three-tier structure from Section 4.2 of the FCDAM paper:

- Tier 0 (constraints): health, autonomy (flourishing dimensions with floors)
  and natural capital (a capital stock, not a flourishing dimension).
- Tier 1 (core constituents): mental health, relationships, material security.
- Tier 2 (higher-order): meaning.

Character is retained in the theoretical ontology but excluded from the
operationalized vector pending adequate measurement infrastructure.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Dict, Mapping


class Tier(Enum):
    """Priority tier for a flourishing dimension or capital stock."""

    CONSTRAINTS = 0  # Tier-0: floors that cannot be traded off
    CORE = 1         # Tier-1: core constituent dimensions
    HIGHER = 2       # Tier-2: higher-order dimensions


class FlourishingDimension(Enum):
    """The dimensions of the flourishing vector."""

    HEALTH = "health"
    AUTONOMY = "autonomy"
    MENTAL = "mental"
    RELATIONSHIPS = "relationships"
    MATERIAL = "material"
    MEANING = "meaning"
    # Retained in ontology but not operationalized
    CHARACTER = "character"


#: Default tier assignment from Section 4.2 of the paper.
DEFAULT_TIERS: Mapping[FlourishingDimension, Tier] = {
    FlourishingDimension.HEALTH: Tier.CONSTRAINTS,
    FlourishingDimension.AUTONOMY: Tier.CONSTRAINTS,
    FlourishingDimension.MENTAL: Tier.CORE,
    FlourishingDimension.RELATIONSHIPS: Tier.CORE,
    FlourishingDimension.MATERIAL: Tier.CORE,
    FlourishingDimension.MEANING: Tier.HIGHER,
    FlourishingDimension.CHARACTER: Tier.HIGHER,  # theory only
}

#: Dimensions that are operationalized (character excluded).
OPERATIONAL_DIMENSIONS: tuple[FlourishingDimension, ...] = (
    FlourishingDimension.HEALTH,
    FlourishingDimension.AUTONOMY,
    FlourishingDimension.MENTAL,
    FlourishingDimension.RELATIONSHIPS,
    FlourishingDimension.MATERIAL,
    FlourishingDimension.MEANING,
)


@dataclass(frozen=True)
class FlourishingOntology:
    """
    Configuration of the flourishing ontology for a calibration.

    Parameters
    ----------
    tiers : mapping from dimension to Tier
        Defaults to DEFAULT_TIERS.
    floors : mapping from dimension to lower floor value in [0, 1]
        Applies to Tier-0 dimensions. Default health=0.40, autonomy=0.55.
    ceilings : mapping from dimension to upper reference value in (floor, 1]
        The upper bound used in min-max normalization. Defaults to 1.0.
    weights : mapping from dimension to weight (non-negative)
        Defaults to equal weights across operationalized dimensions.
    eta : float in [0, 1]
        Tier-weight parameter: U = U_0^eta * U_+^(1-eta).
        Default 0.4.
    rho : float
        CES substitutability parameter for the non-Tier-0 component.
        rho < 1, rho != 0 uses CES; rho = 0 uses the geometric mean.
        Default 0 (geometric mean).
    """

    tiers: Mapping[FlourishingDimension, Tier] = field(
        default_factory=lambda: dict(DEFAULT_TIERS)
    )
    floors: Mapping[FlourishingDimension, float] = field(
        default_factory=lambda: {
            FlourishingDimension.HEALTH: 0.40,
            FlourishingDimension.AUTONOMY: 0.55,
        }
    )
    ceilings: Mapping[FlourishingDimension, float] = field(
        default_factory=lambda: {
            d: 1.0 for d in OPERATIONAL_DIMENSIONS
        }
    )
    weights: Mapping[FlourishingDimension, float] = field(
        default_factory=lambda: {
            d: 1.0 / len(OPERATIONAL_DIMENSIONS) for d in OPERATIONAL_DIMENSIONS
        }
    )
    eta: float = 0.4
    rho: float = 0.0

    def __post_init__(self) -> None:
        if not 0.0 <= self.eta <= 1.0:
            raise ValueError(f"eta must be in [0, 1]; got {self.eta}")
        if self.rho >= 1.0:
            raise ValueError(f"rho must be < 1; got {self.rho}")
        # Validate floors < ceilings
        for d, f in self.floors.items():
            c = self.ceilings.get(d, 1.0)
            if f >= c:
                raise ValueError(
                    f"floor {f} for {d.value} must be < ceiling {c}"
                )
        # Validate weights sum to ~1
        total = sum(self.weights.values())
        if abs(total - 1.0) > 1e-6:
            raise ValueError(f"weights must sum to 1; got {total}")

    def tier0_dimensions(self) -> list[FlourishingDimension]:
        """Return the operationalized Tier-0 flourishing dimensions."""
        return [
            d for d in OPERATIONAL_DIMENSIONS
            if self.tiers.get(d) == Tier.CONSTRAINTS
        ]

    def non_tier0_dimensions(self) -> list[FlourishingDimension]:
        """Return the operationalized non-Tier-0 dimensions."""
        return [
            d for d in OPERATIONAL_DIMENSIONS
            if self.tiers.get(d) != Tier.CONSTRAINTS
        ]


@dataclass(frozen=True)
class FlourishingVector:
    """
    A country's observed flourishing vector at a given time.

    Only the operationalized dimensions are stored; character is a
    theoretical dimension and is not part of the operationalized vector.

    Values are expected to lie in [0, 1].
    """

    values: Mapping[FlourishingDimension, float]

    def __post_init__(self) -> None:
        for d in OPERATIONAL_DIMENSIONS:
            if d not in self.values:
                raise ValueError(f"missing dimension: {d.value}")
            v = self.values[d]
            if not 0.0 <= v <= 1.0:
                raise ValueError(
                    f"value for {d.value} must be in [0, 1]; got {v}"
                )

    def get(self, d: FlourishingDimension) -> float:
        return float(self.values[d])

    def as_dict(self) -> Dict[str, float]:
        return {d.value: float(self.values[d]) for d in OPERATIONAL_DIMENSIONS}
