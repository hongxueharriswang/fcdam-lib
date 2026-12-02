"""
Flourishing aggregation (Section 4.12 of the FCDAM paper).

Implements:

- normalize_dimension: min-max normalization with clamping to [0, 1]
- tier0_component: Leontief (minimum) operator
- non_tier0_component: CES with explicit rho = 0 limit
- aggregate_flourishing: tier-weighted combination U = U_0^eta * U_+^(1-eta)
"""

from __future__ import annotations

import numpy as np

from fcdam.core.flourishing import (
    FlourishingDimension,
    FlourishingOntology,
    FlourishingVector,
)


def _safe_log(x: np.ndarray) -> np.ndarray:
    """Logarithm with a small floor to avoid -inf."""
    return np.log(np.clip(x, 1e-300, None))


def normalize_dimension(
    value: float,
    floor: float,
    ceiling: float,
) -> float:
    """
    Min-max normalization with clamping (equation 17):

        z = min(1, max(0, (F - floor) / (ceiling - floor)))
    """
    if ceiling <= floor:
        raise ValueError(
            f"ceiling ({ceiling}) must be > floor ({floor})"
        )
    raw = (value - floor) / (ceiling - floor)
    return float(np.clip(raw, 0.0, 1.0))


def tier0_component(
    vector: FlourishingVector,
    ontology: FlourishingOntology,
) -> float:
    """
    Leontief (minimum) Tier-0 component (equation 18):

        U_0 = min_{k in T_0} z_k

    Returns 1.0 if there are no Tier-0 dimensions (degenerate case).
    """
    tier0 = ontology.tier0_dimensions()
    if not tier0:
        return 1.0
    z_values = []
    for d in tier0:
        floor = ontology.floors.get(d, 0.0)
        ceiling = ontology.ceilings.get(d, 1.0)
        z_values.append(normalize_dimension(vector.get(d), floor, ceiling))
    return float(min(z_values))


def non_tier0_component(
    vector: FlourishingVector,
    ontology: FlourishingOntology,
) -> float:
    """
    CES/geometric-mean non-Tier-0 component (equation 19):

        U_+ = (sum_{k not in T_0} w~_k z_k^rho)^(1/rho)   if rho != 0
        U_+ = prod_{k not in T_0} z_k^{w~_k}             if rho == 0

    where w~_k are the non-Tier-0 weights renormalized to sum to 1.
    """
    non_tier0 = ontology.non_tier0_dimensions()
    if not non_tier0:
        return 1.0
    w = np.array([ontology.weights[d] for d in non_tier0], dtype=float)
    w_sum = w.sum()
    if w_sum <= 0:
        raise ValueError("non-Tier-0 weights must have positive sum")
    w = w / w_sum

    z = np.empty(len(non_tier0), dtype=float)
    for i, d in enumerate(non_tier0):
        ceiling = ontology.ceilings.get(d, 1.0)
        # Non-Tier-0 dimensions have floor = 0 in the operationalization
        floor = 0.0
        z[i] = normalize_dimension(vector.get(d), floor, ceiling)

    if ontology.rho == 0.0:
        # Geometric mean via log-space for numerical safety
        if np.any(z <= 0):
            return 0.0
        return float(np.exp(np.sum(w * _safe_log(z))))
    else:
        # CES: guard against negative powers of tiny values
        z_clipped = np.clip(z, 1e-300, None)
        return float(np.sum(w * z_clipped ** ontology.rho) ** (1.0 / ontology.rho))


def aggregate_flourishing(
    vector: FlourishingVector,
    ontology: FlourishingOntology,
) -> tuple[float, float, float]:
    """
    Full aggregation: U = U_0^eta * U_+^(1-eta)  (equation 20).

    Returns
    -------
    (U, U_0, U_+) : tuple of floats
        Aggregate flourishing and its two components.
    """
    u0 = tier0_component(vector, ontology)
    up = non_tier0_component(vector, ontology)
    eta = ontology.eta
    if u0 <= 0.0:
        u = 0.0
    else:
        u = float(u0 ** eta * max(up, 0.0) ** (1.0 - eta))
    return u, u0, up
