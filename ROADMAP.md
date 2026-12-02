# Roadmap

This document describes where the FCDAM library is going. It is
indicative, not contractual. Priorities shift with user needs and
contributor capacity.

## Current status (v0.1.0)

The library implements the static and dynamic EHI, the full
decomposition, the calibration engine, uncertainty propagation,
visualization, and a reference DP solver. The bundled illustrative
data and the classification matrix make the paper's arithmetic
reproducible.

**Known limitations** are tracked in `CHANGELOG.md` under "Known issues".

## Near-term (next 6 months)

### 1. Correctness and honesty fixes
- Fix the `propagate_uncertainty` docstring vs. behavior mismatch
  (uniform draws, not Dirichlet/truncated normal). Either update the
  docstring or implement the described draws — we prefer the latter.
- Replace the positional-index floor assignment in
  `propagate_uncertainty` with a lookup by dimension enum.
- Either use `MonteCarloConfig.concentration_scale` (Dirichlet draws)
  or remove it.
- **Impact:** removes documented caveats and unblocks the "no known
  issues" state. **Effort:** small.

### 2. `constraint_breakdown` on `EHIResult`
- A first-class method returning which constraints bind and by how
  much, matching the reconstruction pattern in `USER_GUIDE.md`.
- **Impact:** high — constraint binding analysis is the most
  policy-relevant output, and currently users reconstruct it by hand.
- **Effort:** small.

### 3. `EHIConfig.to_json()` / `from_json()`
- Round-trip serialization for reproducibility workflows.
- **Impact:** high — the reproducibility workflow in `USER_GUIDE.md`
  needs this and currently uses a hand-written helper.
- **Effort:** small.

## Medium-term (next 12 months)

### 4. Bayesian uncertainty propagation
- Replace or supplement `propagate_uncertainty` with a hierarchical
  model over input-data and parameter uncertainty.
- Requires choosing an inference backend (PyMC, NumPyro, or Stan) and
  deciding whether to make it a hard dependency or an optional extra.
- **Impact:** high — the current uniform-draw propagator is honest but
  limited. **Effort:** large. **Blocked on:** design discussion.

### 5. Longitudinal panel support
- A `PanelCalibrator` or `calibrate_panel` that takes a DataFrame with
  a (country, year) index and returns a tidy panel of results.
- **Impact:** high — most empirical work is panel work, and the
  current loop-in-user-code pattern is error-prone.
- **Effort:** medium.

### 6. Data adapters
- Thin wrappers around `SOURCE_REGISTRY` endpoints (WHO GHO, World
  Bank WDI, OECD, Global Footprint Network) that fetch, cache, and
  return `CountryInputs`.
- Each adapter lives in `fcdam/data/adapters/<source>.py` with its
  own `requirements-adapters.txt`.
- **Impact:** high — the biggest friction in adopting the library for
  empirical work is data plumbing. **Effort:** large. **Blocked on:**
  deciding on caching and rate-limit policy.

### 7. Approximate DP / MPC backend
- Extend `fcdam.optimization` beyond the reference discrete-state
  solver with an approximate DP backend (fitted value iteration) and
  an MPC wrapper.
- Optional extras: `.[opt]` adds the approximate-DP backend,
  `.[opt-mpc]` adds the MPC dependencies.
- **Impact:** medium — the DP extension is underused because the
  bundled solver is too small. **Effort:** large.

## Long-term (12+ months)

### 8. Sensitivity diagnostics
- Sobol indices for EHI with respect to each calibration parameter.
- Replaces the current scenario heatmap with a quantitative
  decomposition of variance.
- **Impact:** medium. **Effort:** medium.

### 9. Cross-language bindings
- R and Julia bindings via `rpy2` / `PyCall`, or a reimplementation
  in Julia if the FCDAM community grows there.
- **Impact:** speculative. **Effort:** large.

### 10. Validation against the paper's published numbers
- A `docs/validation.md` that reproduces every number in the paper's
  Section 6 tables from the bundled inputs, and asserts equality in
  the test suite.
- **Impact:** high for credibility. **Effort:** small once the paper's
  final numbers are available.

## How to influence the roadmap

- **Vote on issues.** Reactions on existing issues (👍) help us
  prioritize.
- **Open a Discussion** for a substantial new feature before opening
  a PR.
- **Contribute a PR** for any roadmap item. See `CONTRIBUTING.md`.

## What is not on the roadmap

- **Empirical data acquisition and classification.** The library
  will provide adapters, but the classification decisions are
  research choices, not library features.
- **A general-purpose optimizer.** The library's scope is the FCDAM,
  not numerical optimization. Use a dedicated solver.
- **Cross-language parity on all features.** Python is the reference
  implementation; bindings will be selective.