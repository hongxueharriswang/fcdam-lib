"""
Economic Health Index (Sections 4.15 and 4.14 of the FCDAM paper).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

from fcdam.core.aggregation import aggregate_flourishing
from fcdam.core.capitals import CapitalStock
from fcdam.core.constraints import (
    CeilingConstraint,
    FloorConstraint,
    compute_feasibility_penalty,
)
from fcdam.core.flourishing import (
    FlourishingDimension,
    FlourishingOntology,
    FlourishingVector,
)
from fcdam.core.gdp import GDPComposition
from fcdam.core.resilience import ResilienceInputs, resilience_factor


@dataclass(frozen=True)
class EHIConfig:
    """
    Parameters controlling the EHI computation.

    Parameters
    ----------
    ontology : FlourishingOntology
        Flourishing ontology (tiers, floors, weights, eta, rho).
    lambda_harmful : float
        Penalty coefficient for harmful GDP share.
    lambda_defensive : float
        Penalty coefficient for defensive GDP share.
    lambda_inequality : float
        Penalty coefficient for the normalized inequality index.
    natural_capital_floor : float
        Floor for the natural capital stock (Tier-0 constraint).
    alpha_natural : float
        Weight for the natural capital floor violation.
    alpha_autonomy : float
        Weight for the autonomy floor violation (used as an extra penalty
        on top of the U_0 Leontief term).
    ecological_ceiling : float
        Ceiling for the ecological footprint ratio (default 1.0).
    gamma_ecological : float
        Weight for the ecological ceiling violation.
    kappa : float
        Resilience collapse-probability scale.
    collapse_probability_increment : float
        Increment used for kappa calibration (default 0.01).
    """

    ontology: FlourishingOntology = field(default_factory=FlourishingOntology)
    lambda_harmful: float = 0.5
    lambda_defensive: float = 0.3
    lambda_inequality: float = 0.1
    natural_capital_floor: float = 0.5
    alpha_natural: float = 1.0
    alpha_autonomy: float = 2.0
    ecological_ceiling: float = 1.0
    gamma_ecological: float = 0.05
    kappa: float = 5.0
    collapse_probability_increment: float = 0.01


@dataclass(frozen=True)
class EHIResult:
    """Container for EHI computation output."""

    ehi: float
    u: float              # aggregate flourishing
    u0: float             # Tier-0 component
    u_plus: float         # non-Tier-0 component
    q: float              # resilience factor (1.0 for static)
    p0: float             # feasibility penalty
    harmful_penalty: float
    defensive_penalty: float
    inequality_penalty: float
    static: bool          # True for static (one-period) calibration


def compute_aggregate_flourishing(
    vector: FlourishingVector,
    ontology: FlourishingOntology,
) -> tuple[float, float, float]:
    """Alias for aggregate_flourishing (for API symmetry)."""
    return aggregate_flourishing(vector, ontology)


def _inequality_index(gini: float) -> float:
    """Normalize a Gini coefficient to [0, 1]."""
    if not 0.0 <= gini <= 100.0:
        raise ValueError(f"gini must be in [0, 100]; got {gini}")
    return gini / 100.0


def compute_static_ehi(
    *,
    flourishing: FlourishingVector,
    gdp: GDPComposition,
    gini: float,
    ecological_footprint: float,
    natural_capital: float,
    config: EHIConfig,
) -> EHIResult:
    """
    Compute the static (one-period) EHI from equation (23):

        EHI = U - lambda_H * g~H - lambda_def * g~D
              - lambda_ineq * D - P^(0)

    Parameters
    ----------
    flourishing : FlourishingVector
        Flourishing dimensions at the current period.
    gdp : GDPComposition
        GDP composition (Layer-1 shares must sum to 1).
    gini : float
        Gini coefficient in [0, 100].
    ecological_footprint : float
        Footprint-to-biocapacity ratio (universalizability benchmark).
    natural_capital : float
        Normalized natural capital stock in [0, 1].
    config : EHIConfig
        EHI parameters.

    Returns
    -------
    EHIResult
        All intermediate values and the final EHI.
    """
    u, u0, u_plus = aggregate_flourishing(flourishing, config.ontology)

    d = _inequality_index(gini)

    floors = []
    ceilings = []
    # Natural capital floor (Tier-0 constraint stock)
    floors.append((
        FloorConstraint(
            name="natural_capital",
            floor=config.natural_capital_floor,
            weight=config.alpha_natural,
        ),
        natural_capital,
    ))
    # Autonomy floor (Tier-0 flourishing dimension with extra penalty)
    if FlourishingDimension.AUTONOMY in config.ontology.floors:
        floors.append((
            FloorConstraint(
                name="autonomy",
                floor=config.ontology.floors[FlourishingDimension.AUTONOMY],
                weight=config.alpha_autonomy,
            ),
            flourishing.get(FlourishingDimension.AUTONOMY),
        ))
    # Ecological footprint ceiling (universalizability benchmark)
    ceilings.append((
        CeilingConstraint(
            name="ecological_footprint",
            ceiling=config.ecological_ceiling,
            weight=config.gamma_ecological,
        ),
        ecological_footprint,
    ))
    p0 = compute_feasibility_penalty(floors=floors, ceilings=ceilings)

    harmful_pen = config.lambda_harmful * gdp.harmful
    defensive_pen = config.lambda_defensive * gdp.defensive
    inequality_pen = config.lambda_inequality * d

    ehi = u - harmful_pen - defensive_pen - inequality_pen - p0

    return EHIResult(
        ehi=float(ehi),
        u=float(u),
        u0=float(u0),
        u_plus=float(u_plus),
        q=1.0,
        p0=float(p0),
        harmful_penalty=float(harmful_pen),
        defensive_penalty=float(defensive_pen),
        inequality_penalty=float(inequality_pen),
        static=True,
    )


def compute_dynamic_ehi(
    *,
    u_sustainable: float,
    resilience: ResilienceInputs,
    harmful_share_external: float,
    defensive_share_external: float,
    config: EHIConfig,
) -> EHIResult:
    """
    Compute the dynamic EHI from equation (24):

        EHI = U^S * Q - lambda_H * g~H,ext - lambda_def * g~D,ext - P^(0)

    The "ext" superscript denotes only those effects not already transmitted
    through the estimated state-transition equations. The caller is
    responsible for supplying U^S and Q (see :func:`resilience_factor`).
    """
    q = resilience_factor(resilience)
    harmful_pen = config.lambda_harmful * harmful_share_external
    defensive_pen = config.lambda_defensive * defensive_share_external
    ehi = u_sustainable * q - harmful_pen - defensive_pen
    return EHIResult(
        ehi=float(ehi),
        u=float(u_sustainable),
        u0=float("nan"),
        u_plus=float("nan"),
        q=float(q),
        p0=0.0,
        harmful_penalty=float(harmful_pen),
        defensive_penalty=float(defensive_pen),
        inequality_penalty=0.0,
        static=False,
    )
