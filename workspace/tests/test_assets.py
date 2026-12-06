import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import curves  # noqa: E402

SIZES = {"parallel": 0.02, "short": 0.03, "long": 0.0225}


def test_carry_income_two_assets():
    # 60 at 4% and 40 at 2% over one year: 2.4 + 0.8 = 3.2
    assert assets.carry_income(np.array([60.0, 40.0]), np.array([0.04, 0.02])) == pytest.approx(3.2)
    assert assets.carry_income(np.array([60.0, 40.0]), np.array([0.04, 0.02]), 0.5) == pytest.approx(1.6)


def test_delta_pv_matches_duration_formula():
    # 10bn, D = 5y, +100bp: -10*5*0.01 = -0.5
    w, d = np.array([10.0]), np.array([5.0])
    assert assets.delta_pv(w, d, np.array([100.0])) == pytest.approx(-0.5)
    # convexity term 0.5*C*dy^2*w = 0.5*30*1e-4*10 = 0.015
    assert assets.delta_pv(w, d, np.array([100.0]), convexities=np.array([30.0])) == pytest.approx(-0.485)


def test_bill_duration_convexity_closed_form():
    d, c = assets.bill_dur_conv(0.25, 0.04)
    assert d == pytest.approx(0.25 / 1.01)
    assert c == pytest.approx(2 * 0.0625 / 1.01 ** 2)


def test_par_bond_price_at_coupon_is_par():
    assert assets.par_bond_price(0.04, 5.0, 0.04) == pytest.approx(100.0)


def test_par_duration_convexity_match_numeric_derivatives():
    y, m, h = 0.04, 5.0, 1e-5
    d, c = assets.par_dur_conv(m, y)
    p0 = assets.par_bond_price(y, m, y)
    pu, pd_ = assets.par_bond_price(y, m, y + h), assets.par_bond_price(y, m, y - h)
    assert d == pytest.approx(-(pu - pd_) / (2 * h) / p0, rel=1e-5)
    assert c == pytest.approx((pu - 2 * p0 + pd_) / h ** 2 / p0, rel=1e-3)


def test_bootstrap_flat_par_curve_prices_par_bond_at_par():
    curve = pd.Series([0.04] * 4, index=[0.25, 1.0, 5.0, 30.0])
    grid, df = assets.bootstrap_discount(curve)
    cf_t = np.arange(0.5, 5.01, 0.5)
    price = sum(0.02 * 100 * assets.interp_df(grid, df, t) for t in cf_t) + 100 * assets.interp_df(grid, df, 5.0)
    assert price == pytest.approx(100.0, abs=1e-6)


def test_short_end_discount_is_simple_rate():
    curve = pd.Series([0.04, 0.04, 0.04], index=[0.25, 1.0, 30.0])
    grid, df = assets.bootstrap_discount(curve)
    assert assets.interp_df(grid, df, 0.5) == pytest.approx(1 / 1.02)


def test_rolled_bill_income_telescopes_to_one_year_zero_rate():
    curve = curves.load_curve("2025-12-31")
    grid, df = assets.bootstrap_discount(curve)
    for m in (1 / 12, 0.25, 0.5, 1.0):
        n = round(1 / m)
        g = np.prod([assets.interp_df(grid, df, k * m) / assets.interp_df(grid, df, (k + 1) * m) for k in range(n)]) - 1
        assert g == pytest.approx(curve.loc[1.0], abs=1e-9)


def test_asset_shock_reserves_zero_and_parallel():
    curve = curves.load_curve("2025-12-31")
    assert assets.asset_shock(curve, "parallel_up", SIZES, 0.0, "reserves") == 0.0
    assert assets.asset_shock(curve, "parallel_up", SIZES, 5.0, "treasury") == pytest.approx(0.02)
    assert assets.asset_shock(curve, "short_down", SIZES, 0.25, "tbill") < 0


def test_cashflow_repricing_parallel_matches_maturity_point_full_repricing():
    # parallel shock: maturity-point and cash-flow shocks coincide in size; the two
    # repricing routes must agree to a small tolerance
    curve = curves.load_curve("2025-12-31")
    cf = assets.cashflow_repricing(curve, "parallel_up", SIZES, 5.0)
    full = assets.par_bond_price(curve.loc[5.0], 5.0, curve.loc[5.0] + 0.02) / 100 - 1
    assert cf == pytest.approx(full, abs=2e-3)
    assert cf < 0


def test_build_inputs_snapshot_contract():
    inp = assets.build_inputs()
    n = len(inp["assets"])
    assert inp["assets"][0] == "reserves" and inp["assets"][1] == "tbills"
    assert inp["pool_usd_bn"] == pytest.approx(63.244)
    assert inp["reported_mix_usd_bn"].sum() == pytest.approx(63.244)
    assert inp["dpv_per_usd"].shape == (6, n)
    assert np.all(inp["dpv_per_usd"][:, 0] == 0.0)
    assert inp["hqla_weighted_usd_bn"] == pytest.approx(118.656)
    assert inp["tnco_usd_bn"] == pytest.approx(131.123)
    assert inp["outflows_weighted_usd_bn"] == pytest.approx(140.824)
    assert inp["tier1_usd_bn"] == pytest.approx(58.917)
    assert inp["scenarios"] == curves.SCENARIOS
    # base reserve rule A-03a: g_R = g_B + IORB0 - y(m_B)
    assert inp["income_rate"][0] == pytest.approx(inp["income_rate"][1] + 0.0365 - 0.0367)
    assert set(inp["provenance"]) >= {"pool_usd_bn", "income_rate", "dpv_per_usd"}


def test_build_inputs_pool_variants():
    assert assets.build_inputs(pool="upper")["pool_usd_bn"] == pytest.approx(67.976)
    assert assets.build_inputs(pool="no_agency_bank_level")["pool_usd_bn"] == pytest.approx(39.206 + 23.375035)


def test_build_inputs_single_bucket_has_three_assets():
    inp = assets.build_inputs(buckets=(4.0,))
    assert len(inp["assets"]) == 3


def test_shock_check_table_shape_and_short_bills_agree():
    curve = curves.load_curve("2025-12-31")
    t = assets.shock_check_table(curve, [0.25, 5.0])
    assert len(t) == 12 and set(t["scenario"]) == set(curves.SCENARIOS)
    bills = t[t["maturity"] == 0.25]
    assert bills["gap_second_vs_cashflow"].abs().max() < 1e-4
    # duration-only differs from second order by exactly the convexity term
    assert (t["second_order"] - t["duration_only"] - t["convexity_term"]).abs().max() < 1e-12
