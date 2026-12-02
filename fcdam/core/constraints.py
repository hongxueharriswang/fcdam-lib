"""
Tier-0 constraint classes and feasibility penalty (Section 4.9-4.10).

Three constraint classes:

- FloorConstraint: violation when x < floor
- CeilingConstraint: violation when x > ceiling
- Both normalize the violation by the threshold value so that terms in
  different units can be summed coherently.
"""

from __future__ import annotations

from dataclasses import dataclass
from enum import Enum
from typing import Sequence


class ConstraintKind(Enum):
    FLOOR = "floor"
    CEILING = "ceiling"


@dataclass(frozen=True)
class FloorConstraint:
    """
    A floor constraint: violation when observed value falls below `floor`.

    Examples
    --------
    >>> FloorConstraint("health", floor=0.40, weight=2.0, observed=0.35)
    FloorConstraint(name='health', kind=..., floor=0.40, weight=2.0, ...)
    """

    name: str
    floor: float
    weight: float
    kind: ConstraintKind = ConstraintKind.FLOOR

    def __post_init__(self) -> None:
        if self.floor <= 0.0:
            raise ValueError(f"floor for {self.name} must be > 0")
        if self.weight < 0.0:
            raise ValueError(f"weight for {self.name} must be >= 0")

    def violation(self, observed: float) -> float:
        """Return the normalized squared violation (0 if no violation)."""
        shortfall = max(0.0, (self.floor - observed) / self.floor)
        return self.weight * shortfall ** 2


@dataclass(frozen=True)
class CeilingConstraint:
    """
    A ceiling constraint: violation when observed pressure exceeds `ceiling`.

    Examples
    --------
    >>> CeilingConstraint("footprint", ceiling=1.0, weight=0.05, observed=2.4)
    """

    name: str
    ceiling: float
    weight: float
    kind: ConstraintKind = ConstraintKind.CEILING

    def __post_init__(self) -> None:
        if self.ceiling <= 0.0:
            raise ValueError(f"ceiling for {self.name} must be > 0")
        if self.weight < 0.0:
            raise ValueError(f"weight for {self.name} must be >= 0")

    def violation(self, observed: float) -> float:
        """Return the normalized squared violation (0 if no violation)."""
        excess = max(0.0, (observed - self.ceiling) / self.ceiling)
        return self.weight * excess ** 2


def compute_feasibility_penalty(
    *,
    floors: Sequence[tuple[FloorConstraint, float]] = (),
    ceilings: Sequence[tuple[CeilingConstraint, float]] = (),
) -> float:
    """
    Feasibility penalty P^(0) from equation (14) of the paper.

        P^(0) = sum_c  alpha_c [max(0, (floor_c - x_c)/floor_c)]^2
              + sum_q  gamma_q [max(0, (p_q - ceiling_q)/ceiling_q)]^2

    Parameters
    ----------
    floors : sequence of (FloorConstraint, observed_value)
    ceilings : sequence of (CeilingConstraint, observed_pressure)

    Returns
    -------
    float
        Total normalized squared violation.
    """
    total = 0.0
    for c, x in floors:
        total += c.violation(x)
    for c, x in ceilings:
        total += c.violation(x)
    return total
