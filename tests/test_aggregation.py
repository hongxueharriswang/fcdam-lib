import pytest

from fcdam.core.aggregation import (
    aggregate_flourishing,
    normalize_dimension,
    non_tier0_component,
    tier0_component,
)
from fcdam.core.flourishing import (
    FlourishingDimension,
    FlourishingOntology,
    FlourishingVector,
)


def _vec(**kwargs):
    base = dict(
        health=0.8, autonomy=0.8, mental=0.8, meaning=0.8,
        relationships=0.8, material=0.8,
    )
    base.update(kwargs)
    return FlourishingVector(values={
        FlourishingDimension.HEALTH: base["health"],
        FlourishingDimension.AUTONOMY: base["autonomy"],
        FlourishingDimension.MENTAL: base["mental"],
        FlourishingDimension.MEANING: base["meaning"],
        FlourishingDimension.RELATIONSHIPS: base["relationships"],
        FlourishingDimension.MATERIAL: base["material"],
    })


def test_normalize_clamps():
    assert normalize_dimension(0.2, 0.4, 1.0) == 0.0
    assert normalize_dimension(1.2, 0.4, 1.0) == 1.0
    assert abs(normalize_dimension(0.7, 0.4, 1.0) - 0.5) < 1e-9


def test_tier0_min():
    ontology = FlourishingOntology()
    v = _vec(health=0.9, autonomy=0.6)
    # Autonomy normalized: (0.6 - 0.55)/(1 - 0.55) = 0.111
    u0 = tier0_component(v, ontology)
    assert u0 < 0.2


def test_non_tier0_geometric_mean():
    ontology = FlourishingOntology()
    v = _vec(mental=0.8, meaning=0.8, relationships=0.8, material=0.8)
    up = non_tier0_component(v, ontology)
    assert abs(up - 0.8) < 1e-9


def test_aggregate_bounds():
    ontology = FlourishingOntology()
    v = _vec()
    u, _, _ = aggregate_flourishing(v, ontology)
    assert 0.0 <= u <= 1.0
