"""
Capital stocks and capital dynamics (Section 4.7 of the FCDAM paper).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from enum import Enum
from typing import Mapping

import numpy as np


class CapitalStock(Enum):
    """The six capital stocks tracked by the FCDAM."""

    NATURAL = "natural"
    HUMAN = "human"
    SOCIAL = "social"
    INSTITUTIONAL = "institutional"
    PHYSICAL = "physical"
    KNOWLEDGE = "knowledge"


#: Institutional capital is a productive stock, not a Tier-0 constraint.
PRODUCTIVE_STOCKS: tuple[CapitalStock, ...] = (
    CapitalStock.HUMAN,
    CapitalStock.SOCIAL,
    CapitalStock.INSTITUTIONAL,
    CapitalStock.PHYSICAL,
    CapitalStock.KNOWLEDGE,
)

#: Natural capital is a constraint stock subject to a Tier-0 floor.
CONSTRAINT_STOCKS: tuple[CapitalStock, ...] = (CapitalStock.NATURAL,)


@dataclass(frozen=True)
class CapitalVector:
    """
    A country's capital stocks at a given time.

    Values are in normalized [0, 1] units for comparability across countries.
    """

    values: Mapping[CapitalStock, float]

    def __post_init__(self) -> None:
        for j in CapitalStock:
            if j not in self.values:
                raise ValueError(f"missing capital stock: {j.value}")
            v = self.values[j]
            if not 0.0 <= v <= 1.0:
                raise ValueError(
                    f"capital {j.value} must be in [0, 1]; got {v}"
                )

    def get(self, j: CapitalStock) -> float:
        return float(self.values[j])

    def as_array(self, stocks: tuple[CapitalStock, ...] = tuple(CapitalStock)) -> np.ndarray:
        return np.array([self.values[j] for j in stocks])


def capital_step(
    c_t: CapitalVector,
    *,
    phi: Mapping[CapitalStock, float],
    delta: Mapping[CapitalStock, float],
    psi: Mapping[CapitalStock, float] | None = None,
) -> CapitalVector:
    """
    One-step capital dynamics (equation 6 of the paper):

        C_{j,t+1} = C_{j,t} + Phi_j(u_t, g^E_t, g^N_t)
                    - delta_j * C_{j,t}
                    - Psi_j(g^H_t, g^D_t)
                    + eps_{j,t}

    Parameters
    ----------
    c_t : CapitalVector
        Current capital vector.
    phi : mapping CapitalStock -> float
        Capital formation term for each stock (already inclusive of u_t,
        g^E_t, g^N_t effects).
    delta : mapping CapitalStock -> float
        Depreciation rates in [0, 1].
    psi : optional mapping CapitalStock -> float
        Harm to capital from g^H and g^D, default 0.

    Returns
    -------
    CapitalVector
        Next-period capital vector, clamped to [0, 1].
    """
    psi = psi or {j: 0.0 for j in CapitalStock}
    new_values: dict[CapitalStock, float] = {}
    for j in CapitalStock:
        c = c_t.get(j)
        d = delta.get(j, 0.0)
        p = psi.get(j, 0.0)
        if not 0.0 <= d <= 1.0:
            raise ValueError(f"delta[{j.value}] must be in [0, 1]; got {d}")
        new_values[j] = float(np.clip(c + phi.get(j, 0.0) - d * c - p, 0.0, 1.0))
    return CapitalVector(values=new_values)
