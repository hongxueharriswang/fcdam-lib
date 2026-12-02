# FCDAM User Guide

**A working guide for researchers and developers using the FCDAM library**

Version: 0.1.0
Last updated: {date}

---

## Table of contents

- [Who this guide is for](#who-this-guide-is-for)
- [How to read this guide](#how-to-read-this-guide)
- [Part I — Conceptual orientation](#part-i--conceptual-orientation)
  - [The framework in one page](#the-framework-in-one-page)
  - [What the library computes and what it doesn't](#what-the-library-computes-and-what-it-doesnt)
  - [The seven objects you will touch](#the-seven-objects-you-will-touch)
  - [Dependency graph of the package](#dependency-graph-of-the-package)
- [Part II — Research workflows](#part-ii--research-workflows)
  - [Setting up a reproducible environment](#setting-up-a-reproducible-environment)
  - [Preparing your data](#preparing-your-data)
  - [Workflow 1: Single-country deep dive](#workflow-1-single-country-deep-dive)
  - [Workflow 2: Cross-country comparison](#workflow-2-cross-country-comparison)
  - [Workflow 3: Longitudinal panel](#workflow-3-longitudinal-panel)
  - [Workflow 4: Counterfactual and scenario analysis](#workflow-4-counterfactual-and-scenario-analysis)
  - [Workflow 5: Constraint binding analysis](#workflow-5-constraint-binding-analysis)
  - [Workflow 6: Uncertainty analysis](#workflow-6-uncertainty-analysis)
  - [Workflow 7: Dynamic EHI](#workflow-7-dynamic-ehi)
  - [Workflow 8: Optimization experiments](#workflow-8-optimization-experiments)
- [Part III — Interpreting outputs](#part-iii--interpreting-outputs)
  - [Reading `EHIResult`](#reading-ehiresult)
  - [Reading `CalibrationResult`](#reading-calibrationresult)
  - [Reading `UncertaintyResult`](#reading-uncertaintyresult)
  - [What the ranking means and does not mean](#what-the-ranking-means-and-does-not-mean)
  - [Sanity checks before you publish](#sanity-checks-before-you-publish)
- [Part IV — Common pitfalls](#part-iv--common-pitfalls)
- [Part V — Extending the library](#part-v--extending-the-library)
  - [Adding a flourishing dimension](#adding-a-flourishing-dimension)
  - [Adding a constraint type](#adding-a-constraint-type)
  - [Adding a capital stock](#adding-a-capital-stock)
  - [Adding an aggregator](#adding-an-aggregator)
  - [Wrapping a new data source](#wrapping-a-new-data-source)
  - [Replacing the uncertainty propagator](#replacing-the-uncertainty-propagator)
- [Part VI — Testing your extensions](#part-vi--testing-your-extensions)
- [Part VII — Performance and scaling](#part-vii--performance-and-scaling)
- [Part VIII — Reproducibility practices](#part-viii--reproducibility-practices)
- [Part IX — FAQ](#part-ix--faq)
- [Part X — Getting help](#part-x--getting-help)

---

## Who this guide is for

You will get the most out of this guide if you are:

- **A researcher** who needs to compute FCDAM quantities on your own data,
  interpret them correctly, and defend your choices in a paper.
- **A developer** who has forked the library and needs to add a dimension, a
  constraint, a data source, or a different uncertainty model without
  breaking the invariants the test suite enforces.
- **An instructor** preparing a course that uses the FCDAM as a teaching
  instrument for national accounting.

If you have never run the library, start with the README's Quick start, then
come back here. This guide assumes you can already `pip install -e .` and
`import fcdam`.

---

## How to read this guide

The guide is organized by *what you are trying to do*, not by module. If you
are new, read Part I and Part III first — the conceptual orientation and the
interpretation notes are what most researchers get wrong on a first pass. If
you are extending the library, Parts IV–VI are your home.

Conventions used throughout:

> **Researcher note** — guidance on using the library in published work.

> **Developer note** — guidance on the internals and how to change them
> safely.

> **Caveat** — a real limitation or documented mismatch that affects results.

---

## Part I — Conceptual orientation

### The framework in one page

The FCDAM treats national economic performance as a **flourishing-constrained
dynamic accounting problem**. Three structural claims distinguish it from
welfare-adjusted GDP:

1. **Two-tier flourishing.** Health and autonomy are *constraints* (Tier 0);
   mental health, relationships, material security are *core constituents*
   (Tier 1); meaning is *higher-order* (Tier 2). Substitution is permitted
   within Tier 1 and Tier 2 but not across the Tier-0 boundary.

2. **Output decomposition.** GDP is partitioned into enabling (`g^E`),
   defensive (`g^D`), harmful (`g^H`), neutral (`g^N`), and residual (`g^R`)
   shares. Only `g^E` contributes positively to flourishing; `g^H` and `g^D`
   are penalized directly.

3. **Sustainability.** A one-period flourishing score is not economic
   health. Health is the *sustainable* capacity to keep flourishing within
   feasible ecological and distributional bounds, discounted by a resilience
   factor `Q` that penalizes forecast variance and collapse risk.

The **Economic Health Index** operationalizes these claims:

```
Static:  EHI = U − λ_H·g̃_H − λ_D·g̃_D − λ_I·D − P⁽⁰⁾
Dynamic: EHI = U^S · Q − λ_H·g̃_H,ext − λ_D·g̃_D,ext − P⁽⁰⁾
```

The aggregation `U` is itself two-tier:

```
U_0 = min_k z_k                              over Tier-0 dimensions (Leontief)
U_+ = CES(z_k, w_k, ρ)                       over non-Tier-0 dimensions
U   = U_0^η · U_+^(1−η)                      tier-weighted combination
```

where `z_k = clip((F_k − floor_k) / (ceiling_k − floor_k), 0, 1)` is the
min-max-normalized flourishing dimension.

The three parameters that control the shape of `U`:

| Parameter | Effect | Default | Useful range |
|---|---|---|---|
| `η` (eta) | Tier-0 vs. non-Tier-0 balance | 0.4 | 0.0 = pure non-Tier-0; 1.0 = pure Leontief |
| `ρ` (rho) | CES substitutability | 0.0 (geometric mean) | −1.0 = complements; 0.5 = close substitutes |
| `weights[k]` | Relative weight within non-Tier-0 | equal | must sum to 1 |

### What the library computes and what it doesn't

The library **computes**:

- The aggregation `U`, `U_0`, `U_+`.
- The constraint penalty `P⁽⁰⁾` from floor and ceiling violations.
- The static and dynamic EHI, given the inputs.
- Uncertainty intervals under user-specified parameter ranges.
- A reference DP solution for a finite discrete MDP.

The library **does not compute**:

- **Empirical inputs.** Flourishing dimensions, GDP composition, Gini,
  ecological footprint, natural capital stock, `U^S`, `ResilienceInputs`.
  You supply all of these. `SOURCE_REGISTRY` tells you where to look.
- **Sustainable flourishing `U^S`.** You compute it with whatever
  sustainability model you trust; `compute_dynamic_ehi` is the accounting
  layer on top.
- **Bayesian posterior over parameters.** `propagate_uncertainty` draws from
  uniform ranges. It is not a posterior sampler.
- **Cross-country rank claims beyond your supplied set.** `ranking()` is
  meaningful only within the set you pass to `Calibrator`.

> **Researcher note.** The most common first-paper mistake is to present
> `Calibrator(...).calibrate(ILLUSTRATIVE_COUNTRIES)` output as if it were
> a real cross-country comparison. It is arithmetic on hypothetical
> numbers. The library makes this clear everywhere, but reviewers will not
> forgive it if you miss it.

### The seven objects you will touch

Most users will only ever construct these seven. Everything else is
internal.

| Object | Module | Constructed by | What it holds |
|---|---|---|---|
| `FlourishingVector` | `core.flourishing` | you | six operationalized dimensions in `[0,1]` |
| `GDPComposition` | `core.gdp` | you | Layer-1 shares (sum to 1) + Layer-2 flags |
| `CountryInputs` | `data.illustrative` | you | everything a country needs |
| `EHIConfig` | `core.ehi` | you (with defaults) | all penalty coefficients and thresholds |
| `Calibrator` | `calibration.calibrate` | you | orchestrates the static calibration |
| `CalibrationResult` | `calibration.calibrate` | `Calibrator.calibrate()` | tidy table + per-country `EHIResult` |
| `EHIResult` | `core.ehi` | `compute_*_ehi` | every intermediate value |

The config objects are `frozen=True` dataclasses — you cannot mutate them
after construction. This is deliberate: it prevents accidental state sharing
across scenarios. To vary a parameter, construct a new `EHIConfig`.

### Dependency graph of the package

Useful for developers adding modules — the graph is acyclic and the
direction is enforced by import discipline:

```
core.flourishing       (leaf)
core.gdp               (leaf)
core.capitals          (leaf)
core.constraints       (leaf)
core.resilience        (leaf)
core.aggregation       → core.flourishing
core.ehi               → core.aggregation, core.capitals, core.constraints,
                         core.flourishing, core.gdp, core.resilience
core.dynamic           → core.capitals, core.flourishing
data.illustrative      → core.flourishing, core.gdp
data.classification    (leaf)
data.sources           (leaf)
calibration            → core.ehi, data.illustrative
uncertainty            → calibration, core.ehi, core.flourishing,
                         data.illustrative
viz                    → calibration, core.flourishing, uncertainty
optimization           (leaf, numpy only)
```

> **Developer note.** `core` must never import from `data`, `calibration`,
> `uncertainty`, `viz`, or `optimization`. The dependency arrow points *from*
> the higher layers *toward* `core`, never the reverse. If you find yourself
> needing a `core` module to import from `data`, the right fix is to move
> the shared code into `core` (or into a new leaf module) rather than
> reversing the arrow.

---

## Part II — Research workflows

### Setting up a reproducible environment

For any analysis you intend to publish, do three things the README does not
emphasize:

**1. Pin the environment.** After `pip install -e . --no-deps`, freeze:

```bash
pip freeze > requirements.lock
```

Commit `requirements.lock` alongside your analysis scripts. New
environments that must reproduce your numbers install from the lock file:

```bash
pip install -r requirements.lock
pip install -e . --no-deps
```

**2. Record the library version.** `fcdam.__version__` is exported. Log it
in your analysis output header:

```python
import fcdam
print(f"# fcdam {fcdam.__version__}")
```

**3. Seed every stochastic call.** `MonteCarloConfig(seed=...)` is the only
stochastic entry point, but seed it explicitly even for exploratory runs —
you will want to rerun them.

> **Caveat.** The library itself does not pin `numpy` / `scipy` / `pandas`
> at the patch level. Two researchers on `numpy 1.26.0` and `numpy 1.26.4`
> will usually get bit-identical results, but not always — float ordering
> in `np.sum` over CES aggregators can differ across BLAS backends. If
> exact reproduction matters, use the lock file, not the `>=` in
> `pyproject.toml`.

### Preparing your data

This is the highest-friction part of any research project using the library,
because **the library will not fill in missing values, rescale out-of-range
values, or interpolate gaps**. Every input must be supplied and must be in
range. Plan for this.

The four preparation steps, in order:

**Step 1 — Rescale to `[0, 1]` for flourishing dimensions and capital
stocks.** The library expects normalized values. How you normalize is a
research decision, and it affects results through the floors and ceilings in
`FlourishingOntology`. Document your choice. A defensible default is
min-max over a fixed reference set (e.g., the panel you will analyze) with
`floor=0` and `ceiling=1`, but `FlourishingOntology` lets you decouple the
floor from zero for dimensions where zero is not meaningful.

**Step 2 — Decompose GDP into Layer-1 shares that sum to 1.**
`GDPComposition.__post_init__` raises `ValueError` if they do not. If your
sectoral data does not cover the whole economy, allocate the remainder to
`residual`. `ClassificationMatrix.decompose` does this for you:

```python
from fcdam import load_classification_matrix

cm = load_classification_matrix()
composition = cm.decompose({
    "Preventive care": 0.04,
    "Renewable energy infrastructure": 0.02,
    "Road construction": 0.03,
    # ...
})
# 'residual' is filled to make shares sum to 1
```

**Step 3 — Handle missing flourishing dimensions.** `FlourishingVector`
requires all six. If you are missing a dimension for a country-year, you
have three options, all of which are research choices, not defaults:

- **Impute** from a sibling dimension or a panel model. Document the method.
- **Exclude** the country-year from that analysis.
- **Analyze separately** and report the partial result — but be aware that
  the aggregation `U` is not defined without all six.

> **Researcher note.** Do not silently impute. The library will not, and
> if you do so in your own pipeline, the audit trail in your paper must
> say so.

**Step 4 — Check Gini and ecological footprint ranges.**
`compute_static_ehi` raises if `gini` is outside `[0, 100]`. The
`ecological_footprint` is a footprint-to-biocapacity ratio — a value of
`1.0` is the one-planet boundary; values above `1.0` generate ceiling
violations under `EHIConfig.gamma_ecological`.

### Workflow 1: Single-country deep dive

Goal: attribute a country's EHI to its components and identify what drives
the score.

```python
import pandas as pd
from fcdam import Calibrator, EHIConfig, load_illustrative_countries

countries = load_illustrative_countries()
cal = Calibrator(EHIConfig()).calibrate(countries)

# --- The attribution table --------------------------------------------------
row = cal.results["United States"]
attribution = pd.Series({
    "flourishing U":        row.u,
    "harmful penalty":     -row.harmful_penalty,
    "defensive penalty":   -row.defensive_penalty,
    "inequality penalty":  -row.inequality_penalty,
    "feasibility penalty": -row.p0,
    "EHI":                  row.ehi,
})
print(attribution.round(3))
# These terms sum to EHI (up to floating-point error)
assert abs(attribution.sum() - row.ehi) < 1e-9
```

The invariant `U − (harmful + defensive + inequality + p0) == EHI` is
guaranteed by `compute_static_ehi` and is worth asserting in your own code
as a sanity check.

To go deeper into the flourishing aggregation:

```python
print(f"Tier-0 (Leontief min): {row.u0:.3f}")
print(f"Non-Tier-0 (CES):      {row.u_plus:.3f}")
print(f"Combined U:            {row.u:.3f}   (eta=0.4)")
```

If `u0` is much lower than `u_plus`, the Tier-0 dimensions (health,
autonomy) are the binding constraint. This is the single most informative
decomposition in the model, and it is the one reviewers will ask about.

### Workflow 2: Cross-country comparison

Goal: rank a set of countries and explain the ordering.

```python
from fcdam.viz.plots import plot_ehi_ranking

cal = Calibrator(EHIConfig()).calibrate(countries)

# Ranking with attribution context
table = cal.df[["u", "p0", "ehi"]].sort_values("ehi", ascending=False)
print(table.round(3))

# Visualization
import matplotlib.pyplot as plt
ax = plot_ehi_ranking(cal)
plt.savefig("ehi_ranking.png", dpi=150, bbox_inches="tight")
```

> **Researcher note.** The library's `descriptor()` method uses fixed
> thresholds (`>0.60` High, `0.40–0.60` Moderate, `<0.40` Low) that are
> calibration-specific, not externally valid. If you publish a descriptor,
> report the raw `ehi` alongside it and state that the thresholds are
> conventions.

For a comparison that is robust to parameter choices, run the same ranking
under several `EHIConfig` variations (see Workflow 4) and report the
*ordering* rather than the absolute scores. Rankings are far more stable
than levels across reasonable parameter ranges.

### Workflow 3: Longitudinal panel

Goal: compute EHI for a country over multiple years and track evolution.

The library does not have a panel abstraction — `Calibrator.calibrate`
takes a mapping of country name to `CountryInputs` and runs the static
calibration once. For a panel, you build the loop yourself:

```python
import pandas as pd
from fcdam import Calibrator, EHIConfig
from fcdam.data.illustrative import CountryInputs

# `panel` is your DataFrame with columns:
#   year, country, health, autonomy, mental, relationships, material, meaning,
#   enabling, defensive, harmful, neutral, gini, footprint, natural_capital
# You construct CountryInputs for each (country, year) from it.

def build_country_inputs(row) -> CountryInputs:
    from fcdam.core.flourishing import FlourishingDimension, FlourishingVector
    from fcdam.core.gdp import GDPComposition

    return CountryInputs(
        name=row["country"],
        flourishing=FlourishingVector(values={
            FlourishingDimension.HEALTH:        row["health"],
            FlourishingDimension.AUTONOMY:      row["autonomy"],
            FlourishingDimension.MENTAL:        row["mental"],
            FlourishingDimension.RELATIONSHIPS: row["relationships"],
            FlourishingDimension.MATERIAL:      row["material"],
            FlourishingDimension.MEANING:       row["meaning"],
        }),
        gdp=GDPComposition(
            enabling=row["enabling"], defensive=row["defensive"],
            harmful=row["harmful"], neutral=row["neutral"],
        ),
        gini=row["gini"],
        ecological_footprint=row["footprint"],
        natural_capital=row["natural_capital"],
    )

config = EHIConfig()
rows = []
for (country, year), grp in panel.groupby(["country", "year"]):
    row = grp.iloc[0]
    cal = Calibrator(config).calibrate({country: build_country_inputs(row)})
    r = cal.results[country]
    rows.append({
        "country": country, "year": year,
        "u": r.u, "u0": r.u0, "u_plus": r.u_plus,
        "p0": r.p0, "ehi": r.ehi,
    })

panel_ehi = pd.DataFrame(rows).set_index(["country", "year"]).sort_index()
```

> **Researcher note.** A longitudinal analysis raises the question of
> whether to hold `EHIConfig` fixed across years (comparability) or vary it
> (period-specific relevance). Holding it fixed is the default for
> comparability and is what most published FCDAM work will do. If you vary
> it, document the period-specific justification.

### Workflow 4: Counterfactual and scenario analysis

Goal: quantify how EHI responds to a change in one input.

The simplest approach is to perturb a `CountryInputs` and re-run. The
`frozen=True` dataclasses make this safe:

```python
from dataclasses import replace
from fcdam import Calibrator, EHIConfig
from fcdam.core.gdp import GDPComposition

country = countries["United States"]
baseline = Calibrator(EHIConfig()).calibrate({"US": country}).results["US"]

# Counterfactual: cut harmful GDP share in half
new_gdp = GDPComposition(
    enabling=country.gdp.enabling,
    defensive=country.gdp.defensive,
    harmful=country.gdp.harmful / 2,
    neutral=country.gdp.neutral + country.gdp.harmful / 2,
)
counterfactual_country = replace(country, gdp=new_gdp)
counterfactual = Calibrator(EHIConfig()).calibrate(
    {"US": counterfactual_country}
).results["US"]

print(f"Baseline EHI:    {baseline.ehi:.3f}")
print(f"Counterfactual:  {counterfactual.ehi:.3f}")
print(f"ΔEHI:           {counterfactual.ehi - baseline.ehi:+.3f}")
```

Because `EHIConfig` is frozen, you can also vary config parameters in the
same pattern. For a multi-parameter scenario grid, build the scenarios as
a dict of `EHIConfig` (see `examples/replicate_paper.py` for the pattern)
and iterate.

> **Caveat.** Counterfactuals in FCDAM are **accounting exercises**, not
> general-equilibrium counterfactuals. Halving harmful GDP in the model
> does not tell you what would happen to the economy — it tells you what
> the EHI arithmetic would be if the harmful share were halved and every
> other input unchanged. Be explicit about this in published work.

### Workflow 5: Constraint binding analysis

Goal: identify which constraint (health floor, autonomy floor, natural
capital floor, ecological ceiling) is binding for a country.

`EHIResult.p0` aggregates all constraint violations, but the individual
violations are recoverable from the constraint classes:

```python
from fcdam.core.constraints import FloorConstraint, CeilingConstraint
from fcdam.core.flourishing import FlourishingDimension

def constraint_breakdown(inputs, config):
    """Return each constraint's individual violation."""
    breakdown = {}

    # Health floor
    breakdown["health_floor"] = FloorConstraint(
        "health", floor=config.ontology.floors[FlourishingDimension.HEALTH],
        weight=1.0,
    ).violation(inputs.flourishing.get(FlourishingDimension.HEALTH))

    # Autonomy floor
    breakdown["autonomy_floor"] = FloorConstraint(
        "autonomy", floor=config.ontology.floors[FlourishingDimension.AUTONOMY],
        weight=config.alpha_autonomy,
    ).violation(inputs.flourishing.get(FlourishingDimension.AUTONOMY))

    # Natural capital floor
    breakdown["natural_capital_floor"] = FloorConstraint(
        "natural_capital", floor=config.natural_capital_floor,
        weight=config.alpha_natural,
    ).violation(inputs.natural_capital)

    # Ecological ceiling
    breakdown["ecological_ceiling"] = CeilingConstraint(
        "ecological", ceiling=config.ecological_ceiling,
        weight=config.gamma_ecological,
    ).violation(inputs.ecological_footprint)

    return breakdown


config = EHIConfig()
for name, inputs in countries.items():
    breakdown = constraint_breakdown(inputs, config)
    binding = [k for k, v in breakdown.items() if v > 0]
    print(f"{name}: binding = {binding or 'none'}")
```

This attribution is not exposed as a first-class method on `EHIResult` in
v0.1.0. Reconstructing it via `FloorConstraint.violation` / 
`CeilingConstraint.violation` reproduces the arithmetic of
`compute_feasibility_penalty` exactly.

> **Researcher note.** Constraint binding analysis is the most persuasive
> part of the FCDAM for policy readers. A table showing which constraint
> binds for which country is a more useful output than the EHI itself.

### Workflow 6: Uncertainty analysis

Goal: characterize the sensitivity of results to parameter choices.

The bundled `propagate_uncertainty` draws from **uniform ranges** over
penalty coefficients and floors. It is fast, it is documented, and it is
*not* a Bayesian posterior sampler. Two things to know before using it:

> **Caveat.** The docstring in `propagate_uncertainty` says it "Draws
> classification weights from Dirichlet distributions and penalty
> coefficients from truncated normals." In version 0.1.0 the implementation
> draws from **uniform** distributions only, and `MonteCarloConfig`'s
> `concentration_scale` field is declared but unused. The uniform draws
> are valid; the docstring overstates them. If you need Dirichlet or
> truncated-normal draws, see [Replacing the uncertainty
> propagator](#replacing-the-uncertainty-propagator).

> **Caveat.** `propagate_uncertainty` sets the Health and Autonomy floors
> by positional index: `floors[list(floors.keys())[0]] = floor_h` and
> `floors[list(floors.keys())[1]] = floor_a`. This relies on
> `FlourishingOntology.floors` being constructed with Health first and
> Autonomy second, which is true for the default but **not guaranteed** if
> you pass a custom ontology. If you supply a custom `floors` mapping,
> verify its order before passing it through `propagate_uncertainty`, or
> see the replacement pattern below.

Used within those limits:

```python
from fcdam import EHIConfig, MonteCarloConfig, propagate_uncertainty

mc = propagate_uncertainty(
    countries,
    base_config=EHIConfig(),
    mc_config=MonteCarloConfig(n_draws=5_000, seed=42, confidence=0.90),
)
print(mc.df.round(3))
# Columns: ehi_median, ehi_lower, ehi_upper
```

The `draws` attribute holds the raw `(n_draws, n_countries)` array — use it
for percentile fan charts, cross-country probability-of-outperformance
statements, or stability analysis of the ranking.

### Workflow 7: Dynamic EHI

Goal: compute the dynamic EHI, where flourishing is weighted by a
resilience factor and only external harmful/defensive shares are penalized.

The critical point: **the dynamic EHI requires `U^S` and
`ResilienceInputs`, both of which you supply**. The library provides the
accounting, not the sustainability model.

```python
from fcdam import EHIConfig, compute_dynamic_ehi
from fcdam.core.resilience import (
    ResilienceInputs, kappa_from_benchmark,
)

# Step 1 — calibrate kappa from a benchmark, don't guess
kappa = kappa_from_benchmark(
    delta_v_benchmark=0.05,   # V~ increase that would be "significant"
    collapse_prob_increment=0.01,
)

# Step 2 — supply your sustainability model's U^S
# (This is your model's output, not the library's)
u_sustainable = 0.78   # placeholder — replace with your value

# Step 3 — construct resilience inputs
resilience = ResilienceInputs(
    forecast_variance=0.04,      # variance of U over the horizon
    benchmark_variance=0.02,     # reference for V~ = var / benchmark
    collapse_probability=0.05,   # P(U < U_crit) at any point
    kappa=kappa,
)

# Step 4 — compute
r = compute_dynamic_ehi(
    u_sustainable=u_sustainable,
    resilience=resilience,
    harmful_share_external=0.02,   # share not transmitted through transitions
    defensive_share_external=0.05,
    config=EHIConfig(),
)
print(f"Q = {r.q:.3f}   EHI_dynamic = {r.ehi:.3f}")
```

Note that `r.static == False`, and `r.u0` and `r.u_plus` are `nan` in the
dynamic result — the dynamic path does not decompose `U^S` into the
Tier-0 / non-Tier-0 components. This is intentional: `U^S` comes from
outside the library, so its decomposition is not available to the library.

### Workflow 8: Optimization experiments

Goal: explore the paper's constrained intertemporal problem, which
maximizes discounted flourishing subject to constraint and transition
dynamics.

The bundled `solve_dynamic_program` is a **finite-horizon, discrete-state,
discrete-action DP solver**. It is correct but small-scale. Use it for:

- **Teaching.** Walk through a 3-state, 2-action problem to illustrate the
  constrained-DP logic.
- **Validation.** Verify that a more powerful approximate DP or MPC solver
  agrees on small instances before scaling up.
- **Not for real policy experiments.** Realistic state spaces need
  approximate DP, MPC, or constrained RL — see the paper's Section 9.

A worked example is in the README's [Optimization
extension](#optimization-extension) section. The `constraint_mask` argument
is how you enforce feasibility (Tier-0 floors) inside the DP:

```python
import numpy as np
from fcdam import solve_dynamic_program

# Suppose state 0 is a low-flourishing state and action 0 is "austerity"
# that is infeasible there.
constraint_mask = np.ones((n_states, n_actions), dtype=bool)
constraint_mask[0, 0] = False

result = solve_dynamic_program(
    n_states=n_states, n_actions=n_actions,
    transition=transition, reward=reward,
    horizon=30, discount=0.95,
    constraint_mask=constraint_mask,
)
```

The mask is a hard constraint — infeasible actions are simply excluded from
the Bellman recursion. It does not appear in the value function as a
penalty.

> **Researcher note.** If your research question needs the DP to find
> an *optimal policy*, the bundled solver is unlikely to be enough. The
> right approach is to use it for the correctness baseline and then move to
> `cvxpy` (already an optional extra) for a convex relaxation, or to a
> library like `stable-baselines3` for constrained RL.

---

## Part III — Interpreting outputs

### Reading `EHIResult`

`EHIResult` is the single richest object in the library. Every number you
will want is on it. Here is what each field means and how to interpret it:

| Field | Range (typical) | What it means |
|---|---|---|
| `ehi` | typically −0.5 to 1.0 | The Economic Health Index itself |
| `u` | [0, 1] | Aggregate flourishing before penalties |
| `u0` | [0, 1] | Tier-0 component (Leontief min over health, autonomy) |
| `u_plus` | [0, 1] | Non-Tier-0 component (CES/geometric over the rest) |
| `q` | (0, 1] | Resilience factor; `1.0` in static |
| `p0` | ≥ 0 | Total constraint penalty |
| `harmful_penalty` | ≥ 0 | `λ_H · g̃_H` |
| `defensive_penalty` | ≥ 0 | `λ_D · g̃_D` |
| `inequality_penalty` | ≥ 0 | `λ_I · D` |
| `static` | bool | `True` for `compute_static_ehi` |

The identity to rely on:

```
ehi == u − harmful_penalty − defensive_penalty − inequality_penalty − p0
```

for static results. Assert this in any downstream code.

> **Researcher note.** `u0` and `u_plus` are the most informative pair. If
> `u0` is much lower than `u_plus`, Tier-0 dimensions are binding; if they
> are similar, the non-Tier-0 dimensions are pulling `U` down. Do not
> report only `ehi`.

### Reading `CalibrationResult`

`CalibrationResult` wraps a `DataFrame` plus per-country `EHIResult`s.

```python
cal.df                       # DataFrame, one row per country
cal.df.columns.tolist()
# ['u', 'u0', 'u_plus', 'p0', 'harmful_penalty', 'defensive_penalty',
#  'inequality_penalty', 'ehi']

cal.ranking()                # Series, sorted descending by ehi
cal.descriptor("Denmark")    # 'High' | 'Moderate' | 'Low'
cal.results["Denmark"]       # full EHIResult
cal.config                   # the EHIConfig used
```

The `df` index is the country name you passed in the dict to `calibrate`.
The order of rows in `df` follows the insertion order of the dict, *not*
`ranking()`. If you want a sorted table:

```python
cal.df.sort_values("ehi", ascending=False)
```

> **Researcher note.** `cal.df` is a fresh DataFrame — do not mutate it.
> `CalibrationResult` is a `frozen=True` dataclass, but the `DataFrame`
> inside it is mutable. If you need to annotate the table, do so on a copy.

### Reading `UncertaintyResult`

```python
mc.df.columns.tolist()
# ['ehi_median', 'ehi_lower', 'ehi_upper']

mc.draws.shape   # (n_draws, n_countries)
mc.config        # MonteCarloConfig
```

The interval width is informative in itself: a country with a narrow interval
has a stable EHI across parameter ranges; a country with a wide interval has
an EHI sensitive to parameter choice. Report both the median and the width.

> **Researcher note.** Do not report `ehi_lower` as a "confidence interval"
> in the statistical sense. It is the `α`-quantile of the *draw distribution*,
> not a sampling distribution for a population parameter. "90% uncertainty
> interval over the specified parameter ranges" is accurate; "90% confidence
> interval" is not.

### What the ranking means and does not mean

The ranking `cal.ranking()` says: *within the set of countries you passed
in, with the config you used, this is the order from highest EHI to lowest.*

It does **not** say:

- Which country is better in any ethical sense.
- What the ranking would be if you had included other countries.
- What the ranking would be under a different but equally defensible config.
- Whether the differences between adjacent countries are statistically or
  substantively meaningful.

For publication, run the ranking under several reasonable `EHIConfig`
variations and report the *stability* of the ranking, not just a single
ordering. The `examples/replicate_paper.py` scenario table shows the
pattern.

### Sanity checks before you publish

Run these on any calibration you intend to publish:

```python
def sanity_check(cal):
    # 1. The attribution identity holds for every country
    for name, r in cal.results.items():
        assert abs(
            r.u - r.harmful_penalty - r.defensive_penalty
            - r.inequality_penalty - r.p0 - r.ehi
        ) < 1e-9, f"{name}: attribution identity violated"

    # 2. EHI is within the reachable range
    assert cal.df["ehi"].between(-1.0, 1.0).all()

    # 3. u0 and u_plus are in [0, 1]
    assert cal.df[["u0", "u_plus"]].apply(
        lambda s: s.between(0, 1).all()
    ).all()

    # 4. Penalties are non-negative
    assert (cal.df[["p0", "harmful_penalty", "defensive_penalty",
                    "inequality_penalty"]] >= 0).all().all()

    # 5. No NaN in the primary columns
    assert not cal.df[["u", "u0", "u_plus", "ehi"]].isna().any().any()

    print(f"sanity checks passed for {len(cal.df)} countries")
```

If any of these fail, **do not publish** — it means either an input is out
of range (the library should have raised) or a config is inconsistent.

---

## Part IV — Common pitfalls

These are the mistakes new users make most often. Each has a short
description and the fix.

**1. Passing partial `FlourishingVector`s.** `FlourishingVector` requires
all six operationalized dimensions. Missing values raise on construction.
*Fix:* impute, exclude, or analyze separately — do not try to bypass.

**2. Confusing `alpha_autonomy` with the autonomy floor.** The autonomy
dimension enters the EHI *twice*: once inside `u0` (Leontief min over
Tier-0 dimensions) and once as an extra penalty in `p0`. The default
`alpha_autonomy = 2.0` is a policy choice that doubles the effective
weight on autonomy — it is not a normalization. *Fix:* if you want a
single-count autonomy, set `alpha_autonomy = 0.0` in a custom config and
document why.

**3. Forgetting that `rho` changes the *definition* of `U_+`.** `rho = 0`
gives the geometric mean; `rho < 0` gives more complementarity (a low
dimension hurts more); `rho > 0` gives more substitutability. Changing
`rho` changes the *level* of `U` as well as its *response to inequality
across dimensions*. *Fix:* report `rho` explicitly when publishing; the
default 0 is the paper's baseline.

**4. Treating `descriptor()` thresholds as externally valid.** They are
conventions of the illustrative calibration. *Fix:* report the raw EHI and
state the threshold you used.

**5. Assuming `propagate_uncertainty` implements Bayesian inference.** It
draws from uniform ranges. The docstring says Dirichlet/truncated-normal;
the implementation is uniform. *Fix:* if you need Bayesian inference,
replace the propagator (see Part V).

**6. Assuming `MonteCarloConfig.concentration_scale` does something.** It
is declared in `MonteCarloConfig` but unused in `propagate_uncertainty` in
v0.1.0. *Fix:* don't set it expecting an effect; see Part V to add Dirichlet
draws.

**7. Passing a custom `FlourishingOntology` to `propagate_uncertainty`
without checking floor key order.** The propagator sets Health and Autonomy
floors by positional index. *Fix:* construct your custom ontology with
`HEALTH` and `AUTONOMY` first in `floors`, or replace the propagator.

**8. Reporting `ehi_lower` / `ehi_upper` as confidence intervals.** They
are quantiles of a draw distribution, not sampling intervals. *Fix:* call
them "uncertainty intervals over specified parameter ranges."

**9. Using the DP solver for realistic state spaces.** The bundled solver
is `O(T · S² · A)` with Python-level loops. It is fine for `S ≤ 100`,
`A ≤ 10`, `T ≤ 100`. Larger spaces need a different solver. *Fix:*
benchmark before scaling; if it takes more than a minute, use approximate
DP or MPC.

**10. Interpreting counterfactuals as general equilibrium effects.**
Changing `gdp.harmful` in a `CountryInputs` and re-running tells you what
the EHI arithmetic says if the harmful share were different. It does not
tell you what the economy would do. *Fix:* label counterfactuals as
accounting exercises in your paper.

---

## Part V — Extending the library

This section is for developers. Each recipe assumes you have forked the
library, are working on a branch, and will add tests before merging.

### Adding a flourishing dimension

The `FlourishingDimension` enum is closed in v0.1.0, and the operationalized
set is defined by a module-level tuple. To add a dimension (say, "safety"
alongside the six operationalized ones), you must update every place the
set is referenced. This is mechanical but not localized:

**1. Add to the enum** in `fcdam/core/flourishing.py`:

```python
class FlourishingDimension(Enum):
    HEALTH = "health"
    AUTONOMY = "autonomy"
    MENTAL = "mental"
    RELATIONSHIPS = "relationships"
    MATERIAL = "material"
    MEANING = "meaning"
    SAFETY = "safety"          # NEW
    CHARACTER = "character"    # theory only
```

**2. Add to `OPERATIONAL_DIMENSIONS`** in the same file:

```python
OPERATIONAL_DIMENSIONS: tuple[FlourishingDimension, ...] = (
    FlourishingDimension.HEALTH,
    FlourishingDimension.AUTONOMY,
    FlourishingDimension.MENTAL,
    FlourishingDimension.RELATIONSHIPS,
    FlourishingDimension.MATERIAL,
    FlourishingDimension.MEANING,
    FlourishingDimension.SAFETY,   # NEW
)
```

**3. Add a tier assignment** to `DEFAULT_TIERS`:

```python
DEFAULT_TIERS = {
    # ... existing ...
    FlourishingDimension.SAFETY: Tier.CORE,  # or CONSTRAINTS if it has a floor
}
```

**4. Update weights.** `FlourishingOntology` defaults to equal weights
across `OPERATIONAL_DIMENSIONS`, so this happens automatically — but if
you want non-equal weights, update the `weights` factory.

**5. Update `data/illustrative.py`.** Add `safety` to `_make_flourishing`
and supply values in `ILLUSTRATIVE_COUNTRIES`.

**6. Update `viz/plots.py`.** The radar chart iterates
`OPERATIONAL_DIMENSIONS`, so it picks up the new dimension automatically —
but the visualizer's label rotation may need adjustment.

**7. Add a test.** At minimum:

```python
def test_operational_dimensions_includes_new_dimension():
    assert FlourishingDimension.SAFETY in OPERATIONAL_DIMENSIONS
    assert FlourishingDimension.SAFETY in FlourishingOntology().weights
```

**8. Update the README and this guide.** Any published API change needs to
be documented.

> **Developer note.** This is the most invasive change you can make to the
> library. If you are extending for a one-off analysis, consider keeping
> your new dimension in an external module and constructing `U` yourself
> via the aggregation functions rather than modifying the enum. The enum
> is closed because the operationalized ontology is a theoretical
> commitment; opening it should be a deliberate, documented decision.

### Adding a constraint type

Constraint types live in `fcdam/core/constraints.py`. Adding a new type
(e.g., a "band" constraint that penalizes values both below a floor and
above a ceiling) means:

**1. Define the class** with the same interface as `FloorConstraint` and
`CeilingConstraint` — a `violation(observed) -> float` method, plus
`__post_init__` validation.

```python
@dataclass(frozen=True)
class BandConstraint:
    name: str
    floor: float
    ceiling: float
    weight: float
    kind: ConstraintKind = ConstraintKind.FLOOR  # or add a BAND member

    def __post_init__(self) -> None:
        if self.floor >= self.ceiling:
            raise ValueError(f"floor {self.floor} must be < ceiling {self.ceiling}")
        if self.weight < 0:
            raise ValueError("weight must be >= 0")

    def violation(self, observed: float) -> float:
        shortfall = max(0.0, (self.floor - observed) / self.floor)
        excess = max(0.0, (observed - self.ceiling) / self.ceiling)
        return self.weight * (shortfall ** 2 + excess ** 2)
```

**2. Extend `compute_feasibility_penalty`** — or, better, add a new
function that takes bands as a separate argument, to avoid breaking
existing callers:

```python
def compute_feasibility_penalty(
    *,
    floors: Sequence[tuple[FloorConstraint, float]] = (),
    ceilings: Sequence[tuple[CeilingConstraint, float]] = (),
    bands: Sequence[tuple[BandConstraint, float]] = (),   # NEW
) -> float:
    total = 0.0
    for c, x in floors:
        total += c.violation(x)
    for c, x in ceilings:
        total += c.violation(x)
    for c, x in bands:
        total += c.violation(x)
    return total
```

**3. Wire into `compute_static_ehi`** in `core/ehi.py`, and add the
corresponding fields to `EHIConfig`.

**4. Add a test** that verifies the new constraint contributes correctly.

### Adding a capital stock

`CapitalStock` is an enum of six stocks. Adding a seventh (say,
"cultural") requires:

**1. Add to the enum** in `core/capitals.py`:

```python
class CapitalStock(Enum):
    NATURAL = "natural"
    HUMAN = "human"
    SOCIAL = "social"
    INSTITUTIONAL = "institutional"
    PHYSICAL = "physical"
    KNOWLEDGE = "knowledge"
    CULTURAL = "cultural"      # NEW
```

**2. Decide constraint vs. productive.** Add to `CONSTRAINT_STOCKS` or
`PRODUCTIVE_STOCKS` accordingly.

**3. Update `CapitalVector.__post_init__`** — it iterates over `CapitalStock`
automatically, so no change is needed there.

**4. Update `capital_step`** — also iterates `CapitalStock` automatically.

**5. Update `illustrative.py`** if the demo data should include it.

**6. Add a test** verifying the new stock is validated and can be stepped.

> **Developer note.** Unlike flourishing dimensions, capital stocks are
> easy to add — they do not participate in the aggregation `U` and are only
> consumed by `capital_step` and `service_flow`. This makes them a good
> entry point for a first contribution to the library.

### Adding an aggregator

Aggregation lives in `core/aggregation.py`. The two-tier structure is
`aggregate_flourishing`, which calls `tier0_component` and
`non_tier0_component`. To add a new aggregator (e.g., a different CES
variant), add a new function:

```python
def non_tier0_component_atkinson(
    vector: FlourishingVector,
    ontology: FlourishingOntology,
    epsilon: float = 1.0,
) -> float:
    """
    Atkinson-style non-Tier-0 component with inequality aversion epsilon.
    epsilon = 0 → arithmetic mean; epsilon > 0 → increasingly inequality-
    averse.
    """
    non_tier0 = ontology.non_tier0_dimensions()
    w = np.array([ontology.weights[d] for d in non_tier0])
    w = w / w.sum()
    z = np.array([normalize_dimension(vector.get(d), 0.0,
                                       ontology.ceilings.get(d, 1.0))
                  for d in non_tier0])

    if epsilon == 0.0:
        return float(np.sum(w * z))
    if epsilon == 1.0:
        if np.any(z <= 0):
            return 0.0
        return float(np.exp(np.sum(w * np.log(z))))
    # General Atkinson
    return float(np.sum(w * np.clip(z, 1e-300, None) ** (1 - epsilon))
                 ** (1 / (1 - epsilon)))
```

Then either wire it into `aggregate_flourishing` via a `rho`-like config
flag, or expose it separately and let users call it directly. Do **not**
replace the existing `non_tier0_component` — additive extension preserves
the API.

### Wrapping a new data source

`SOURCE_REGISTRY` in `data/sources.py` is a mapping from construct name to
a `SourceEntry` documenting the authoritative source. To add a real-data
fetcher, the pattern is:

**1. Add a `SourceEntry`** if the source is not already listed.

**2. Add a module** (e.g., `data/adapters/who_gho.py`) that fetches from
the source's API, returns a pandas DataFrame, and documents its caching
and rate-limit behavior.

**3. Do not add the fetcher to `core` or `calibration`.** These layers
must remain dependency-free of any particular data source. The adapter
is the user's bridge from `SOURCE_REGISTRY` to `CountryInputs`.

**4. Provide a `requirements-adapters.txt`** with source-specific
dependencies (e.g., `requests`, `wbgapi`, `who-api`). Keep the base
library dependency-light.

### Replacing the uncertainty propagator

If you need Dirichlet-drawn weights or truncated-normal draws (which
`propagate_uncertainty` does *not* do in v0.1.0, despite its docstring),
add a new propagator alongside it. Do not modify
`propagate_uncertainty`'s signature — it is part of the public API and
its behavior is documented.

```python
from fcdam import Calibrator, EHIConfig
from fcdam.core.flourishing import FlourishingOntology
from fcdam.data.illustrative import CountryInputs
import numpy as np
from scipy import stats


def propagate_uncertainty_bayesian(
    countries: dict[str, CountryInputs],
    base_config: EHIConfig,
    *,
    n_draws: int = 5_000,
    seed: int = 0,
    prior_lambda_h: tuple[float, float] = (0.0, 1.0),
    prior_lambda_d: tuple[float, float] = (0.0, 1.0),
    prior_lambda_i: tuple[float, float] = (0.0, 0.5),
    prior_concentration: float = 20.0,  # Dirichlet concentration
):
    """
    Truncated-normal draws for lambdas; Dirichlet draws for dimension weights.
    Returns a (n_draws, n_countries) array.
    """
    rng = np.random.default_rng(seed)
    names = list(countries)
    draws = np.empty((n_draws, len(names)))

    for d in range(n_draws):
        # Truncated normal draws for penalty coefficients
        lam_h = stats.truncnorm(
            *[(prior_lambda_h[0] - 0.5) / 0.2, (prior_lambda_h[1] - 0.5) / 0.2],
            loc=0.5, scale=0.2,
        ).rvs(random_state=rng)

        # Dirichlet draw for non-Tier-0 weights
        n_non_t0 = len(base_config.ontology.non_tier0_dimensions())
        alpha = np.full(n_non_t0, prior_concentration)
        w_nt0 = rng.dirichlet(alpha)

        # Build a full weights dict, renormalized across all operationalized
        # dimensions with the new non-Tier-0 weights distributed equally
        new_weights = dict(base_config.ontology.weights)
        n_t0 = len(base_config.ontology.tier0_dimensions())
        w_t0 = (1.0 - 1.0) / n_t0 if n_t0 else 0.0  # adjust as needed
        for i, dim in enumerate(base_config.ontology.non_tier0_dimensions()):
            new_weights[dim] = float(w_nt0[i]) * 0.6  # example split
        for dim in base_config.ontology.tier0_dimensions():
            new_weights[dim] = 0.4 / max(n_t0, 1)

        new_ont = FlourishingOntology(
            tiers=base_config.ontology.tiers,
            floors=dict(base_config.ontology.floors),
            ceilings=dict(base_config.ontology.ceilings),
            weights=new_weights,
            eta=base_config.ontology.eta,
            rho=base_config.ontology.rho,
        )
        config = EHIConfig(
            ontology=new_ont,
            lambda_harmful=float(lam_h),
            lambda_defensive=base_config.lambda_defensive,
            lambda_inequality=base_config.lambda_inequality,
            # ... copy remaining fields from base_config
        )
        cal = Calibrator(config).calibrate(countries)
        draws[d, :] = cal.df["ehi"].reindex(names).to_numpy()

    return draws
```

The point is not that this particular code is right — the split weights are
illustrative — but that **replacement is a supported pattern**. Copy the
public interface, add the new inference model, and return the same
`(draws, names)` shape so downstream code composes.

> **Developer note.** If you find yourself wanting to change
> `propagate_uncertainty`'s internal behavior, open an issue first.
> The uniform-draw implementation is the documented contract; a
> Dirichlet/truncated-normal propagator should be a sibling function,
> not a silent behavior change.

---

## Part VI — Testing your extensions

The existing test suite is small and fast. Use it as a template:

| Test file | Pattern to copy |
|---|---|
| `tests/test_flourishing.py` | Enum membership, ontology validation, `FlourishingVector` range checks |
| `tests/test_gdp.py` | Share-sum validation, `GDPDecomposition.as_composition` |
| `tests/test_aggregation.py` | Normalization clamping, geometric-mean limit, bounds |
| `tests/test_ehi.py` | Attribution identity, constraint violation |
| `tests/test_calibration.py` | End-to-end run, ordering, descriptor |

For your extensions, add the following categories of test:

**1. Invariant tests** — assertions that must be true for every valid
input, regardless of parameters:

```python
def test_attribution_identity_holds_for_random_inputs():
    """EHI == u - sum(penalties) - p0 for many random valid countries."""
    import numpy as np
    from fcdam.core.ehi import EHIConfig, compute_static_ehi
    from fcdam.core.flourishing import FlourishingDimension, FlourishingVector
    from fcdam.core.gdp import GDPComposition

    rng = np.random.default_rng(0)
    for _ in range(100):
        vec = FlourishingVector(values={
            d: float(rng.uniform(0.3, 1.0)) for d in OPERATIONAL_DIMENSIONS
        })
        gdp = GDPComposition(
            enabling=float(rng.uniform(0, 1)),
            defensive=float(rng.uniform(0, 1)),
            harmful=float(rng.uniform(0, 1)),
            neutral=float(rng.uniform(0, 1)),
            residual=0.0,
        )
        # Renormalize
        total = gdp.enabling + gdp.defensive + gdp.harmful + gdp.neutral
        gdp = GDPComposition(
            enabling=gdp.enabling / total, defensive=gdp.defensive / total,
            harmful=gdp.harmful / total, neutral=gdp.neutral / total,
        )
        r = compute_static_ehi(
            flourishing=vec, gdp=gdp, gini=float(rng.uniform(0, 100)),
            ecological_footprint=float(rng.uniform(0, 3)),
            natural_capital=float(rng.uniform(0, 1)),
            config=EHIConfig(),
        )
        assert abs(
            r.ehi - (r.u - r.harmful_penalty - r.defensive_penalty
                     - r.inequality_penalty - r.p0)
        ) < 1e-9
```

**2. Boundary tests** — behavior at edges of the input domain:

```python
def test_all_dims_at_ceiling_gives_u_near_one():
    # Every dimension at 1.0 should give u0 = 1.0, u_plus = 1.0, u = 1.0
    ...

def test_all_dims_at_floor_gives_u_zero():
    # Every dimension at its floor should give u = 0
    ...
```

**3. Regression tests** — capture a specific number from your analysis and
assert it does not change unexpectedly:

```python
def test_denmark_baseline_ehi_is_stable():
    """Pin the illustrative Denmark EHI; breakage means a model change."""
    from fcdam import Calibrator, EHIConfig, load_illustrative_countries
    cal = Calibrator(EHIConfig()).calibrate(load_illustrative_countries())
    # Get the current value from the library, then hard-code it
    expected = 0.739  # <-- fill in
    assert abs(cal.df.loc["Denmark", "ehi"] - expected) < 0.001
```

**4. Documentation tests** — verify that docstring claims match behavior:

```python
def test_propagate_uncertainty_draws_are_within_ranges():
    """Every draw must be within the configured range."""
    from fcdam import EHIConfig, MonteCarloConfig, propagate_uncertainty
    from fcdam import load_illustrative_countries
    mc = propagate_uncertainty(
        load_illustrative_countries(),
        base_config=EHIConfig(),
        mc_config=MonteCarloConfig(n_draws=100, seed=0),
    )
    assert mc.draws.shape == (100, 6)
    assert (mc.draws >= -1.0).all() and (mc.draws <= 1.0).all()
```

Run with `pytest -q`. If you add tests to the package, keep them in
`tests/` at the repository root — not inside the package.

---

## Part VII — Performance and scaling

The library is fast enough for typical research workloads but not optimized
for large-scale Monte Carlo or DP. Where the time goes:

| Operation | Complexity | Typical timing (on a modern laptop) |
|---|---|---|
| `compute_static_ehi` | O(dimensions) | < 1 ms |
| `Calibrator.calibrate(n countries)` | O(n) | ~1 ms per country |
| `propagate_uncertainty(n_draws, n_countries)` | O(n_draws × n_countries) | ~1 ms per (draw, country) |
| `solve_dynamic_program(n_states, n_actions, horizon)` | O(T × S² × A) | Seconds for S ≤ 100 |

**Practical scaling notes:**

- **100 countries, 10,000 draws** = 1M `compute_static_ehi` calls ≈ 15
  minutes. If you need more, batch by country (compute per-country draws
  in parallel using `multiprocessing.Pool`) — the loop over countries is
  embarrassingly parallel.
- **Longitudinal panels** — the same pattern applies; parallelize over
  (country, year).
- **DP** — the solver has Python-level loops over `(t, s, a)`. For `S = 50`,
  `A = 5`, `T = 100` it is fast; for `S = 1000` it is not. Vectorize with
  NumPy if you need more, or use a library.

The library does not currently use `numba`, `cython`, or `joblib`. Adding
any of these would be a substantive extension; the core loop is not
currently a bottleneck for reasonable research workloads.

---

## Part VIII — Reproducibility practices

A checklist for any research project using the library:

- [ ] **Environment pinned.** `requirements.lock` committed and used to
      recreate the venv.
- [ ] **Library version logged.** `fcdam.__version__` printed in the
      analysis header.
- [ ] **Seeds recorded.** Every `MonteCarloConfig(seed=...)` in the code,
      not in a notebook hidden cell.
- [ ] **Config recorded.** The `EHIConfig` used for each analysis saved
      to JSON or YAML alongside the results (use `dataclasses.asdict`).
- [ ] **Data provenance recorded.** Where each input came from — ideally
      the `SourceEntry` from `SOURCE_REGISTRY`, but a note is fine.
- [ ] **Sanity checks run.** The `sanity_check` function from Part III
      executed and passing.
- [ ] **No edits to illustrative inputs.** If you use
      `ILLUSTRATIVE_COUNTRIES`, say so explicitly in the paper. If you
      use real data, say what you used and how you normalized.

To serialize the config:

```python
from dataclasses import asdict
from fcdam import EHIConfig
import json, enum

def serialize_config(config: EHIConfig) -> dict:
    """Serialize an EHIConfig to a JSON-safe dict."""
    d = asdict(config)
    # Handle enum keys in ontology.tiers and ontology.floors
    d["ontology"]["tiers"] = {
        k.value if isinstance(k, enum.Enum) else k: v.value
        if isinstance(v, enum.Enum) else v
        for k, v in d["ontology"]["tiers"].items()
    }
    d["ontology"]["floors"] = {
        k.value if isinstance(k, enum.Enum) else k: float(v)
        for k, v in d["ontology"]["floors"].items()
    }
    d["ontology"]["ceilings"] = {
        k.value if isinstance(k, enum.Enum) else k: float(v)
        for k, v in d["ontology"]["ceilings"].items()
    }
    d["ontology"]["weights"] = {
        k.value if isinstance(k, enum.Enum) else k: float(v)
        for k, v in d["ontology"]["weights"].items()
    }
    return d

with open("config.json", "w") as f:
    json.dump(serialize_config(config), f, indent=2)
```

---

## Part IX — FAQ

**Q: Can I use my own data instead of `ILLUSTRATIVE_COUNTRIES`?**

Yes — this is the intended use. Construct `CountryInputs` directly (see
Workflow 1). The illustrative data exists so you can verify your pipeline
against the paper's arithmetic before you swap in real data.

**Q: The EHI is negative for some countries. Is that a bug?**

No. The EHI can be negative when penalties exceed `U`. The reachable range
for reasonable inputs is roughly `[−0.5, 1.0]`. A negative EHI means the
constraint violations and output penalties more than cancel the
flourishing contribution.

**Q: Why does `alpha_autonomy = 2.0` by default?**

Autonomy is a Tier-0 dimension and appears in two places: inside `u0` (the
Leontief min) and as an extra penalty in `p0`. The default `2.0` reflects
the paper's decision to give the autonomy floor extra weight beyond what
the min already provides. It is a *policy* parameter, not a normalization.
Set it to `0.0` if you want a single-count autonomy.

**Q: How do I know which parameter values to use?**

Use the defaults from the paper for the baseline, then run sensitivity
analysis over defensible ranges and report the results. Do not present
a single arbitrary configuration as "the" result.

**Q: Can I use `compute_dynamic_ehi` without a sustainability model?**

You can compute it, but you'll be supplying `U^S` as an input — the
dynamic EHI is an accounting layer over your sustainability model, not a
substitute for one. If you do not have a sustainability model, use
`compute_static_ehi`.

**Q: The `propagate_uncertainty` docstring says Dirichlet draws; the code
uses uniform draws. Which is correct?**

The code is correct (uniform draws) and the docstring is inaccurate in
v0.1.0. This is documented in Part IV of this guide and in the
[Common pitfalls](#part-iv--common-pitfalls) section. See [Replacing the
uncertainty propagator](#replacing-the-uncertainty-propagator) for how
to get Dirichlet draws.

**Q: Can I parallelize the calibration?**

Yes — `Calibrator.calibrate` and `propagate_uncertainty`'s inner loop are
embarrassingly parallel over countries. Use `multiprocessing.Pool` or
`joblib` to parallelize the outer loop in your own code. The library
does not parallelize internally in v0.1.0.

**Q: Is the DP solver production-ready?**

It is correct and it is small. It is production-ready for educational use
and for validation of a more scalable solver. It is not production-ready
for realistic policy experiments — see Workflow 8.

**Q: Where can I report a bug?**

Open an issue on the repository, including: Python version, `fcdam.__version__`,
minimal reproduction, and full traceback. See the README's Contributing
section.

---

## Part X — Getting help

- **Bugs and feature requests.** Open an issue on the repository.
- **Interpretation questions.** Start a GitHub Discussion — the question
  you have is probably shared by other users.
- **Theoretical questions about the FCDAM.** The paper's Section 4 is the
  primary reference. If your question is about the model, not the
  implementation, cite the section in your issue.
- **Extending for a specific analysis.** Fork the library. If your
  extension is generally useful, submit a PR. If not, keep it in your own
  repository and import the library as a dependency — the public API is
  stable enough for external extension.

---

<p align="center">
  <em>This guide is a living document. If you find a gap, a pitfall, or an
  extension pattern that would help other researchers, please open a PR.</em>
</p>


---

## Notes on this user guide

A few things worth flagging, in case you want to adjust before publishing:

**1. Two documented mismatches are called out explicitly.** The `propagate_uncertainty` docstring claims Dirichlet/truncated-normal draws but the code uses uniform draws, and `MonteCarloConfig.concentration_scale` is declared but unused. I flagged these honestly in Part IV and in the FAQ. If you would rather fix the code before publishing the guide, fix `propagate_uncertainty` to actually draw from Dirichlet and to use `concentration_scale`, and then remove the caveats. The guide is correct either way, but the caveats are the honest state of v0.1.0.

**2. The positional-index issue in `propagate_uncertainty` is real.** The code sets Health and Autonomy floors by `list(floors.keys())[0]` and `[1]`, which works for the default but is fragile. It is documented in Part IV and in Workflow 6. This is the kind of bug that will bite a researcher who customizes `FlourishingOntology.floors` — better to know now.

**3. The "Workflow 4" counterfactual caveat is important.** The library does not do general-equilibrium counterfactuals, and a researcher who publishes a "if harmful GDP were halved" result without that caveat will get pushback from reviewers.

**4. "Workflow 5" (constraint binding analysis) is the most practically useful workflow** for a policy audience, and the library does not expose it directly. The reconstruction in the guide works but is verbose — a natural candidate for a `constraint_breakdown` method on `EHIResult` in v0.2.0.

**5. The dependency graph in Part I is load-bearing for developers.** If it is not enforced, the library will slowly acquire circular imports and stop being testable in isolation. The guide states the discipline explicitly.

**6. "Adding a flourishing dimension" is the most invasive extension**, and the guide says so. Most extensions are easier (capital stocks, aggregators, data adapters). Making the difficulty hierarchy explicit helps contributors pick entry points.

**7. The FAQ duplicates some Part III/IV content** deliberately. FAQ entries are what a user searches for when they are stuck; duplicating them in two places is more helpful than a single canonical location.

**8. The `USER_GUIDE.md` is self-contained enough to be useful without the README**, but links back to it for the install instructions and the API index. If you want the guide to be fully standalone, duplicate the install and API sections — but I would not; duplication across two documents is a maintenance burden and the README is the natural home for those.

**9. The "Part X — Getting help" section is thin on purpose.** The library is small, the community is small, and the guide should not pretend otherwise. Point users at the paper, the README, and the issue tracker, and be honest that community support is limited.

**10. The `serialize_config` helper in Part VIII** is a real pattern users will need for reproducibility. It is not exported from the library, and it probably should be in v0.2.0 — `EHIConfig.to_json()` and `EHIConfig.from_json()` are natural additions.