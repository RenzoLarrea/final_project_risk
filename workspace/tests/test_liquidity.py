import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import liquidity  # noqa: E402


def test_lcr_ratio():
    assert liquidity.lcr(118.656, 111.455) == pytest.approx(1.0646, abs=1e-4)


def test_stressed_coverage_drops_after_up_shock():
    w = np.array([20.0, 30.0])
    base = liquidity.stressed_coverage(w, 100.0, np.array([1.0, 1.0]), 90.0)
    shocked = liquidity.stressed_coverage(w, 100.0, np.array([1.0, 0.95]), 90.0)
    assert base == pytest.approx(100 / 90)
    assert shocked == pytest.approx((100 - 1.5) / 90)
    assert shocked < base


def test_tnco_multiplier_reproduces_disclosed_at_one():
    assert liquidity.tnco_at(131.123, 140.824, 1.0) == pytest.approx(131.123)
    assert liquidity.tnco_at(131.123, 140.824, 1.5) == pytest.approx(131.123 + 0.5 * 140.824)


def test_loss_budget_matches_coverage_threshold():
    # SC >= theta  iff  loss <= H
    h = liquidity.loss_budget(118.656, -1.0, 0.85, 131.123, 1.0)
    assert h == pytest.approx(118.656 - 1.0 - 0.85 * 131.123)
    assert liquidity.stressed_coverage(np.array([1.0]), 118.656 - 1.0, np.array([1 - h]), 0.85 * 131.123) \
        == pytest.approx(1.0)


def test_coverage_budgets_hand_numbers():
    import assets
    import optimize
    inp = assets.build_inputs()
    h = optimize.coverage_budgets(inp, 1.0)
    # H(parallel_up) = 118.656 - 5.541105 - 0.85*131.123
    assert h[0] == pytest.approx(118.656 - 5.541105 - 0.85 * 131.123)
    assert optimize.coverage_budgets(inp, 1.05)[0] == pytest.approx(h[0] - 0.05 * 0.85 * 131.123)
    # m = 1.5 report-only budget
    assert optimize.coverage_budgets(inp, 1.0, m=1.5)[0] == pytest.approx(h[0] - 0.85 * 0.5 * 140.824)
