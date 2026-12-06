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


def test_hull_148_gap_regression():
    # Hull s.14.8: maturity-point second-order estimate vs cash-flow zero-curve repricing.
    # Regression gate on the values reported in task-5-report (10y parallel_up gap about +0.06% of price).
    curve = curves.load_curve("2025-12-31")
    t = assets.shock_check_table(curve, [0.25, 1.0, 2.0, 5.0, 7.0, 10.0])
    g10 = t[(t["maturity"] == 10.0) & (t["scenario"] == "parallel_up")]["gap_second_vs_cashflow"].iloc[0]
    assert 0.0004 < g10 < 0.0008
    g5 = t[(t["maturity"] == 5.0) & (t["scenario"] == "parallel_up")]["gap_second_vs_cashflow"].iloc[0]
    assert abs(g5 - 0.00015) < 5e-5
    assert t["gap_second_vs_cashflow"].abs().max() < 0.01          # documented worst case 0.995% (10y flattener)
    cf = assets.cashflow_repricing(curve, "parallel_up", SIZES, 5.0)
    assert cf < 0 and abs(cf - (-0.08586)) < 5e-5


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


def test_fixed_hqla_dpv_hand_numbers():
    inp = assets.build_inputs()
    # L1_fix = 108.529 - 63.244 = 45.285; parallel_up 200bp at 5y: -45.285*5*0.02 - 0.85*11.913*5*0.02
    assert inp["fixed_hqla_dpv_usd_bn"][0] == pytest.approx(-4.5285 - 1.012605)
    assert inp["fixed_hqla_dpv_usd_bn"][1] == pytest.approx(+4.5285 + 1.012605)


def test_fixed_shock_read_at_assumed_duration_tenor():
    # A-10: the fixed-asset shock follows the varied duration (3y), not always 5y
    curve = curves.load_curve("2025-12-31")
    d3 = curves.apply_shock(curve, "steepener", SIZES) - curve
    dy3 = float(np.interp(3.0, curve.index.to_numpy(float), d3.to_numpy(float)))
    inp = assets.build_inputs(fixed_duration=3.0, l2a_duration=3.0)
    i = list(curves.SCENARIOS).index("steepener")
    expect = -(45.285 * 3.0 + 0.85 * 11.913 * 3.0) * dy3
    assert inp["fixed_hqla_dpv_usd_bn"][i] == pytest.approx(expect)
    assert inp["fixed_hqla_dpv_usd_bn"][i] != pytest.approx(assets.build_inputs()["fixed_hqla_dpv_usd_bn"][i])


def test_build_inputs_options_a03b_a12_a14():
    assert assets.build_inputs(reserve_path="b")["income_rate"][0] == pytest.approx(0.0365)
    a12 = assets.build_inputs(agencies_l2a=True)
    assert a12["fixed_hqla_dpv_usd_bn"][0] == pytest.approx(-40.553 * 5 * 0.02 - 0.85 * 16.645 * 5 * 0.02)
    a14 = assets.build_inputs(reserves_floor=10.0)
    assert a14["bounds_usd_bn"][0] == (10.0, pytest.approx(63.244)) and a14["bounds_usd_bn"][1][0] == 0.0
    with pytest.raises(ValueError):
        assets.build_inputs(reserve_path="z")


def test_x0_split_across_buckets():
    inp = assets.build_inputs(x0_split=(1 / 3, 2 / 3, 0.0))
    ust = 28.770 - 4.732 - 3.390727
    assert inp["reported_mix_usd_bn"][2] == pytest.approx(ust / 3)
    assert inp["reported_mix_usd_bn"][3] == pytest.approx(2 * ust / 3)
    assert inp["reported_mix_usd_bn"].sum() == pytest.approx(63.244)
