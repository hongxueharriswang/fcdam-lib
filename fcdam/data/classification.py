"""
GDP classification matrix and empirical protocol (Tables 2 and 3 of the paper).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Mapping


@dataclass(frozen=True)
class SectorWeights:
    """Weight vector for one sector (Layer-1 shares)."""

    enabling: float
    defensive: float
    harmful: float
    neutral: float
    enabling_sd: float = 0.0
    defensive_sd: float = 0.0
    harmful_sd: float = 0.0
    neutral_sd: float = 0.0

    def __post_init__(self) -> None:
        total = self.enabling + self.defensive + self.harmful + self.neutral
        if abs(total - 1.0) > 1e-6:
            raise ValueError(
                f"weights must sum to 1; got {total:.6f}"
            )


@dataclass(frozen=True)
class SectorProtocol:
    """Empirical protocol for one sector (Table 3)."""

    sector: str
    standard_classification: str
    data_source: str
    estimation_rule: str
    uncertainty_source: str


@dataclass(frozen=True)
class ClassificationMatrix:
    """
    Sector-by-category classification matrix.

    Parameters
    ----------
    weights : mapping from sector name to SectorWeights
    protocols : mapping from sector name to SectorProtocol
    """

    weights: Mapping[str, SectorWeights]
    protocols: Mapping[str, SectorProtocol] = field(default_factory=dict)

    def decompose(
        self,
        sector_output_shares: Mapping[str, float],
    ) -> dict[str, float]:
        """
        Decompose sector output shares into Layer-1 categories.

        Parameters
        ----------
        sector_output_shares : mapping from sector name to share of GDP
            Shares need not sum to 1; unlisted residual is allocated to
            the residual category.

        Returns
        -------
        dict with keys 'enabling', 'defensive', 'harmful', 'neutral',
        'residual'.
        """
        result = {
            "enabling": 0.0,
            "defensive": 0.0,
            "harmful": 0.0,
            "neutral": 0.0,
            "residual": 0.0,
        }
        total_listed = 0.0
        for sector, share in sector_output_shares.items():
            if sector not in self.weights:
                raise KeyError(f"unknown sector: {sector}")
            w = self.weights[sector]
            result["enabling"] += share * w.enabling
            result["defensive"] += share * w.defensive
            result["harmful"] += share * w.harmful
            result["neutral"] += share * w.neutral
            total_listed += share
        if total_listed > 1.0 + 1e-6:
            raise ValueError(
                f"sector shares sum to {total_listed:.4f} > 1"
            )
        result["residual"] = max(0.0, 1.0 - total_listed)
        return result


#: Table 2 of the paper (illustrative weights and uncertainty ranges).
CLASSIFICATION_MATRIX = ClassificationMatrix(
    weights={
        "Preventive care": SectorWeights(
            enabling=0.90, defensive=0.10, harmful=0.0, neutral=0.0,
            enabling_sd=0.05, defensive_sd=0.05,
        ),
        "Curative care (preventable disease)": SectorWeights(
            enabling=0.20, defensive=0.80, harmful=0.0, neutral=0.0,
            enabling_sd=0.10, defensive_sd=0.10,
        ),
        "Tobacco": SectorWeights(
            enabling=0.0, defensive=0.0, harmful=1.0, neutral=0.0,
        ),
        "Alcohol": SectorWeights(
            enabling=0.0, defensive=0.20, harmful=0.80, neutral=0.0,
            defensive_sd=0.10, harmful_sd=0.10,
        ),
        "Renewable energy infrastructure": SectorWeights(
            enabling=1.0, defensive=0.0, harmful=0.0, neutral=0.0,
        ),
        "Fossil fuel extraction": SectorWeights(
            enabling=0.0, defensive=0.0, harmful=0.60, neutral=0.40,
            harmful_sd=0.20, neutral_sd=0.20,
        ),
        "Road construction": SectorWeights(
            enabling=0.70, defensive=0.20, harmful=0.10, neutral=0.0,
            enabling_sd=0.20, defensive_sd=0.10, harmful_sd=0.10,
        ),
        "Police and prisons": SectorWeights(
            enabling=0.30, defensive=0.60, harmful=0.10, neutral=0.0,
            enabling_sd=0.20, defensive_sd=0.20, harmful_sd=0.10,
        ),
        "Financial intermediation (core)": SectorWeights(
            enabling=0.50, defensive=0.0, harmful=0.0, neutral=0.50,
            enabling_sd=0.20, neutral_sd=0.20,
        ),
        "Advertising (persuasion)": SectorWeights(
            enabling=0.0, defensive=0.10, harmful=0.20, neutral=0.70,
            defensive_sd=0.10, harmful_sd=0.10, neutral_sd=0.20,
        ),
    },
    protocols={
        "Preventive care": SectorProtocol(
            sector="Preventive care",
            standard_classification="COFOG 07.1-07.4",
            data_source="OECD Health Statistics; WHO GHED",
            estimation_rule="Share of expenditure on primary prevention vs. treatment",
            uncertainty_source="Boundary between prevention and early treatment",
        ),
        "Curative care (preventable disease)": SectorProtocol(
            sector="Curative care (preventable disease)",
            standard_classification="COFOG 07.1-07.4",
            data_source="WHO GHED; IHME GBD",
            estimation_rule="Share of disease burden attributable to preventable risk factors",
            uncertainty_source="Attribution of risk factors; comorbidity",
        ),
        "Tobacco": SectorProtocol(
            sector="Tobacco",
            standard_classification="ISIC 12.00",
            data_source="National accounts; WHO FCTC",
            estimation_rule="100% harmful, anchored on tobacco-attributable mortality and productivity loss",
            uncertainty_source="None (definitional)",
        ),
        "Alcohol": SectorProtocol(
            sector="Alcohol",
            standard_classification="ISIC 11.01-11.05",
            data_source="National accounts; WHO Global Status Report",
            estimation_rule="Split between social consumption and harmful consumption based on dose-response literature",
            uncertainty_source="Threshold for 'harmful' consumption",
        ),
        "Renewable energy infrastructure": SectorProtocol(
            sector="Renewable energy infrastructure",
            standard_classification="ISIC 35.11",
            data_source="IEA; IRENA",
            estimation_rule="100% enabling, anchored on lifecycle emissions and energy security",
            uncertainty_source="Boundary with storage and grid infrastructure",
        ),
        "Fossil fuel extraction": SectorProtocol(
            sector="Fossil fuel extraction",
            standard_classification="ISIC 05-06",
            data_source="IEA; national accounts",
            estimation_rule="Split between harmful (emissions) and rentier/empty (resource rents)",
            uncertainty_source="Carbon price; rent definition",
        ),
        "Road construction": SectorProtocol(
            sector="Road construction",
            standard_classification="ISIC 42.11",
            data_source="National accounts; ITF",
            estimation_rule="Split between access expansion and induced demand based on spatial econometrics",
            uncertainty_source="Counterfactual access; induced demand elasticity",
        ),
        "Police and prisons": SectorProtocol(
            sector="Police and prisons",
            standard_classification="COFOG 03",
            data_source="OECD SOCX; national accounts",
            estimation_rule="Split between protective security, reactive response, and coercive/rent-extractive activity",
            uncertainty_source="Classification of police activity",
        ),
        "Financial intermediation (core)": SectorProtocol(
            sector="Financial intermediation (core)",
            standard_classification="ISIC 64-66",
            data_source="National accounts; BIS",
            estimation_rule="Split between capital allocation and churn based on financial accounts and FISIM decomposition",
            uncertainty_source="Boundary between liquidity provision and churn",
        ),
        "Advertising (persuasion)": SectorProtocol(
            sector="Advertising (persuasion)",
            standard_classification="ISIC 73",
            data_source="National accounts",
            estimation_rule="Split between information value, persuasion, and manipulation based on media economics literature",
            uncertainty_source="Boundary between information and persuasion",
        ),
    },
)


def load_classification_matrix() -> ClassificationMatrix:
    """Return the classification matrix from Table 2 of the paper."""
    return CLASSIFICATION_MATRIX
