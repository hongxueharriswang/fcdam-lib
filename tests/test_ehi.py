import pytest

from fcdam.core.ehi import EHIConfig, compute_static_ehi
from fcdam.core.flourishing import FlourishingVector, FlourishingDimension
from fcdam.core.gdp import GDPComposition


def _make_vec(**kwargs):
    base = dict(health=0.8, autonomy=0.8, mental=0.8, meaning=0.8,
                relationships=0.8, material=0.8)
    base.update(kwargs)
    return FlourishingVector(values={
        FlourishingDimension.HEALTH: base["health"],
        FlourishingDimension.AUTONOMY: base["autonomy"],
        FlourishingDimension.MENTAL: base["mental"],
        FlourishingDimension.MEANING: base["meaning"],
        FlourishingDimension.RELATIONSHIPS: base["relationships"],
        FlourishingDimension.MATERIAL: base["material"],
    })


def test_ehi_range():
    config = EHIConfig()
    result = compute_static_ehi(
        flourishing=_make_vec(),
        gdp=GDPComposition(enabling=0.4, defensive=0.2, harmful=0.1, neutral=0.3),
        gini=35.0,
        ecological_footprint=1.5,
        natural_capital=0.6,
        config=config,
    )
    assert -0.5 <= result.ehi <= 1.0
    assert result.static is True


def test_china_autonomy_violation():
    config = EHIConfig()
    result = compute_static_ehi(
        flourishing=_make_vec(autonomy=0.45),
        gdp=GDPComposition(enabling=0.3, defensive=0.12, harmful=0.05,
                          neutral=0.53),
        gini=38.0,
        ecological_footprint=2.4,
        natural_capital=0.6,
        config=config,
    )
    # Autonomy floor is 0.55; 0.45 violates
    assert result.p0 > 0
    assert result.ehi < 0.5
