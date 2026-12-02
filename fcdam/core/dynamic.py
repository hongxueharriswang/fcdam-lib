"""
Dynamic components: service flows and flourishing production
(Section 4.8 of the FCDAM paper).
"""

from __future__ import annotations

import numpy as np

from fcdam.core.capitals import CapitalStock, CapitalVector
from fcdam.core.flourishing import FlourishingDimension


def service_flow(
    *,
    capital: CapitalVector,
    enabling_gdp_share: float,
    harmful_gdp_share: float,
    distribution_inequality: float,
    capital_coefficients: dict[CapitalStock, float],
    enabling_coefficient: float,
    harmful_coefficient: float,
    distribution_coefficient: float,
) -> float:
    """
    Compute the effective service flow S^eff (equations 9-10):

        S = sum_j theta_j ln(1 + C_j)
            + phi ln(1 + g^E)
            - psi g^H
        S^eff = S * (1 - lambda * D)

    Parameters
    ----------
    capital : CapitalVector
    enabling_gdp_share : float in [0, 1]
    harmful_gdp_share : float in [0, 1]
    distribution_inequality : float in [0, 1]
    capital_coefficients : mapping CapitalStock -> float
    enabling_coefficient : float
    harmful_coefficient : float
    distribution_coefficient : float

    Returns
    -------
    float
        Effective service flow.
    """
    s = 0.0
    for j, theta in capital_coefficients.items():
        s += theta * np.log(1.0 + capital.get(j))
    s += enabling_coefficient * np.log(1.0 + enabling_gdp_share)
    s -= harmful_coefficient * harmful_gdp_share
    return float(s * (1.0 - distribution_coefficient * distribution_inequality))


def flourishing_step(
    *,
    f_t: float,
    service_flow_t: float,
    harmful_gdp_share: float,
    defensive_gdp_share: float,
    delta_f: float,
    lambda_service: float = 1.0,
    gamma_harmful: float = 0.0,
    gamma_defensive: float = 0.0,
) -> float:
    """
    One-step flourishing production (equation 8):

        F_{t+1} = F_t + Lambda * S_t - delta_F * F_t - Gamma(g^H, g^D)

    Parameters
    ----------
    f_t : float
        Current flourishing level in [0, 1].
    service_flow_t : float
        Effective service flow from :func:`service_flow`.
    harmful_gdp_share : float
    defensive_gdp_share : float
    delta_f : float in [0, 1]
        Depreciation rate for flourishing.
    lambda_service : float
        Scale on service flow.
    gamma_harmful : float
    gamma_defensive : float

    Returns
    -------
    float
        Next-period flourishing, clamped to [0, 1].
    """
    next_f = (
        f_t
        + lambda_service * service_flow_t
        - delta_f * f_t
        - gamma_harmful * harmful_gdp_share
        - gamma_defensive * defensive_gdp_share
    )
    return float(np.clip(next_f, 0.0, 1.0))
