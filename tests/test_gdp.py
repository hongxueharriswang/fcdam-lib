import pytest

from fcdam.core.gdp import GDPCategory, GDPComposition, GDPDecomposition


def test_composition_sums_to_one():
    with pytest.raises(ValueError):
        GDPComposition(enabling=0.5, defensive=0.3, harmful=0.1, neutral=0.05)


def test_composition_valid():
    c = GDPComposition(enabling=0.4, defensive=0.2, harmful=0.1, neutral=0.3)
    assert abs(c.enabling + c.defensive + c.harmful + c.neutral - 1.0) < 1e-9


def test_decomposition_as_composition():
    d = GDPDecomposition(
        total=100.0, enabling=40.0, defensive=20.0, harmful=10.0, neutral=30.0
    )
    c = d.as_composition()
    assert abs(c.enabling - 0.4) < 1e-9
    assert abs(c.harmful - 0.1) < 1e-9
