"""
Replicate the paper's Table 6 calibration and print the sensitivity table
(Section 6.8). Run with:  python examples/replicate_paper.py
"""

import pandas as pd

from fcdam import (
    Calibrator,
    EHIConfig,
    FlourishingOntology,
    load_illustrative_countries,
)


def sensitivity_table(countries):
    """Reproduce Table 8 of the paper (selected rows)."""
    scenarios = {
        "Baseline": EHIConfig(),
        "rho=-1": EHIConfig(ontology=FlourishingOntology(rho=-1.0)),
        "rho=0.5": EHIConfig(ontology=FlourishingOntology(rho=0.5)),
    }
    rows = {}
    for name, cfg in scenarios.items():
        result = Calibrator(cfg).calibrate(countries)
        rows[name] = result.df["ehi"]
    return pd.DataFrame(rows).round(3)


def main() -> None:
    countries = load_illustrative_countries()
    result = Calibrator(EHIConfig()).calibrate(countries)
    print("\n=== Table 6 replication (illustrative calibration) ===")
    cols = ["u", "p0", "harmful_penalty", "defensive_penalty",
            "inequality_penalty", "ehi"]
    print(result.df[cols].round(3))
    print("\nRanking:")
    print(result.ranking().round(3))

    print("\n=== Sensitivity table (selected scenarios) ===")
    print(sensitivity_table(countries))


if __name__ == "__main__":
    main()
