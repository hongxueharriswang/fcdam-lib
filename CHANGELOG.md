# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/),
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

### Planned
- Bayesian uncertainty propagation replacing the uniform-draw propagator.
- Approximate DP / MPC backend for the optimization extension.
- Longitudinal panel support.
- Data adapters for `SOURCE_REGISTRY` endpoints.
- Sobol sensitivity indices in addition to the scenario heatmap.
- A first-class `constraint_breakdown` method on `EHIResult`.

### Known issues
- `propagate_uncertainty`'s docstring claims Dirichlet and truncated-normal
  draws; the v0.1.0 implementation draws uniformly. See
  `USER_GUIDE.md#part-iv--common-pitfalls`.
- `propagate_uncertainty` assigns Health and Autonomy floors by positional
  index, which is fragile for custom `FlourishingOntology.floors` mappings.
- `MonteCarloConfig.concentration_scale` is declared but unused.

## [0.1.0] — 2024-01-01

### Added
- Core flourishing ontology (`fcdam.core.flourishing`) with three-tier
  structure, configurable floors, ceilings, weights, `eta`, and `rho`.
- GDP decomposition (`fcdam.core.gdp`) with Layer-1 welfare-effect categories
  and Layer-2 imputation flags.
- Capital stocks (`fcdam.core.capitals`) with six stocks, constraint vs.
  productive distinction, and one-step dynamics.
- Constraint classes (`fcdam.core.constraints`) for floors and ceilings with
  normalized squared violation penalties.
- Aggregation engine (`fcdam.core.aggregation`) with Leontief Tier-0,
  CES/geometric non-Tier-0, and tier-weighted combination.
- Resilience factor (`fcdam.core.resilience`) with `kappa_from_benchmark`.
- Static and dynamic EHI (`fcdam.core.ehi`) with full attribution on
  `EHIResult`.
- Illustrative country inputs, classification matrix, and source registry
  (`fcdam.data.*`).
- Calibration engine (`fcdam.calibration.calibrate`) returning a tidy
  `CalibrationResult`.
- Monte Carlo uncertainty propagation (`fcdam.uncertainty.monte_carlo`).
- Visualization helpers (`fcdam.viz.plots`) for bar charts, uncertainty
  intervals, sensitivity heatmaps, radar profiles, and rank comparison.
- Reference dynamic programming solver (`fcdam.optimization.dp`).
- Test suite covering aggregation, EHI, GDP validation, and calibration.
- `examples/basic_usage.py` and `examples/replicate_paper.py`.

### Documentation
- `README.md` — what the library is, install, quick start, API index.
- `USER_GUIDE.md` — research workflows, interpretation, extension recipes.
- `TUTORIAL.md` — theory and library from the ground up.

[Unreleased]: https://github.com/‹your-org›/fcdam/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/‹your-org›/fcdam/releases/tag/v0.1.0