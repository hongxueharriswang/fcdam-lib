"""
Basic usage of the FCDAM library.

Run with:  python examples/basic_usage.py
"""

from fcdam import (
    Calibrator,
    EHIConfig,
    MonteCarloConfig,
    load_illustrative_countries,
    propagate_uncertainty,
)


def main() -> None:
    countries = load_illustrative_countries()

    # 1. Calibrate with default config
    result = Calibrator(EHIConfig()).calibrate(countries)
    print("\n=== Static EHI Calibration (illustrative inputs) ===")
    print(result.df[["u", "p0", "ehi"]].round(3))
    print("\nRanking:")
    print(result.ranking().round(3))

    # 2. Descriptors
    print("\nDescriptors:")
    for c in result.df.index:
        print(f"  {c}: {result.descriptor(c)}")

    # 3. Uncertainty propagation
    mc = propagate_uncertainty(
        countries,
        base_config=EHIConfig(),
        mc_config=MonteCarloConfig(n_draws=2000, seed=42),
    )
    print("\n=== Monte Carlo uncertainty (90% intervals) ===")
    print(mc.df.round(3))


if __name__ == "__main__":
    main()
