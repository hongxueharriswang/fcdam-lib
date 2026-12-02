"""
FCDAM: Flourishing-Constrained Dynamic Accounting Model.

A computational theory of economic health that treats GDP as an instrument
rather than an objective, decomposes output by marginal effect on flourishing,
and evaluates economic health as the sustainable capacity to keep flourishing
within feasible ecological and distributional bounds.

Public API
----------
Core types
    FlourishingVector, FlourishingOntology, Tier, FlourishingDimension
    GDPComposition, GDPCategory, ImputationFlag
    CapitalVector, CapitalStock
    FloorConstraint, CeilingConstraint
Calibration
    EHIConfig, Calibrator, CalibrationResult
    compute_static_ehi, compute_dynamic_ehi, compute_aggregate_flourishing
Uncertainty
    MonteCarloConfig, propagate_uncertainty, UncertaintyResult
Data
    load_illustrative_countries, load_classification_matrix, SOURCE_REGISTRY
Optimization
    solve_dynamic_program
"""

from fcdam.core.flourishing import (
    FlourishingDimension,
    FlourishingOntology,
    FlourishingVector,
    Tier,
)
from fcdam.core.gdp import (
    GDPCategory,
    GDPComposition,
    GDPDecomposition,
    ImputationFlag,
)
from fcdam.core.capitals import CapitalStock, CapitalVector
from fcdam.core.constraints import (
    CeilingConstraint,
    FloorConstraint,
    compute_feasibility_penalty,
)
from fcdam.core.aggregation import (
    aggregate_flourishing,
    non_tier0_component,
    normalize_dimension,
    tier0_component,
)
from fcdam.core.resilience import resilience_factor
from fcdam.core.ehi import (
    EHIConfig,
    compute_aggregate_flourishing,
    compute_dynamic_ehi,
    compute_static_ehi,
)
from fcdam.data.illustrative import (
    ILLUSTRATIVE_COUNTRIES,
    load_illustrative_countries,
)
from fcdam.data.classification import (
    CLASSIFICATION_MATRIX,
    ClassificationMatrix,
    load_classification_matrix,
)
from fcdam.data.sources import SOURCE_REGISTRY
from fcdam.calibration.calibrate import (
    CalibrationResult,
    Calibrator,
)
from fcdam.uncertainty.monte_carlo import (
    MonteCarloConfig,
    UncertaintyResult,
    propagate_uncertainty,
)
from fcdam.optimization.dp import solve_dynamic_program

__version__ = "0.1.0"

__all__ = [
    # Flourishing
    "FlourishingDimension",
    "FlourishingOntology",
    "FlourishingVector",
    "Tier",
    # GDP
    "GDPCategory",
    "GDPComposition",
    "GDPDecomposition",
    "ImputationFlag",
    # Capitals
    "CapitalStock",
    "CapitalVector",
    # Constraints
    "CeilingConstraint",
    "FloorConstraint",
    "compute_feasibility_penalty",
    # Aggregation
    "aggregate_flourishing",
    "non_tier0_component",
    "normalize_dimension",
    "tier0_component",
    # Resilience
    "resilience_factor",
    # EHI
    "EHIConfig",
    "compute_aggregate_flourishing",
    "compute_dynamic_ehi",
    "compute_static_ehi",
    # Data
    "ILLUSTRATIVE_COUNTRIES",
    "load_illustrative_countries",
    "CLASSIFICATION_MATRIX",
    "ClassificationMatrix",
    "load_classification_matrix",
    "SOURCE_REGISTRY",
    # Calibration
    "CalibrationResult",
    "Calibrator",
    # Uncertainty
    "MonteCarloConfig",
    "UncertaintyResult",
    "propagate_uncertainty",
    # Optimization
    "solve_dynamic_program",
]
