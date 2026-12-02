import pytest

from fcdam.core.flourishing import (
    FlourishingDimension,
    FlourishingOntology,
    FlourishingVector,
    Tier,
)


def test_operational_dimensions_excludes_character():
    ontology = FlourishingOntology()
    dims = [d.value for d in ontology.non_tier0_dimensions()] + [
        d.value for d in ontology.tier0_dimensions()
    ]
    assert "character" not in dims


def test_tier0_dimensions():
    ontology = FlourishingOntology()
    assert FlourishingDimension.HEALTH in ontology.tier0_dimensions()
    assert FlourishingDimension.AUTONOMY in ontology.tier0_dimensions()


def test_non_tier0_dimensions():
    ontology = FlourishingOntology()
    assert FlourishingDimension.MENTAL in ontology.non_tier0_dimensions()
    assert FlourishingDimension.MEANING in ontology.non_tier0_dimensions()


def test_flourishing_vector_validation():
    with pytest.raises(ValueError):
        FlourishingVector(values={
            FlourishingDimension.HEALTH: 1.5,  # invalid
            FlourishingDimension.AUTONOMY: 0.5,
            FlourishingDimension.MENTAL: 0.5,
            FlourishingDimension.MEANING: 0.5,
            FlourishingDimension.RELATIONSHIPS: 0.5,
            FlourishingDimension.MATERIAL: 0.5,
        })


def test_weights_sum_to_one():
    ontology = FlourishingOntology()
    assert abs(sum(ontology.weights.values()) - 1.0) < 1e-9
