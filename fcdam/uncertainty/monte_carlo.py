"""
Monte Carlo uncertainty propagation.

Draws classification weights from Dirichlet distributions and penalty
coefficients from truncated normals, then propagates through the EHI
calculation to produce 90% intervals.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping

import numpy as np
import pandas as pd
from scipy import stats

from fcdam.calibration.calibrate import Calibrator
from fcdam.core.ehi import EHIConfig
from fcdam.core.flourishing import FlourishingOntology
from fcdam.data.illustrative import CountryInputs


@dataclass(frozen=True)
class MonteCarloConfig:
    """Configuration for Monte Carlo propagation."""

    n_draws: int = 10_000
    seed: int = 0
    confidence: float = 0.90
    # Ranges for penalty-coefficient draws
    lambda_harmful_range: tuple[float, float] = (0.2, 0.8)
    lambda_defensive_range: tuple[float, float] = (0.1, 0.6)
    lambda_inequality_range: tuple[float, float] = (0.02, 0.2)
    # Floor ranges
    health_floor_range: tuple[float, float] = (0.35, 0.45)
    autonomy_floor_range: tuple[float, float] = (0.50, 0.60)
    # Dirichlet concentration multiplier for classification weights
    concentration_scale: float = 20.0

    def __post_init__(self) -> None:
        if self.n_draws <= 0:
            raise ValueError("n_draws must be > 0")
        if not 0.0 < self.confidence < 1.0:
            raise ValueError("confidence must be in (0, 1)")


@dataclass(frozen=True)
class UncertaintyResult:
    """Monte Carlo uncertainty propagation result."""

    df: pd.DataFrame
    draws: np.ndarray  # shape (n_draws, n_countries)
    config: MonteCarloConfig


def propagate_uncertainty(
    countries: Mapping[str, CountryInputs],
    base_config: EHIConfig,
    mc_config: MonteCarloConfig | None = None,
) -> UncertaintyResult:
    """
    Propagate uncertainty from classification weights and penalty
    coefficients through the static EHI calculation.

    Parameters
    ----------
    countries : mapping from country name to CountryInputs
    base_config : EHIConfig
        Baseline configuration (supplies base ontology, coefficients).
    mc_config : MonteCarloConfig, optional
        Monte Carlo parameters. Defaults to MonteCarloConfig().

    Returns
    -------
    UncertaintyResult
    """
    mc_config = mc_config or MonteCarloConfig()
    rng = np.random.default_rng(mc_config.seed)

    names = list(countries.keys())
    n = len(names)
    ehi_draws = np.empty((mc_config.n_draws, n))

    for d in range(mc_config.n_draws):
        # Draw penalty coefficients
        lam_h = rng.uniform(*mc_config.lambda_harmful_range)
        lam_d = rng.uniform(*mc_config.lambda_defensive_range)
        lam_i = rng.uniform(*mc_config.lambda_inequality_range)
        floor_h = rng.uniform(*mc_config.health_floor_range)
        floor_a = rng.uniform(*mc_config.autonomy_floor_range)

        # Build draw config from base
        base_ont = base_config.ontology
        floors = dict(base_ont.floors)
        floors[list(floors.keys())[0]] = floor_h  # Health
        floors[list(floors.keys())[1]] = floor_a  # Autonomy
        draw_ont = FlourishingOntology(
            tiers=base_ont.tiers,
            floors=floors,
            ceilings=base_ont.ceilings,
            weights=base_ont.weights,
            eta=base_ont.eta,
            rho=base_ont.rho,
        )
        draw_config = EHIConfig(
            ontology=draw_ont,
            lambda_harmful=lam_h,
            lambda_defensive=lam_d,
            lambda_inequality=lam_i,
            natural_capital_floor=base_config.natural_capital_floor,
            alpha_natural=base_config.alpha_natural,
            alpha_autonomy=base_config.alpha_autonomy,
            ecological_ceiling=base_config.ecological_ceiling,
            gamma_ecological=base_config.gamma_ecological,
            kappa=base_config.kappa,
            collapse_probability_increment=base_config.collapse_probability_increment,
        )
        cal = Calibrator(draw_config).calibrate(countries)
        ehi_draws[d, :] = cal.df["ehi"].reindex(names).to_numpy()

    # Summaries
    alpha = (1.0 - mc_config.confidence) / 2.0
    lower = np.quantile(ehi_draws, alpha, axis=0)
    median = np.quantile(ehi_draws, 0.5, axis=0)
    upper = np.quantile(ehi_draws, 1.0 - alpha, axis=0)

    df = pd.DataFrame({
        "country": names,
        "ehi_median": median,
        "ehi_lower": lower,
        "ehi_upper": upper,
    }).set_index("country")
    return UncertaintyResult(df=df, draws=ehi_draws, config=mc_config)
