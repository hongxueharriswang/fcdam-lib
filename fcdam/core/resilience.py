"""
Resilience factor (Section 4.11 of the FCDAM paper).

    Q = 1 / (1 + V~ + kappa * pi_collapse)

where V~ is the variance of U normalized by a benchmark variance, and
pi_collapse is the probability that U falls below U_crit at any point
in the horizon.
"""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class ResilienceInputs:
    """
    Inputs to the resilience factor.

    Parameters
    ----------
    forecast_variance : float
        Forecast variance of U over the horizon.
    benchmark_variance : float
        Reference variance used for normalization (> 0).
    collapse_probability : float
        Probability in [0, 1] that U falls below U_crit at some point.
    kappa : float
        Collapse-probability scale (> 0).
    """

    forecast_variance: float
    benchmark_variance: float
    collapse_probability: float
    kappa: float

    def __post_init__(self) -> None:
        if self.forecast_variance < 0:
            raise ValueError("forecast_variance must be >= 0")
        if self.benchmark_variance <= 0:
            raise ValueError("benchmark_variance must be > 0")
        if not 0.0 <= self.collapse_probability <= 1.0:
            raise ValueError("collapse_probability must be in [0, 1]")
        if self.kappa <= 0:
            raise ValueError("kappa must be > 0")


def resilience_factor(inputs: ResilienceInputs) -> float:
    """
    Compute Q from equation (15).

    Returns
    -------
    float
        Resilience factor in (0, 1]. Equals 1 when uncertainty and
        collapse risk are zero; declines toward 0 as either increases.
    """
    v_tilde = inputs.forecast_variance / inputs.benchmark_variance
    denom = 1.0 + v_tilde + inputs.kappa * inputs.collapse_probability
    return float(1.0 / denom)


def kappa_from_benchmark(
    delta_v_benchmark: float,
    collapse_prob_increment: float = 0.01,
) -> float:
    """
    Derive kappa from a benchmark (equation 16):

        kappa = Delta V~_benchmark / (collapse-prob increment)

    The default increment of 0.01 corresponds to one percentage point.
    """
    if collapse_prob_increment <= 0:
        raise ValueError("collapse_prob_increment must be > 0")
    return float(delta_v_benchmark / collapse_prob_increment)
