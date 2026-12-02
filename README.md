# FCDAM

**Flourishing-Constrained Dynamic Accounting Model**

[![Python](https://img.shields.io/badge/python-3.9%2B-blue.svg)](https://www.python.org/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)
[![Code style: black](https://img.shields.io/badge/code%20style-black-000000.svg)](https://github.com/psf/black)
[![Ruff](https://img.shields.io/endpoint?url=https://raw.githubusercontent.com/astral-sh/ruff/main/assets/badge/v2.json)](https://github.com/astral-sh/ruff)
[![Tests](https://img.shields.io/badge/tests-pytest%20%E2%9C%93-brightgreen.svg)](#testing)

A Python reference implementation of the FCDAM: a computational theory of
economic health that treats GDP as an *instrument* rather than an objective,
decomposes output by its marginal effect on flourishing, and evaluates
economic health as the sustainable capacity to keep flourishing within
feasible ecological and distributional bounds.

---

## Table of contents

- [What is the FCDAM?](#what-is-the-fcdam)
- [Design principles](#design-principles)
- [Features](#features)
- [Installation](#installation)
- [Quick start](#quick-start)
- [Walkthrough](#walkthrough)
  - [1. Calibrate a set of countries](#1-calibrate-a-set-of-countries)
  - [2. Read the decomposition](#2-read-the-decomposition)
  - [3. Propagate uncertainty](#3-propagate-uncertainty)
  - [4. Visualize](#4-visualize)
  - [5. Dynamic EHI](#5-dynamic-ehi)
  - [6. Optimization extension](#6-optimization-extension)
  - [7. Supply your own data](#7-supply-your-own-data)
- [API reference](#api-reference)
- [Bundled data](#bundled-data)
- [Important caveats](#important-caveats)
- [Testing](#testing)
- [Development](#development)
- [Contributing](#contributing)
- [Citation](#citation)
- [Roadmap](#roadmap)
- [License](#license)

---

## What is the FCDAM?

The FCDAM is a structural framework for national accounting that replaces
GDP-as-welfare with a *flourishing-constrained* objective. Its core claims:

1. **GDP is an instrument.** Output contributes to flourishing only through
   the services it delivers; harmful and defensive output can *reduce*
   welfare even as it raises GDP.
2. **Flourishing has tiers.** Some dimensions of flourishing (health,
   autonomy) and some capital stocks (natural capital) are *constraints* that
   cannot be traded off against others. Others (mental health, relationships,
   material security, meaning) are substitutable, with declining
   substitutability.
3. **Sustainability matters.** A one-period flourishing score is not enough;
   economic health is the *sustainable* capacity to keep flourishing within
   feasible ecological and distributional bounds, discounted by resilience.
4. **Distribution is not separable.** Inequality is not an add-on to an
   aggregate; it conditions the effective service flow that production
   delivers.

The **Economic Health Index (EHI)** operationalizes these claims:

```
EHI = U − λ_H·g̃_H − λ_D·g̃_D − λ_I·D − P⁽⁰⁾          (static)
EHI = U^S · Q − λ_H·g̃_H,ext − λ_D·g̃_D,ext − P⁽⁰⁾    (dynamic)
```

where `U` is aggregate flourishing, `g̃_H` / `g̃_D` are harmful and defensive
output shares, `D` is a normalized inequality index, `P⁽⁰⁾` is the Tier-0
constraint penalty, `U^S` is sustainable flourishing, and `Q` is a resilience
factor.

This library implements the arithmetic of that framework — not the empirical
estimation of its parameters. **The bundled inputs are hypothetical.** See
[Bundled data](#bundled-data) and [Important caveats](#important-caveats).

---

## Design principles

These guide every API choice and are worth knowing before you start:

| Principle | What it means in practice |
|---|---|
| **Tiers, not weights, for constraints** | Tier-0 dimensions use a Leontief minimum, not a weighted sum. `alpha_autonomy = 2.0` adds a *penalty*, but the min operator does the conceptual work. |
| **No silent imputation** | Every input must be supplied. Missing or out-of-range values raise `ValueError`; nothing is filled in. |
| **Explicit `rho == 0` limit** | The CES aggregator has a well-defined geometric-mean limit; the code implements it in log space rather than dividing by zero. |
| **Static ≠ dynamic** | `compute_static_ehi` and `compute_dynamic_ehi` return different `EHIResult` shapes; `EHIResult.static` is the flag. The static path uses `U`, the dynamic path uses `U^S`. |
| **Uncertainty is documented, not hidden** | `propagate_uncertainty` propagates *parameter* uncertainty only. The docstring says so, and the README repeats it. |
| **Illustrative means illustrative** | `ILLUSTRATIVE_COUNTRIES` is labelled in the code, docstring, README, and every example. |

---

## Features

- **Flourishing ontology** — three-tier structure with configurable floors, ceilings, weights, and CES substitutability.
- **GDP decomposition** — two-layer representation (welfare-effect categories + imputation flags).
- **Capital stocks** — six stocks (natural, human, social, institutional, physical, knowledge) with explicit constraint vs. productive distinction.
- **Aggregation engine** — Leontief Tier-0, CES/geometric non-Tier-0, tier-weighted combination.
- **Static and dynamic EHI** — with explicit resilience factor and `κ` calibration.
- **Calibration engine** — run the static EHI across any set of country inputs.
- **Monte Carlo uncertainty** — draw from penalty-coefficient and floor ranges; report 90% intervals.
- **Visualization** — bar charts, uncertainty intervals, sensitivity heatmaps, radar profiles, EHI-vs-GDP rank comparison.
- **Reference dynamic programming solver** — for the paper's optimization extension (Section 9).
- **Tested** — `pytest` suite covering the aggregation, EHI, calibration, and constraint logic.

---

## Installation

### Requirements

- Python **3.9+**
- Ubuntu / macOS / Windows (developed and tested on Ubuntu 22.04)
- A C/Fortran toolchain is recommended so that `numpy`/`scipy` can be built
  from source if a wheel is not available for your platform

### From source (recommended)

```bash
git clone https://github.com/<your-org>/fcdam.git
cd fcdam

python3 -m venv .venv
source .venv/bin/activate

pip install --upgrade pip setuptools wheel
pip install -r requirements-dev.txt    # runtime + dev tooling
pip install -e . --no-deps             # editable install; deps already satisfied

pytest -q                              # verify
```

### Minimal runtime install

If you only want the library (no tests, no notebooks):

```bash
pip install -r requirements.txt
pip install -e . --no-deps
```

### Ubuntu system prerequisites

On a fresh Ubuntu 22.04/24.04:

```bash
sudo apt update
sudo apt install -y \
    python3 python3-pip python3-venv python3-dev \
    build-essential \
    libopenblas-dev liblapack-dev gfortran \
    libfreetype6-dev libpng-dev pkg-config
```

### Optional optimization backend

The `[opt]` extra installs `cvxpy` for the (not-yet-implemented) convex
optimization path:

```bash
pip install -e '.[opt]'
```

---

## Quick start

```python
from fcdam import Calibrator, EHIConfig, load_illustrative_countries

countries = load_illustrative_countries()   # hypothetical inputs; see caveats
result = Calibrator(EHIConfig()).calibrate(countries)

print(result.df[["u", "p0", "ehi"]].round(3))
print(result.ranking().round(3))
```

Output (from the illustrative inputs):

```
                    u     p0    ehi
country
Denmark         0.828  0.000  0.739
Germany         0.775  0.000  0.693
United States   0.646  0.000  0.571
...
```

That is the whole point of the library in one call: take a flourishing
vector, a GDP composition, a Gini coefficient, an ecological footprint, and
a natural capital stock; produce a decomposition in which **penalties and
constraint violations are visible separately from the underlying flourishing
level**.

The full walkthrough below shows each component.

---

## Walkthrough

### 1. Calibrate a set of countries

`Calibrator` orchestrates `compute_static_ehi` across a mapping of
`CountryInputs`. `CalibrationResult` carries the tidy table, the config, and
the per-country `EHIResult` objects.

```python
from fcdam import Calibrator, EHIConfig, load_illustrative_countries

countries = load_illustrative_countries()
cal = Calibrator(EHIConfig()).calibrate(countries)

cal.df                   # pandas.DataFrame, one row per country
cal.ranking()            # Series, sorted by EHI descending
cal.descriptor("China")  # 'High' | 'Moderate' | 'Low'
cal.results["China"]     # full EHIResult object
```

`descriptor` is purely algorithmic: `> 0.60` is `High`, `0.40–0.60` is
`Moderate`, `< 0.40` is `Low`. The library makes no cross-universe rank
claims; the ranking is only meaningful within the set you supplied.

### 2. Read the decomposition

Each `EHIResult` exposes every intermediate term so that a low EHI can be
attributed to flourishing, penalties, or constraint violation:

```python
r = cal.results["China"]
print(f"u            = {r.u:.3f}")    # aggregate flourishing
print(f"u0 (Tier 0)  = {r.u0:.3f}")   # Leontief minimum over health & autonomy
print(f"u+ (non-T0)  = {r.u_plus:.3f}")  # CES/geometric over mental, relationships, …
print(f"harmful      = {r.harmful_penalty:.3f}")
print(f"defensive    = {r.defensive_penalty:.3f}")
print(f"inequality   = {r.inequality_penalty:.3f}")
print(f"p0 (Tier 0)  = {r.p0:.3f}")
print(f"ehi          = {r.ehi:.3f}")
```

For China, the low `u0` reflects the autonomy floor violation; the `p0` term
shows how much of the EHI deficit is attributable to that constraint rather
than to the underlying flourishing level.

### 3. Propagate uncertainty

`propagate_uncertainty` draws penalty coefficients and Tier-0 floors from
configurable uniform ranges, reruns the calibration for each draw, and
summarizes the distribution of EHI:

```python
from fcdam import MonteCarloConfig, propagate_uncertainty

mc = propagate_uncertainty(
    countries,
    base_config=EHIConfig(),
    mc_config=MonteCarloConfig(n_draws=10_000, seed=42),
)

print(mc.df.round(3))
#                 ehi_median  ehi_lower  ehi_upper
# country
# Brazil              0.512      0.470      0.557
# China               0.474      0.435      0.517
# ...
```

`UncertaintyResult` also carries `draws` — the raw `(n_draws, n_countries)`
array — for downstream analysis.

> **Scope.** These intervals reflect *parameter* uncertainty over the
> specified ranges. They do not propagate input-data uncertainty (see
> [caveats](#important-caveats)).

### 4. Visualize

All plot functions accept an optional `ax` and return it, so they compose
inside a `matplotlib` figure grid.

```python
import matplotlib.pyplot as plt
from fcdam.viz.plots import (
    plot_ehi_ranking,
    plot_uncertainty_intervals,
    plot_flourishing_radar,
    plot_ranking_comparison,
)

fig, axes = plt.subplots(2, 2, figsize=(14, 9))
plot_ehi_ranking(cal, ax=axes[0, 0])
plot_uncertainty_intervals(mc, ax=axes[0, 1])
plot_flourishing_radar(
    {name: c.flourishing for name, c in countries.items()},
    ax=axes[1, 0],
)
plt.tight_layout()
plt.savefig("fcdam_overview.png", dpi=150)
```

`plot_sensitivity_heatmap` takes a `DataFrame` (rows = countries, columns =
scenarios). See `examples/replicate_paper.py` for how to build one:

```python
from fcdam import Calibrator, EHIConfig, FlourishingOntology

scenarios = {
    "Baseline":  EHIConfig(),
    "rho = -1":  EHIConfig(ontology=FlourishingOntology(rho=-1.0)),
    "rho = 0.5": EHIConfig(ontology=FlourishingOntology(rho=0.5)),
}
sensitivity = pd.DataFrame({
    name: Calibrator(cfg).calibrate(countries).df["ehi"]
    for name, cfg in scenarios.items()
})
```

### 5. Dynamic EHI

The dynamic EHI multiplies *sustainable* flourishing by a resilience factor
and penalizes only the *external* harmful and defensive shares (i.e., the
portion not already transmitted through the state-transition equations):

```python
from fcdam import EHIConfig, compute_dynamic_ehi
from fcdam.core.resilience import ResilienceInputs

resilience = ResilienceInputs(
    forecast_variance=0.04,        # variance of U over the horizon
    benchmark_variance=0.02,       # reference for normalization
    collapse_probability=0.05,     # P(U < U_crit) at some point in horizon
    kappa=5.0,                     # see kappa_from_benchmark
)

r = compute_dynamic_ehi(
    u_sustainable=0.78,
    resilience=resilience,
    harmful_share_external=0.02,
    defensive_share_external=0.05,
    config=EHIConfig(),
)
print(f"Q = {r.q:.3f}   EHI_dynamic = {r.ehi:.3f}")
```

To calibrate `κ` from a benchmark rather than guessing:

```python
from fcdam.core.resilience import kappa_from_benchmark
kappa = kappa_from_benchmark(delta_v_benchmark=0.05, collapse_prob_increment=0.01)
```

The library does not itself compute `U^S` — you supply it, having run whatever
sustainability model you trust. `compute_dynamic_ehi` is the accounting layer
on top.

### 6. Optimization extension

The paper's Section 9 poses a constrained intertemporal problem. This library
provides a **reference discrete-state DP solver**, not a general-purpose
optimizer:

```python
import numpy as np
from fcdam import solve_dynamic_program

# Toy problem: 3 states (low/med/high flourishing), 2 actions (reform/status quo)
def transition(s, a):
    if a == 0:  # reform: moves toward median
        return [(max(0, s - 1), 0.7), (s, 0.3)]
    return [(min(2, s + 1), 0.2), (s, 0.8)]  # status quo: drifts

def reward(s, a):
    return {0: 0.2, 1: 0.5, 2: 0.8}[s] - 0.05 * (a == 0)

result = solve_dynamic_program(
    n_states=3, n_actions=2,
    transition=transition, reward=reward,
    horizon=20, discount=0.95,
)
print(result.policy)             # shape (T, n_states)
print(result.best_initial_state, result.best_initial_value)
```

For higher-dimensional problems, the paper's Section 9 recommends approximate
DP, model-predictive control, or safe/constrained RL. The DP module is a
correctness reference, not a scalable optimizer.

### 7. Supply your own data

Construct a `CountryInputs` (from `fcdam.data.illustrative`) directly. Both
`FlourishingVector` and `GDPComposition` validate their inputs at construction
time:

```python
from fcdam import GDPComposition
from fcdam.core.flourishing import FlourishingDimension, FlourishingVector
from fcdam.data.illustrative import CountryInputs

my_country = CountryInputs(
    name="Example",
    flourishing=FlourishingVector(values={
        FlourishingDimension.HEALTH:        0.80,
        FlourishingDimension.AUTONOMY:      0.75,
        FlourishingDimension.MENTAL:        0.70,
        FlourishingDimension.RELATIONSHIPS: 0.65,
        FlourishingDimension.MATERIAL:      0.72,
        FlourishingDimension.MEANING:       0.68,
    }),
    gdp=GDPComposition(
        enabling=0.30, defensive=0.10, harmful=0.03, neutral=0.57,
    ),
    gini=31.0,
    ecological_footprint=2.1,
    natural_capital=0.62,
)

from fcdam import Calibrator, EHIConfig
result = Calibrator(EHIConfig()).calibrate({"Example": my_country})
print(result.df.round(3))
```

If your data does not satisfy the ontologies' ranges — e.g., a flourishing
dimension outside `[0, 1]` or a Gini outside `[0, 100]` — the constructors
raise rather than silently rescaling. Rescale explicitly before constructing
the vector; the library will not do it for you.

---

## API reference

The public API is exported from `fcdam`. The subsections below group by
module for readers navigating the source.

### `fcdam.core.flourishing`

| Symbol | Kind | Purpose |
|---|---|---|
| `Tier` | Enum | `CONSTRAINTS` / `CORE` / `HIGHER` |
| `FlourishingDimension` | Enum | health, autonomy, mental, relationships, material, meaning, *character* (theory only) |
| `FlourishingOntology` | dataclass | tiers, floors, ceilings, weights, `eta`, `rho`; validates constraints |
| `FlourishingVector` | dataclass | the six operationalized dimensions in `[0, 1]` |
| `DEFAULT_TIERS`, `OPERATIONAL_DIMENSIONS` | constants | the paper's baseline assignment |

### `fcdam.core.gdp`

| Symbol | Kind | Purpose |
|---|---|---|
| `GDPCategory` | Enum | `E` (enabling), `D` (defensive), `H` (harmful), `N` (neutral), `R` (residual) |
| `ImputationFlag` | Enum | `Ih` (housing), `If` (informal), `NM` (non-market) |
| `GDPComposition` | dataclass | Layer-1 shares (sum to 1) + Layer-2 flags |
| `GDPDecomposition` | dataclass | absolute levels; `.as_composition()` converts |

### `fcdam.core.capitals`

| Symbol | Kind | Purpose |
|---|---|---|
| `CapitalStock` | Enum | natural, human, social, institutional, physical, knowledge |
| `CapitalVector` | dataclass | all six in `[0, 1]` |
| `PRODUCTIVE_STOCKS`, `CONSTRAINT_STOCKS` | constants | separates institutional (productive) from natural (constraint) |
| `capital_step` | function | one-step capital dynamics (equation 6) |

### `fcdam.core.constraints`

| Symbol | Kind | Purpose |
|---|---|---|
| `FloorConstraint` | dataclass | violation when `observed < floor`, normalized by `floor` |
| `CeilingConstraint` | dataclass | violation when `observed > ceiling`, normalized by `ceiling` |
| `compute_feasibility_penalty` | function | sums normalized squared violations across a list |

### `fcdam.core.aggregation`

| Symbol | Kind | Purpose |
|---|---|---|
| `normalize_dimension` | function | min-max normalization with clamping |
| `tier0_component` | function | Leontief minimum over Tier-0 dimensions |
| `non_tier0_component` | function | CES aggregator with explicit `rho == 0` geometric mean |
| `aggregate_flourishing` | function | `U = U_0^eta · U_+^(1-eta)`; returns `(U, U_0, U_+)` |

### `fcdam.core.resilience`

| Symbol | Kind | Purpose |
|---|---|---|
| `ResilienceInputs` | dataclass | forecast variance, benchmark, collapse probability, `kappa` |
| `resilience_factor` | function | `Q = 1 / (1 + V~ + kappa·pi_collapse)` |
| `kappa_from_benchmark` | function | derive `kappa` from a benchmark `(ΔV~, ΔP)` pair |

### `fcdam.core.ehi`

| Symbol | Kind | Purpose |
|---|---|---|
| `EHIConfig` | dataclass | all `lambda_*`, `alpha_*`, floor / ceiling thresholds |
| `EHIResult` | dataclass | `ehi`, `u`, `u0`, `u_plus`, `q`, `p0`, penalties, `static` |
| `compute_static_ehi` | function | equation (23) |
| `compute_dynamic_ehi` | function | equation (24) — caller supplies `U^S` and `ResilienceInputs` |
| `compute_aggregate_flourishing` | function | alias for `aggregate_flourishing` |

### `fcdam.core.dynamic`

| Symbol | Kind | Purpose |
|---|---|---|
| `service_flow` | function | equations (9)–(10): `S^eff` from capital, enabling/harmful GDP, inequality |
| `flourishing_step` | function | equation (8): one-step flourishing production |

### `fcdam.data`

| Symbol | Kind | Purpose |
|---|---|---|
| `CountryInputs` | dataclass | one country's flourishing, GDP, Gini, footprint, natural capital |
| `ILLUSTRATIVE_COUNTRIES`, `load_illustrative_countries` | constant / function | **hypothetical** inputs (Table 5) |
| `ClassificationMatrix`, `CLASSIFICATION_MATRIX`, `load_classification_matrix` | class / constant / function | sector-by-category weights and protocols (Tables 2–3) |
| `SOURCE_REGISTRY` | mapping | construct → authoritative source (Appendix A) |

### `fcdam.calibration`

| Symbol | Kind | Purpose |
|---|---|---|
| `Calibrator` | class | orchestrates `compute_static_ehi` across a mapping |
| `CalibrationResult` | dataclass | `.df`, `.ranking()`, `.descriptor()`, `.results` |

### `fcdam.uncertainty`

| Symbol | Kind | Purpose |
|---|---|---|
| `MonteCarloConfig` | dataclass | draws, seed, confidence, ranges |
| `UncertaintyResult` | dataclass | `.df` (median / lower / upper), `.draws`, `.config` |
| `propagate_uncertainty` | function | reruns calibration under parameter draws |

### `fcdam.viz.plots`

| Function | Purpose |
|---|---|
| `plot_ehi_ranking` | horizontal bar chart with High/Moderate/Low color bands |
| `plot_uncertainty_intervals` | median with 90% error bars |
| `plot_sensitivity_heatmap` | `DataFrame` → annotated heatmap |
| `plot_flourishing_radar` | radar chart across the six operationalized dimensions |
| `plot_ranking_comparison` | dumbbell of EHI vs. GDP ranks |

### `fcdam.optimization`

| Symbol | Kind | Purpose |
|---|---|---|
| `solve_dynamic_program` | function | finite-horizon discounted DP with constraint mask |
| `DPResult` | dataclass | `value_function`, `policy`, `best_initial_state`, `best_initial_value` |

---

## Bundled data

`ILLUSTRATIVE_COUNTRIES` contains **hypothetical** inputs for six countries
(Denmark, Germany, United States, India, Brazil, China). They are not
empirical observations. Their purpose is to let anyone reproduce the paper's
calibration arithmetic and substitute their own data.

The bundled `CLASSIFICATION_MATRIX` (Table 2) and `SOURCE_REGISTRY`
(Appendix A) are illustrative too, but they document the *real* data sources
the paper recommends — each entry names an authoritative dataset
(WHO GHED, IHME GBD, OECD, World Bank WDI, Global Footprint Network, etc.)
and the estimation rule that would convert it into FCDAM inputs.

To use the library for a real analysis:

1. Fetch each input from the source named in `SOURCE_REGISTRY`.
2. Build a `FlourishingVector` from the six operationalized dimensions.
3. Build a `GDPComposition` from the sector decomposition in
   `CLASSIFICATION_MATRIX`.
4. Construct `CountryInputs` and pass to `Calibrator`.

The library will not do the empirical work for you; the bundled data
deliberately does not, and the `SOURCE_REGISTRY` explains where the real
inputs live.

---

## Important caveats

- **The illustrative inputs are not empirical.** Every calibration table
  produced from `ILLUSTRATIVE_COUNTRIES` is arithmetic on hypothetical
  numbers.
- **The static EHI is one-period.** It does not exercise the dynamic
  components (`U^S`, `Q`). For multi-period work, use
  `compute_dynamic_ehi` with your own `U^S` and `ResilienceInputs`.
- **`propagate_uncertainty` propagates parameter uncertainty only** — over
  the ranges declared in `MonteCarloConfig`. It does not propagate
  input-data uncertainty; that would require a Bayesian hierarchical model
  over all inputs, which the library does not implement.
- **The DP solver is a reference, not an optimizer.** It is correct for
  small discrete state-action spaces and is intended to make the paper's
  optimization extension executable. It is not a scalable solver.
- **`CalibrationResult.descriptor` is a fixed threshold rule.** `High`
  means `> 0.60` on this particular EHI scale; the thresholds are not
  intended as externally valid welfare classifications.
- **`character` is in the ontology but not in the operationalized vector.**
  This is deliberate: the paper retains it as a theoretical dimension
  pending adequate measurement infrastructure.

---

## Testing

```bash
pytest -q            # full suite
pytest -q --cov      # with coverage (pytest-cov is in requirements-dev.txt)
```

The suite covers:

| File | Scope |
|---|---|
| `tests/test_flourishing.py` | ontology, tier assignment, `FlourishingVector` validation |
| `tests/test_gdp.py` | share-sum validation, `GDPDecomposition.as_composition` |
| `tests/test_aggregation.py` | normalization clamping, Leontief min, geometric-mean limit, bounds |
| `tests/test_ehi.py` | EHI range, autonomy violation, `static` flag |
| `tests/test_calibration.py` | ordering, descriptor, end-to-end run |

---

## Development

```bash
# one-time
pip install -r requirements-dev.txt
pip install -e . --no-deps
pre-commit install        # if you adopt pre-commit; not bundled

# day-to-day
make test                 # pytest -q
make format               # black fcdam tests examples
make lint                 # ruff check fcdam tests examples
make example              # run examples/basic_usage.py
make replicate            # run examples/replicate_paper.py
```

VS Code users: opening the repository folder picks up
`.vscode/settings.json`, which selects the venv interpreter, enables pytest
discovery, and configures black + ruff. Launch configs for both examples
and the test suite are provided in `.vscode/launch.json`.

---

## Contributing

Pull requests are welcome. Before submitting:

1. **Run the suite.** `make test` must pass.
2. **Format and lint.** `make format && make lint` should be clean.
3. **Update tests.** Any change to `fcdam/core/*` should come with a test in
   `tests/` that fails without the change.
4. **Respect the design principles.** Silent imputation, undocumented
   uncertainty, or collapsing static and dynamic paths into one function
   will be declined.
5. **Preserve the illustrative label.** Any new bundled data must be marked
   as hypothetical in the docstring, in `README.md`, and in
   `ILLUSTRATIVE_COUNTRIES`'s module header.

For larger changes, open an issue first so we can agree on scope.

### Reporting bugs

Include: the Python version, the library version (`fcdam.__version__`), the
smallest input that reproduces the issue, and the full traceback. If the bug
is in `CalibrationResult.df`, paste the relevant rows.

---

## Citation

If you use this library in academic work, please cite the FCDAM paper:

```bibtex
@article{fcdam2024,
  title  = {The Flourishing-Constrained Dynamic Accounting Model},
  author = {FCDAM Contributors},
  year   = {2024},
  note   = {Reference implementation available at
            \url{https://github.com/<your-org>/fcdam}}
}
```

Replace the placeholder fields with the paper's final bibliographic details.

---

## Roadmap

Tracked in [Issues](https://github.com/<your-org>/fcdam/issues). Current
priorities:

- [ ] **Bayesian uncertainty** — replace the uniform-draw `propagate_uncertainty`
      with a hierarchical model over input-data uncertainty (Section 5.3 of
      the paper).
- [ ] **Approximate DP / MPC** — extend `fcdam.optimization` beyond the
      reference solver for realistically-sized state spaces.
- [ ] **Longitudinal calibration** — support country-year panel inputs and
      multiple calibration years.
- [ ] **Data adapters** — thin wrappers around `SOURCE_REGISTRY` endpoints
      (WHO GHO, World Bank WDI, OECD) to fetch real inputs.
- [ ] **Sensitivity diagnostics** — Sobol indices for the calibration
      parameters, in addition to the current heatmap scenarios.

---

## License

MIT. See [LICENSE](LICENSE).

---

<p align="center">
  <em>GDP is an instrument. Flourishing is the objective.</em>
</p>


---

## Notes on this README

A few choices worth flagging, in case you want to adjust:

1. **The badges are static.** They don't claim CI status the repository doesn't have. Once you add a GitHub Actions workflow, swap the `Tests` badge for the real status endpoint.

2. **The "Design principles" table is not in the original spec** but is the honest way to expose the load-bearing decisions (Leontief tier-0, no silent imputation, explicit `rho == 0`, static ≠ dynamic) that a reader will otherwise discover only by reading the source. If you'd rather keep the README slimmer, this is the section to cut.

3. **The "Important caveats" section is mandatory, not optional.** The paper itself labels the calibration illustrative throughout; the library preserves that. Removing the caveats from the README would be the one edit that changes what the library *claims to be*.

4. **`ResilienceInputs` and `CountryInputs` are documented at their module paths** (`fcdam.core.resilience`, `fcdam.data.illustrative`) because they are not re-exported from top-level `fcdam`. That's faithful to the code, not a documentation choice. If you want the README to be simpler, the fix is to add them to `fcdam/__init__.py` and then update the examples — not to document a shorter path that doesn't work.

5. **The "Supply your own data" example constructs `CountryInputs` directly** rather than relying on a helper, because that's the actual path a user must take. It also demonstrates the failure mode (out-of-range values raise) as a feature, not a bug.

6. **Placeholders** (`<your-org>`, the BibTeX `note` URL) are the only things that require editing before publication. Everything else is copy-paste ready.