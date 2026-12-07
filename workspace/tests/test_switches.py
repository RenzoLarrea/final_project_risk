import sys
from pathlib import Path

import numpy as np
import pandas as pd
import pytest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))
import assets  # noqa: E402
import curves  # noqa: E402
import frontier  # noqa: E402
import optimize  # noqa: E402
import switches  # noqa: E402
import validate  # noqa: E402
from test_optimize import toy  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "outputs"


def toy2(g=(0.04, 0.03, 0.02), hqla=120.0):
    d = toy(g, hqla)
    d.update(asset_kinds=("reserves", "tbill", "treasury"), reported_mix_usd_bn=np.array([20.0, 10.0, 70.0]),
             book_loss_rate=0.05, book_yield=0.03,
             snapshot_date="2025-12-31", maturity_years=np.array([0.0, 0.25, 5.0]), iorb0=0.0365)
    return d


# ---- defaults reproduce the frozen base
def test_defaults_reproduce_frozen_frontiers():
    base = assets.build_inputs()
    fb = pd.concat([frontier.sweep(base, frontier.CAPS, None), frontier.sweep(base, frontier.CAPS, 1.0)],
                   ignore_index=True)
    old = pd.read_csv(OUT / "frontier_base.csv")
    cols = ["income", "status"] + [c for c in old.columns if c.startswith("w_")]
    pd.testing.assert_frame_equal(fb[cols], old[cols], check_exact=False, rtol=1e-12, atol=1e-12)
    th = pd.concat([frontier.sweep(base, frontier.CAPS, t) for t in (0.95, 1.0, 1.05, 1.10)], ignore_index=True)
    old = pd.read_csv(OUT / "frontier_theta.csv")
    pd.testing.assert_frame_equal(th[cols], old[cols], check_exact=False, rtol=1e-12, atol=1e-12)


# ---- R2
def test_reinvest_only_lower_bounds_treasuries():
    inp = toy2()
    free = optimize.solve(inp, 15.0, None)
    assert free["weights"][2] == pytest.approx(0.0, abs=1e-9)   # treasuries earn least, so base sells them
    inp["reinvest_only"] = True
    r = optimize.solve(inp, 15.0, None)
    assert r["weights"][2] >= 70.0 - 1e-9


def test_reinvest_only_can_be_infeasible_at_zero_cap():
    inp = toy2(); inp["reinvest_only"] = True
    assert optimize.solve(inp, 0.0, None)["status"] == "infeasible"
    assert optimize.solve(toy2(), 0.0, None)["status"] != "infeasible"


# ---- R3
def test_nii_down_limit_row():
    inp = toy2((0.05, 0.03, 0.02))
    free = optimize.solve(inp, 15.0, None)
    assert free["weights"][0] == pytest.approx(100.0)
    inp["nii_down_limit"] = True
    r = optimize.solve(inp, 15.0, None)
    assert r["weights"][0] + r["weights"][1] <= 30.0 + 1e-9    # reserves+bills at x0 level
    m = optimize.report_metrics(inp, r["weights"])["dnii_m200_usd_bn"]
    m0 = optimize.report_metrics(inp, inp["reported_mix_usd_bn"])["dnii_m200_usd_bn"]
    assert m >= m0 - 1e-9
    assert "nii_down" in r["binding"]


def test_defaults_identical_on_toy():
    a = optimize.solve(toy2(), 5.0, 1.0)
    inp = toy2(); inp.update(reinvest_only=False, nii_down_limit=False, objective="accrual")
    b = optimize.solve(inp, 5.0, 1.0)
    assert np.array_equal(a["weights"], b["weights"]) and a["income"] == b["income"]


# ---- R4
def test_tr_fwd_identity_one_bullet():
    inp = assets.build_inputs()
    curve = curves.load_curve(inp["snapshot_date"])
    grid, df = assets.bootstrap_discount(curve)
    M = 5.0
    c = float(np.interp(M, curve.index, curve.values))
    times = np.arange(0.5, M + 1e-9, 0.5)
    cf = np.full(len(times), 100 * c / 2); cf[-1] += 100
    price0 = sum(cf * [assets.interp_df(grid, df, t) for t in times])
    assert price0 == pytest.approx(100.0, abs=1e-8)
    D1 = assets.interp_df(grid, df, 1.0)
    # value at t=1 on the forward curve: price after the t=1 coupon plus coupons received by t=1 (reinvested at forwards)
    value1 = sum(cf[i] * assets.interp_df(grid, df, t) / D1 for i, t in enumerate(times))
    assert (value1 - price0) / price0 == pytest.approx(1 / D1 - 1, abs=1e-9)
    tr = switches.tr_fwd(inp)
    assert tr[2:] == pytest.approx(1 / D1 - 1, abs=1e-12) and tr[1] == pytest.approx(1 / D1 - 1, abs=1e-12)
    assert tr[0] == inp["income_rate"][0]


def test_tr_static_uses_clean_price_and_bills_compound():
    inp = assets.build_inputs()
    curve = curves.load_curve(inp["snapshot_date"])
    ts = switches.tr_static(inp)
    y = lambda t: float(np.interp(t, curve.index, curve.values))
    for i, M in enumerate(inp["maturity_years"]):
        if inp["asset_kinds"][i] == "treasury":
            assert ts[i] == pytest.approx(y(M) + (validate.clean_price(y(M), M - 1, y(M - 1)) - 100) / 100
                                          + (y(M) / 2) * y(0.5) * 0.5)
    mB = inp["maturity_years"][1]
    assert ts[1] == pytest.approx((1 + y(mB) * mB) ** (1 / mB) - 1)
    assert ts[0] == inp["iorb0"]


def test_objective_tr_static_replaces_g():
    inp = toy2((0.04, 0.03, 0.02))
    inp["tr_static"] = np.array([0.01, 0.01, 0.09])
    inp["objective"] = "tr_static"
    r = optimize.solve(inp, 15.0, None)
    assert r["weights"][2] == pytest.approx(75.0)         # loss cap 15% of T1 = 7.5 at 0.10 per USD
    assert r["income"] == pytest.approx(float(np.array([0.04, 0.03, 0.02]) @ r["weights"]))   # income stays accrual


# ---- R5
def test_m_star_hand_case():
    inp = toy2()
    x = np.array([0.0, 0.0, 100.0])      # worst loss 10 (parallel_up: 0.10 * 100)
    m0 = 1 + (120.0 / 0.85 - 100.0) / 110.0
    assert switches.m_star_0(inp) == pytest.approx(m0)
    assert switches.m_star(inp, x) == pytest.approx(1 + ((120.0 - 10.0) / 0.85 - 100.0) / 110.0)
    # equals the m at which stressed coverage is 1
    m = switches.m_star(inp, x)
    assert optimize.sc_by_scenario(inp, x, m).min() == pytest.approx(1.0)
    assert switches.m_star(inp, np.array([100.0, 0, 0])) == pytest.approx(m0)


# ---- payback
def test_payback():
    assert switches.payback_years(2.0, 0.5) == pytest.approx(4.0)
    assert np.isnan(switches.payback_years(2.0, 0.0))
    assert np.isnan(switches.payback_years(2.0, -1.0))


# ---- frontier table
def test_switch_frontier_small():
    df = switches.switch_frontier(toy2(), [0.0, 15.0], variants=switches.VARIANTS[:2], thetas=(None,))
    assert set(df["variant"]) == {"V0", "V1"}
    v1 = df[(df.variant == "V1") & (df.cap_pct_tier1 == 0.0)].iloc[0]
    assert v1["status"] == "infeasible" and np.isnan(v1["income"])
    for c in ("tr_fwd", "tr_static", "m_star", "m_star_0", "payback_years", "dnii_m200", "sc_min_m1",
              "m_star_below_1", "realized_loss_ub", "sold_usd_bn", "worst_loss_usd_bn", "reinvest_only", "nii_down_limit", "objective"):
        assert c in df.columns


def test_m_star_flag_and_r2_bound_from_x0():
    inp = toy2((0.02, 0.03, 0.04), hqla=90.0)   # m*_0 > 1, but a 7.5 loss pushes m* below 1
    df = switches.switch_frontier(inp, [15.0], variants=switches.VARIANTS[:1], thetas=(None,))
    assert bool(df["m_star_below_1"].iloc[0]) is True
    inp = assets.build_inputs(); inp["reinvest_only"] = True
    r = optimize.solve(inp, 15.0, None)
    k = [i for i, a in enumerate(inp["asset_kinds"]) if a == "treasury"]
    assert all(r["weights"][i] >= inp["reported_mix_usd_bn"][i] - 1e-9 for i in k)
