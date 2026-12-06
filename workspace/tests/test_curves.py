import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import curves  # noqa: E402

SIZES = {"parallel": 0.02, "short": 0.03, "long": 0.0225}


def _flat():
    return pd.Series(0.04, index=[0.25, 1.0, 3.5, 10.0, 25.0])


def test_parallel_up_adds_size_everywhere():
    out = curves.apply_shock(_flat(), "parallel_up", SIZES)
    assert np.allclose(out - _flat(), 0.02)


def test_parallel_down_subtracts_size_everywhere():
    out = curves.apply_shock(_flat(), "parallel_down", SIZES)
    assert np.allclose(out - _flat(), -0.02)


def test_steepener_raises_long_lowers_short():
    d = curves.apply_shock(_flat(), "steepener", SIZES) - _flat()
    assert d.iloc[0] < 0 and d.iloc[-1] > 0


def test_flattener_raises_short_lowers_long():
    d = curves.apply_shock(_flat(), "flattener", SIZES) - _flat()
    assert d.iloc[0] > 0 and d.iloc[-1] < 0


def test_basel_worked_examples_at_3p5y():
    # SRP31.92: 100bp short and long shocks at t=3.5y
    c = pd.Series(0.04, index=[3.5])
    s = {"parallel": 0.01, "short": 0.01, "long": 0.01}
    assert curves.apply_shock(c, "short_up", s).iloc[0] - 0.04 == pytest.approx(0.00417, abs=1e-5)
    assert curves.apply_shock(c, "steepener", s).iloc[0] - 0.04 == pytest.approx(0.00254, abs=1e-5)
    assert curves.apply_shock(c, "flattener", s).iloc[0] - 0.04 == pytest.approx(-0.00016, abs=1e-5)


def test_short_down_is_negative_of_short_up():
    up = curves.apply_shock(_flat(), "short_up", SIZES) - _flat()
    dn = curves.apply_shock(_flat(), "short_down", SIZES) - _flat()
    assert np.allclose(up, -dn)


def test_unknown_scenario_raises():
    with pytest.raises(ValueError):
        curves.apply_shock(_flat(), "bogus", SIZES)


def test_load_curve_2025_12_31_positive():
    c = curves.load_curve("2025-12-31")
    assert len(c) > 0 and (c > 0).all()
    assert c.loc[10.0] == pytest.approx(0.0418)
    assert c.index.is_monotonic_increasing
