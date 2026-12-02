import pytest

from fcdam.calibration.calibrate import Calibrator
from fcdam.data.illustrative import load_illustrative_countries


def test_calibration_runs():
    countries = load_illustrative_countries()
    result = Calibrator().calibrate(countries)
    assert len(result.df) == len(countries)
    assert "ehi" in result.df.columns


def test_calibration_ordering():
    countries = load_illustrative_countries()
    result = Calibrator().calibrate(countries)
    ranking = result.ranking()
    # Denmark and Germany should be at the top (illustrative inputs)
    assert ranking.index[0] in ("Denmark", "Germany")
    assert ranking.index[-1] == "China"


def test_descriptor():
    countries = load_illustrative_countries()
    result = Calibrator().calibrate(countries)
    assert result.descriptor("Denmark") in ("High", "Moderate")
